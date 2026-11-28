
from pathlib import Path

from services.repository import STORAGE
from services.docker_runner import run_pytest
from agents.patch_generator import generate_patch
from services.patch_applier import apply_patch


# 1. Load the original repository.
repository_id = input("Repository ID: ").strip()

repository_path = STORAGE / repository_id

repository = {
    "repository_id": repository_id,
    "repository_path": str(repository_path),
    "files": [
        str(path)
        for path in repository_path.rglob("*.py")
    ]
}

finding = {
    "file": "patch_test/calculator.py.py",
    "line": 1,
    "severity": "medium",
    "category": "mutable_default",
    "title": "Mutable default argument",
    "description": (
        "Function add_item uses a mutable default list."
    ),
    "evidence": "def add_item(item, items=[]):",
    "recommendation": (
        "Use None as the default and initialise a new list."
    ),
    "confidence": "high"
}


# 2. Save the original source for comparison.
original_file = repository_path / "patch_test" / "calculator.py.py"

original_code = original_file.read_text(encoding="utf-8")


# 3. Generate a patch.
print("\nGenerating patch...")

patch_result = generate_patch(repository, finding)

print("Patch status:", patch_result["status"])

if patch_result["status"] != "proposed":
    raise RuntimeError("Patch generation was unsuccessful.")

print("\nGenerated diff:")
print(patch_result["patch"])


# 4. Apply the patch to a temporary copy.
print("\nApplying patch...")

apply_result = apply_patch(repository, patch_result)

print("Application status:", apply_result["status"])
print("Patched repository:", apply_result["patched_repository_path"])


# 5. Verify the original repository is unchanged.
current_original_code = original_file.read_text(
    encoding="utf-8"
)

assert current_original_code == original_code, (
    "Original repository was unexpectedly modified!"
)

print("\nOriginal repository: UNCHANGED")


# 6. Verify the patched source.
patched_path = Path(
    apply_result["patched_repository_path"]
)

patched_file = patched_path / "patch_test" / "calculator.py.py"

patched_code = patched_file.read_text(encoding="utf-8")

assert "items=None" in patched_code
assert "if items is None:" in patched_code

print("Patched source: VERIFIED")


# 7. Create behavioral tests inside the temporary copy.
test_code = '''
import importlib.util
from pathlib import Path

SOURCE_PATH = (
    Path(__file__).resolve().parent
    / "patch_test"
    / "calculator.py.py"
)

spec = importlib.util.spec_from_file_location(
    "calculator_module",
    SOURCE_PATH
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_default_lists_are_independent():
    first = module.add_item("first")
    second = module.add_item("second")

    assert first == ["first"]
    assert second == ["second"]


def test_explicit_list_is_preserved():
    existing = ["initial"]

    result = module.add_item("new", existing)

    assert result == ["initial", "new"]
    assert result is existing
'''

test_file = patched_path / "test_patch_behavior.py"

test_file.write_text(
    test_code.strip() + "\n",
    encoding="utf-8"
)


# 8. Run tests inside Docker.
patched_repository = {
    "repository_id": repository_id,
    "repository_path": str(patched_path),
    "files": apply_result["files"] + [str(test_file)]
}

print("\nRunning Docker tests...")

test_result = run_pytest(patched_repository)

print("\nDOCKER TEST RESULTS:")
print("Status:", test_result["status"])
print("Exit code:", test_result["exit_code"])
print("Output:", test_result["stdout"])
print("Errors:", test_result["stderr"])


# 9. Final summary.
print("\nPATCH APPLICATION SUMMARY")

print("Patch generated: SUCCESS")
print("Patch applied: SUCCESS")
print("Original preserved: SUCCESS")
print("Patched source verified: SUCCESS")
print("Docker test status:", test_result["status"])
