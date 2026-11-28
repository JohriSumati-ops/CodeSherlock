
import ast
from pathlib import Path


def analyze_python_file(file_path: str, repository_path: str):
    """Extract structural information from one Python file."""

    path = Path(file_path)

    relative_path = path.relative_to(repository_path).as_posix()

    result = {
        "file": relative_path,
        "functions": [],
        "classes": [],
        "imports": [],
        "syntax_error": None,
        "is_test_file": (
            path.name.startswith("test_")
            or path.name.endswith("_test.py")
        )
    }

    try:
        source_code = path.read_text(encoding="utf-8")
        tree = ast.parse(source_code, filename=relative_path)

        for node in ast.walk(tree):

            # Functions and methods
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                result["functions"].append({
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": node.end_lineno,
                    "arguments": [
                        arg.arg for arg in node.args.args
                    ],
                    "is_async": isinstance(node, ast.AsyncFunctionDef),
                    "docstring": ast.get_docstring(node)
                })

            # Classes
            elif isinstance(node, ast.ClassDef):
                result["classes"].append({
                    "name": node.name,
                    "line": node.lineno,
                    "end_line": node.end_lineno,
                    "methods": [
                        child.name
                        for child in node.body
                        if isinstance(
                            child,
                            (ast.FunctionDef, ast.AsyncFunctionDef)
                        )
                    ],
                    "docstring": ast.get_docstring(node)
                })

            # import module
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    result["imports"].append({
                        "module": alias.name,
                        "alias": alias.asname,
                        "type": "import"
                    })

            # from module import object
            elif isinstance(node, ast.ImportFrom):
                result["imports"].append({
                    "module": node.module,
                    "names": [
                        {
                            "name": alias.name,
                            "alias": alias.asname
                        }
                        for alias in node.names
                    ],
                    "level": node.level,
                    "type": "from_import"
                })

    except SyntaxError as error:
        result["syntax_error"] = {
            "message": error.msg,
            "line": error.lineno,
            "offset": error.offset
        }

    except (UnicodeDecodeError, OSError) as error:
        result["read_error"] = str(error)

    return result


def analyze_repository(repository: dict):
    """Analyze all Python files in an uploaded repository."""

    repository_path = Path(repository["repository_path"])

    file_results = []

    for file_path in repository["files"]:
        file_results.append(
            analyze_python_file(
                file_path,
                str(repository_path)
            )
        )

    total_functions = sum(
        len(file["functions"]) for file in file_results
    )

    total_classes = sum(
        len(file["classes"]) for file in file_results
    )

    total_imports = sum(
        len(file["imports"]) for file in file_results
    )

    test_files = [
        file["file"]
        for file in file_results
        if file["is_test_file"]
    ]

    syntax_errors = [
        {
            "file": file["file"],
            **file["syntax_error"]
        }
        for file in file_results
        if file["syntax_error"]
    ]

    return {
        "repository_id": repository["repository_id"],
        "total_files": len(file_results),
        "total_functions": total_functions,
        "total_classes": total_classes,
        "total_imports": total_imports,
        "test_files": test_files,
        "syntax_errors": syntax_errors,
        "files": file_results,
        "status": "completed"
    }
