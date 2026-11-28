
import ast
from pathlib import Path


TEST_FILE_PATTERNS = (
    "test_*.py",
    "*_test.py"
)

TEST_CONFIG_FILES = (
    "pytest.ini",
    "pyproject.toml",
    "tox.ini",
    "setup.cfg"
)


def discover_tests(repository):

    repository_path = Path(repository["repository_path"])

    test_files = []
    test_cases = []
    syntax_errors = []
    config_files = []

    # Find pytest configuration files.
    for config_name in TEST_CONFIG_FILES:
        config_path = repository_path / config_name

        if config_path.is_file():
            config_files.append(config_name)

    # Find Python test files.
    discovered_paths = set()

    for pattern in TEST_FILE_PATTERNS:
        discovered_paths.update(repository_path.rglob(pattern))

    # Also consider test files identified by Repository Analyst.
    for file_path in repository["files"]:
        path = Path(file_path)

        if (
            path.name.startswith("test_")
            or path.name.endswith("_test.py")
        ):
            discovered_paths.add(path)

    for file_path in sorted(discovered_paths):

        if not file_path.is_file():
            continue

        relative_path = file_path.relative_to(
            repository_path
        ).as_posix()

        test_files.append(relative_path)

        try:
            source = file_path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=relative_path)

        except SyntaxError as error:
            syntax_errors.append({
                "file": relative_path,
                "line": error.lineno,
                "message": error.msg
            })
            continue

        except (UnicodeDecodeError, OSError) as error:
            syntax_errors.append({
                "file": relative_path,
                "line": None,
                "message": str(error)
            })
            continue

        for node in ast.walk(tree):

            # Pytest-style test functions.
            if (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name.startswith("test_")
            ):
                test_cases.append({
                    "file": relative_path,
                    "name": node.name,
                    "line": node.lineno,
                    "type": "function"
                })

            # Test classes.
            elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):

                test_cases.append({
                    "file": relative_path,
                    "name": node.name,
                    "line": node.lineno,
                    "type": "class"
                })

    # Check for dependency declarations.
    dependency_files = []

    for name in ("requirements.txt", "pyproject.toml", "Pipfile"):
        if (repository_path / name).is_file():
            dependency_files.append(name)

    return {
        "repository_id": repository["repository_id"],
        "test_files": test_files,
        "total_test_files": len(test_files),
        "test_cases": test_cases,
        "total_test_cases": len(test_cases),
        "test_config_files": config_files,
        "dependency_files": dependency_files,
        "syntax_errors": syntax_errors,
        "execution_status": "not_run",
        "status": "completed"
    }
