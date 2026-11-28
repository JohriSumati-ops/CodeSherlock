
import subprocess
import uuid
from pathlib import Path

from services.repository import STORAGE


DOCKER_IMAGE = "codesherlock-test-runner:latest"
TEST_TIMEOUT = 30


def _output_text(value):
    if isinstance(value, bytes):
        return value.decode(errors="replace")
    return value or ""


def run_pytest(repository: dict):

    repository_path = Path(
        repository["repository_path"]
    ).resolve()

    storage_path = STORAGE.resolve()

    if not repository_path.is_relative_to(storage_path):
        return {
            "status": "error",
            "message": "Invalid repository location.",
            "exit_code": None,
            "stdout": "",
            "stderr": ""
        }

    if not repository_path.is_dir():
        return {
            "status": "error",
            "message": "Repository directory does not exist.",
            "exit_code": None,
            "stdout": "",
            "stderr": ""
        }

    container_name = (
        f"codesherlock-test-{uuid.uuid4().hex[:12]}"
    )

    command = [
        "docker", "run",
        "--name", container_name,
        "--rm",
        "--network", "none",
        "--memory", "512m",
        "--cpus", "1",
        "--pids-limit", "128",
        "--read-only",
        "--user", "10001:10001",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=64m,uid=10001,gid=10001",
        "--mount",
        f"type=bind,source={repository_path},target=/workspace,readonly",
        "--workdir", "/workspace",
        DOCKER_IMAGE,
        "python", "-m", "pytest",
        "-q",
        "-p", "no:cacheprovider"
    ]

    try:

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=TEST_TIMEOUT,
            check=False
        )

        if result.returncode == 0:
            status = "passed"
        elif result.returncode == 1:
            status = "failed"
        elif result.returncode == 5:
            status = "no_tests"
        else:
            status = "error"

        return {
            "status": status,
            "exit_code": result.returncode,
            "stdout": result.stdout[-10000:],
            "stderr": result.stderr[-10000:],
            "message": "Test execution completed."
        }

    except subprocess.TimeoutExpired as error:

        return {
            "status": "timeout",
            "exit_code": None,
            "stdout": _output_text(error.stdout)[-10000:],
            "stderr": _output_text(error.stderr)[-10000:],
            "message": "Tests exceeded the 30-second time limit."
        }

    except FileNotFoundError:

        return {
            "status": "error",
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "message": "Docker CLI was not found."
        }

    except Exception as error:

        return {
            "status": "error",
            "exit_code": None,
            "stdout": "",
            "stderr": "",
            "message": str(error)
        }

    finally:

        try:
            subprocess.run(
                ["docker", "rm", "-f", container_name],
                capture_output=True,
                text=True,
                timeout=10,
                check=False
            )
        except (subprocess.TimeoutExpired, OSError):
            pass
