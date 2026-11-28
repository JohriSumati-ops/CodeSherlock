
import ast
from pathlib import Path


def create_finding(
    file_name,
    line,
    severity,
    category,
    title,
    description,
    evidence,
    recommendation
):
    return {
        "file": file_name,
        "line": line,
        "severity": severity,
        "category": category,
        "title": title,
        "description": description,
        "evidence": evidence,
        "recommendation": recommendation,
        "confidence": "high"
    }


def investigate_python_file(file_path, repository_path):
    path = Path(file_path)
    relative_path = path.relative_to(repository_path).as_posix()

    findings = []

    try:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        tree = ast.parse(source, filename=relative_path)

    except (SyntaxError, UnicodeDecodeError, OSError):
        # Syntax errors are already reported by Repository Analyst.
        return findings

    def get_evidence(line_number):
        if 1 <= line_number <= len(lines):
            return lines[line_number - 1].strip()
        return ""

    for node in ast.walk(tree):

        # RULE 1: Mutable default arguments.
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):

            positional_args = (
                node.args.posonlyargs + node.args.args
            )

            defaults = node.args.defaults

            if defaults:
                default_args = positional_args[-len(defaults):]

                for argument, default in zip(default_args, defaults):
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        findings.append(
                            create_finding(
                                relative_path,
                                default.lineno,
                                "medium",
                                "mutable_default",
                                "Mutable default argument",
                                (
                                    f"Function '{node.name}' uses a mutable "
                                    f"default value for argument "
                                    f"'{argument.arg}'. The same object can "
                                    "be shared across function calls."
                                ),
                                get_evidence(default.lineno),
                                "Use None as the default and create a new mutable object inside the function."
                            )
                        )

            for argument, default in zip(
                node.args.kwonlyargs,
                node.args.kw_defaults
            ):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    findings.append(
                        create_finding(
                            relative_path,
                            default.lineno,
                            "medium",
                            "mutable_default",
                            "Mutable default argument",
                            (
                                f"Function '{node.name}' uses a mutable "
                                f"default value for keyword-only argument "
                                f"'{argument.arg}'."
                            ),
                            get_evidence(default.lineno),
                            "Use None as the default and create a new mutable object inside the function."
                        )
                    )

        # RULE 2: Bare except clauses.
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                create_finding(
                    relative_path,
                    node.lineno,
                    "medium",
                    "exception_handling",
                    "Bare except clause",
                    "This clause catches every exception, including exceptions that should generally not be suppressed.",
                    get_evidence(node.lineno),
                    "Catch the specific exception types that the code is expected to handle."
                )
            )

        # RULE 3: Empty broad exception handlers.
        if isinstance(node, ast.ExceptHandler):

            catches_all = (
                node.type is None
                or (
                    isinstance(node.type, ast.Name)
                    and node.type.id == "Exception"
                )
            )

            if catches_all and node.body and all(
                isinstance(statement, ast.Pass)
                for statement in node.body
            ):
                findings.append(
                    create_finding(
                        relative_path,
                        node.lineno,
                        "medium",
                        "exception_handling",
                        "Exception silently ignored",
                        "The exception handler catches an error but does nothing with it.",
                        get_evidence(node.lineno),
                        "Log the exception, handle it explicitly, or re-raise it."
                    )
                )

        # RULE 4: eval() and exec().
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):

            if node.func.id in {"eval", "exec"}:
                findings.append(
                    create_finding(
                        relative_path,
                        node.lineno,
                        "high",
                        "unsafe_execution",
                        f"Use of {node.func.id}()",
                        (
                            f"{node.func.id}() dynamically evaluates or "
                            "executes code and can introduce security risks "
                            "when its input is untrusted."
                        ),
                        get_evidence(node.lineno),
                        "Avoid dynamic code execution. Use safer alternatives such as parsing or explicit function mappings."
                    )
                )

        # RULE 5: subprocess with shell=True.
        if isinstance(node, ast.Call):

            function_name = ""

            if isinstance(node.func, ast.Attribute):
                function_name = node.func.attr

            if function_name in {
                "run", "Popen", "call", "check_call", "check_output"
            }:
                for keyword in node.keywords:
                    if (
                        keyword.arg == "shell"
                        and isinstance(keyword.value, ast.Constant)
                        and keyword.value.value is True
                    ):
                        findings.append(
                            create_finding(
                                relative_path,
                                node.lineno,
                                "high",
                                "unsafe_execution",
                                "Subprocess uses shell=True",
                                "Executing commands through a shell can expose the application to command injection if inputs are not properly controlled.",
                                get_evidence(node.lineno),
                                "Prefer passing the command and arguments as a list with shell=False."
                            )
                        )

        # RULE 6: Comparison against None using == or !=.
        if isinstance(node, ast.Compare):

            comparators = [node.left] + node.comparators

            for operator, comparator in zip(
                node.ops,
                comparators[1:]
            ):
                if (
                    isinstance(comparator, ast.Constant)
                    and comparator.value is None
                    and isinstance(operator, (ast.Eq, ast.NotEq))
                ):
                    findings.append(
                        create_finding(
                            relative_path,
                            node.lineno,
                            "low",
                            "comparison",
                            "Use identity comparison with None",
                            "Python convention is to compare None using 'is' or 'is not'.",
                            get_evidence(node.lineno),
                            "Replace == None with is None, or != None with is not None."
                        )
                    )

        # RULE 7: Division or modulo by literal zero.
        if isinstance(node, ast.BinOp):

            if (
                isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod))
                and isinstance(node.right, ast.Constant)
                and node.right.value == 0
            ):
                findings.append(
                    create_finding(
                        relative_path,
                        node.lineno,
                        "high",
                        "runtime_error",
                        "Division or modulo by zero",
                        "The expression uses a literal zero as its divisor.",
                        get_evidence(node.lineno),
                        "Check that the divisor is non-zero before performing the operation."
                    )
                )

    return findings


def investigate_repository(repository):
    repository_path = Path(repository["repository_path"])

    all_findings = []

    for file_path in repository["files"]:
        all_findings.extend(
            investigate_python_file(
                file_path,
                str(repository_path)
            )
        )

    severity_counts = {
        "high": 0,
        "medium": 0,
        "low": 0
    }

    for finding in all_findings:
        severity_counts[finding["severity"]] += 1

    return {
        "repository_id": repository["repository_id"],
        "total_findings": len(all_findings),
        "severity_counts": severity_counts,
        "findings": all_findings,
        "status": "completed"
    }
