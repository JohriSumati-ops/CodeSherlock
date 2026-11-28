
from services.repository import STORAGE
from agents.patch_generator import generate_patch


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
        "Function 'add_item' uses a mutable default value "
        "for argument 'items'. The same object can be shared "
        "across function calls."
    ),
    "evidence": "def add_item(item, items=[]):",
    "recommendation": (
        "Use None as the default and create a new mutable "
        "object inside the function."
    ),
    "confidence": "high"
}

result = generate_patch(repository, finding)

print("\nPATCH GENERATION RESULT:")
print(result)
