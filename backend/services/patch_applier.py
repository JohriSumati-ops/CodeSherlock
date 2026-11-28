
import ast
import shutil
import uuid

from pathlib import Path, PurePosixPath

from services.repository import STORAGE


MAX_PATCHED_FILE_SIZE = 100_000


def _validate_repository(repository: dict):
    """Validate the original repository location."""

    repository_path = Path(
        repository["repository_path"]
    ).resolve()

    storage_path = STORAGE.resolve()

    if repository_path.parent != storage_path:
        raise ValueError(
            "Repository must be a direct child of storage."
        )

    if not repository_path.is_dir():
        raise FileNotFoundError(
            "Original repository does not exist."
        )

    if repository_path.is_symlink():
        raise ValueError(
            "Symbolic-link repositories are not supported."
        )

    return repository_path


def _validate_patch_file(
    repository_path: Path,
    repository: dict,
    patch_result: dict
):
    """Validate that the patch targets an uploaded Python file."""

    file_name = patch_result.get("file")

    if not isinstance(file_name, str) or not file_name:
        raise ValueError("Patch file path is missing.")

    if "\\" in file_name:
        raise ValueError("Invalid patch file path.")

    relative_path = PurePosixPath(file_name)

    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or relative_path.suffix.lower() != ".py"
    ):
        raise ValueError("Unsafe or unsupported patch path.")

    target_path = repository_path.joinpath(
        *relative_path.parts
    ).resolve()

    if not target_path.is_relative_to(repository_path):
        raise ValueError("Patch target is outside the repository.")

    if not target_path.is_file() or target_path.is_symlink():
        raise FileNotFoundError(
            "Patch target does not exist or is not a regular file."
        )

    allowed_files = {
        Path(file_path).resolve()
        for file_path in repository.get("files", [])
    }

    if target_path not in allowed_files:
        raise ValueError(
            "Patch target is not part of the uploaded Python files."
        )

    return target_path, relative_path


def _validate_fixed_code(fixed_code: str):
    """Validate the generated Python source before writing it."""

    if not isinstance(fixed_code, str):
        raise ValueError("Corrected source must be a string.")

    if not fixed_code.strip():
        raise ValueError("Corrected source cannot be empty.")

    if len(fixed_code.encode("utf-8")) > MAX_PATCHED_FILE_SIZE:
        raise ValueError("Corrected source exceeds the size limit.")

    try:
        ast.parse(fixed_code)

    except SyntaxError as error:
        raise ValueError(
            f"Generated code contains a syntax error: {error}"
        ) from error

    # Ensure the resulting file ends with a newline.
    return fixed_code.rstrip("\r\n") + "\n"


def apply_patch(repository: dict, patch_result: dict):
    """
    Apply a proposed correction to a separate repository copy.

    The original uploaded repository is never modified.
    """

    if patch_result.get("status") != "proposed":
        raise ValueError(
            "Only patches with status 'proposed' can be applied."
        )

    if (
        patch_result.get("repository_id")
        != repository.get("repository_id")
    ):
        raise ValueError(
            "Patch and repository IDs do not match."
        )

    if patch_result.get("needs_manual_review", False):
        raise ValueError(
            "Patch requires manual review and cannot be applied."
        )

    original_path = _validate_repository(repository)

    original_file, relative_path = _validate_patch_file(
        original_path,
        repository,
        patch_result
    )

    fixed_code = _validate_fixed_code(
        patch_result.get("fixed_code")
    )

    # Create a separate copy inside STORAGE.
    patch_id = uuid.uuid4().hex

    patched_root = STORAGE.resolve() / "patched"
    patched_root.mkdir(parents=True, exist_ok=True)

    patched_path = patched_root / patch_id

    try:
        shutil.copytree(
            original_path,
            patched_path,
            symlinks=True
        )

        patched_file = patched_path.joinpath(
            *relative_path.parts
        )

        # Resolve again to ensure the copied target is safe.
        patched_file = patched_file.resolve()

        if not patched_file.is_relative_to(patched_path.resolve()):
            raise ValueError(
                "Patched file is outside the temporary repository."
            )

        if not patched_file.is_file() or patched_file.is_symlink():
            raise ValueError(
                "Patched target is not a regular file."
            )

        # Write only to the temporary copy.
        patched_file.write_text(
            fixed_code,
            encoding="utf-8",
            newline="\n"
        )

        patched_files = [
            str(path)
            for path in patched_path.rglob("*.py")
            if path.is_file() and not path.is_symlink()
        ]

        return {
            "repository_id": repository["repository_id"],
            "patch_id": patch_id,
            "original_repository_path": str(original_path),
            "patched_repository_path": str(patched_path),
            "patched_file": relative_path.as_posix(),
            "files": patched_files,
            "total_files": len(patched_files),
            "status": "applied",
            "message": (
                "Patch applied successfully to a temporary "
                "repository copy. Original repository unchanged."
            )
        }

    except Exception:
        shutil.rmtree(patched_path, ignore_errors=True)
        raise
