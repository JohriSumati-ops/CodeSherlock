
import json
import difflib

from pathlib import Path, PurePosixPath

from services.repository import STORAGE
from services.llm_client import generate_completion


MAX_SOURCE_LENGTH = 30000


def _extract_json(response: str):
    """Extract JSON from the LLM response."""

    response = response.strip()

    if response.startswith("```"):
        lines = response.splitlines()

        if lines[-1].strip() == "```":
            lines = lines[:-1]

        lines = lines[1:]
        response = "\n".join(lines).strip()

    try:
        return json.loads(response)

    except json.JSONDecodeError:
        start = response.find("{")
        end = response.rfind("}")

        if start == -1 or end == -1 or end <= start:
            raise ValueError(
                "LLM did not return a valid JSON response."
            )

        try:
            return json.loads(response[start:end + 1])

        except json.JSONDecodeError as error:
            raise ValueError(
                "Could not parse the LLM's patch response."
            ) from error


def _get_target_file(repository: dict, finding: dict):
    """Safely locate the Python file associated with a finding."""

    repository_path = Path(
        repository["repository_path"]
    ).resolve()

    storage_path = STORAGE.resolve()

    if not repository_path.is_relative_to(storage_path):
        raise ValueError("Invalid repository location.")

    relative_name = finding.get("file")

    if not relative_name or "\\" in relative_name:
        raise ValueError("Invalid finding file path.")

    relative_path = PurePosixPath(relative_name)

    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or relative_path.suffix.lower() != ".py"
    ):
        raise ValueError("Unsafe or unsupported file path.")

    target_path = repository_path.joinpath(
        *relative_path.parts
    ).resolve()

    if not target_path.is_relative_to(repository_path):
        raise ValueError("File is outside the repository.")

    if not target_path.is_file():
        raise FileNotFoundError(
            f"Finding file not found: {relative_name}"
        )

    allowed_files = {
        Path(file_path).resolve()
        for file_path in repository.get("files", [])
    }

    if target_path not in allowed_files:
        raise ValueError(
            "Finding does not reference an uploaded Python file."
        )

    return target_path, relative_name


def _build_patch(
    original_code: str,
    fixed_code: str,
    file_name: str
):
    """Generate a correctly formatted unified diff."""

    original_lines = original_code.splitlines()
    fixed_lines = fixed_code.splitlines()

    diff = difflib.unified_diff(
        original_lines,
        fixed_lines,
        fromfile=f"a/{file_name}",
        tofile=f"b/{file_name}",
        lineterm=""
    )

    return "\n".join(diff) + "\n"


def generate_patch(repository: dict, finding: dict):
    """
    Generate a proposed code correction using Groq.

    The original uploaded repository is never modified.
    """

    target_path, relative_name = _get_target_file(
        repository,
        finding
    )

    original_code = target_path.read_text(
        encoding="utf-8"
    )

    if len(original_code) > MAX_SOURCE_LENGTH:
        raise ValueError(
            "Source file is too large for patch generation."
        )

    if not original_code.strip():
        raise ValueError(
            "Cannot generate a patch for an empty source file."
        )

    finding_context = {
        "severity": finding.get("severity"),
        "category": finding.get("category"),
        "title": finding.get("title"),
        "description": finding.get("description"),
        "line": finding.get("line"),
        "evidence": finding.get("evidence"),
        "recommendation": finding.get("recommendation")
    }

    system_prompt = """
You are an expert Python software engineer working on CodeSherlock.

Your task is to propose a minimal, safe correction for a reported
potential bug in a Python source file.

Rules:
1. Treat the reported finding as a hypothesis, not a confirmed bug.
2. Inspect the original source before deciding whether a change is needed.
3. Make only changes justified by the finding.
4. Preserve existing functionality, interfaces, and coding style.
5. Do not remove unrelated code.
6. Do not invent unavailable functions, variables, or dependencies.
7. If the finding is incorrect or cannot be safely fixed, return
   needs_manual_review as true and leave the source unchanged.
8. Return the COMPLETE corrected source file, not a partial snippet.
9. Do not execute the code or claim that tests have passed.
10. Return valid JSON only, using this structure:

{
  "fixed_code": "complete Python source as a JSON string",
  "explanation": "what was changed and why",
  "needs_manual_review": false
}
"""

    user_prompt = f"""
Review the following potential bug.

FINDING:
{json.dumps(finding_context, indent=2)}

FILE:
{relative_name}

ORIGINAL SOURCE CODE:
{original_code}

Return the complete proposed source file in the required JSON format.
"""

    response = generate_completion(
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0.1,
        max_tokens=8192
    )

    result = _extract_json(response)

    fixed_code = result.get("fixed_code")
    explanation = result.get("explanation", "")
    needs_manual_review = result.get(
        "needs_manual_review",
        False
    )

    if not isinstance(fixed_code, str):
        raise ValueError(
            "LLM did not return corrected source code."
        )

    if not isinstance(explanation, str):
        raise ValueError(
            "Invalid explanation in LLM response."
        )

    if not isinstance(needs_manual_review, bool):
        raise ValueError(
            "Invalid manual-review flag in LLM response."
        )

    if needs_manual_review:
        return {
            "repository_id": repository["repository_id"],
            "file": relative_name,
            "status": "needs_manual_review",
            "explanation": explanation,
            "patch": None,
            "fixed_code": None,
            "needs_manual_review": True
        }

    if not fixed_code.strip():
        raise ValueError(
            "LLM returned an empty corrected source file."
        )

    if fixed_code == original_code:
        return {
            "repository_id": repository["repository_id"],
            "file": relative_name,
            "status": "no_changes",
            "explanation": explanation,
            "patch": None,
            "fixed_code": original_code,
            "needs_manual_review": False
        }

    patch = _build_patch(
        original_code,
        fixed_code,
        relative_name
    )

    if not patch:
        raise ValueError(
            "Could not generate a unified diff."
        )

    return {
        "repository_id": repository["repository_id"],
        "file": relative_name,
        "status": "proposed",
        "explanation": explanation,
        "patch": patch,
        "fixed_code": fixed_code,
        "needs_manual_review": False
    }
