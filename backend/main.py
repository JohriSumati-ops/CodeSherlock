
import os
import tempfile
import zipfile

from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from agents.repository_analyst import analyze_repository
from agents.bug_investigator import investigate_repository
from agents.test_engineer import discover_tests

from services.repository import (
    extract_repository,
    STORAGE
)

from services.docker_runner import run_pytest


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

app = FastAPI(
    title="CodeSherlock API",
    description="Multi-Agent Code Review and Debugging System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================================================
# APPLICATION STORAGE
# ==================================================

MAX_ARCHIVE_SIZE = 20 * 1024 * 1024  # 20 MB

app.state.repositories = {}
app.state.analyses = {}
app.state.bug_reports = {}
app.state.test_reports = {}
app.state.test_execution_reports = {}


# ==================================================
# HELPER: FIND REPOSITORY
# ==================================================

def find_repository(repository_id: str):

    storage_root = STORAGE.resolve()
    repository_path = (STORAGE / repository_id).resolve()

    # Prevent paths outside the repository storage directory.
    if not repository_path.is_relative_to(storage_root):
        return None

    # Check in-memory registry first.
    repository = app.state.repositories.get(repository_id)

    if repository:
        return repository

    # Recover repository metadata from storage.
    if not repository_path.is_dir():
        return None

    python_files = sorted(
        str(path)
        for path in repository_path.rglob("*.py")
        if path.is_file()
    )

    if not python_files:
        return None

    repository = {
        "repository_id": repository_id,
        "repository_path": str(repository_path),
        "files": python_files,
        "total_files": len(python_files),
        "status": "uploaded"
    }

    app.state.repositories[repository_id] = repository

    return repository


# ==================================================
# HOME
# ==================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to CodeSherlock",
        "status": "running"
    }


# ==================================================
# HEALTH CHECK
# ==================================================

@app.get("/health")
def health():

    return {
        "application": "CodeSherlock",
        "status": "running"
    }


# ==================================================
# REPOSITORY UPLOAD
# ==================================================

@app.post("/upload")
async def upload_repository(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".zip"):
        raise HTTPException(
            status_code=400,
            detail="Only ZIP files are supported."
        )

    STORAGE.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:

        # Create temporary ZIP file.
        fd, temp_path = tempfile.mkstemp(
            suffix=".zip",
            dir=STORAGE
        )

        os.close(fd)

        total_size = 0

        # Read uploaded file in chunks.
        with open(temp_path, "wb") as output:

            while True:

                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_ARCHIVE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="ZIP file exceeds the 20 MB upload limit."
                    )

                output.write(chunk)

        # Extract repository.
        result = extract_repository(temp_path)

        repository_id = result["repository_id"]

        # Store repository metadata.
        app.state.repositories[repository_id] = result

        print("\n========== UPLOAD DEBUG ==========")
        print("Repository ID:", repository_id)
        print("Available repositories:", list(app.state.repositories.keys()))
        print("Application object:", id(app))
        print("==================================\n")

        return {
            "repository_id": repository_id,
            "repository_name": Path(file.filename).stem,
            "files": [
                Path(file_path)
                .relative_to(result["repository_path"])
                .as_posix()
                for file_path in result["files"]
            ],
            "total_files": result["total_files"],
            "status": "uploaded"
        }

    except HTTPException:
        raise

    except (ValueError, zipfile.BadZipFile) as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print("UPLOAD ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Repository processing failed."
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        await file.close()


# ==================================================
# GET REPOSITORY DETAILS
# ==================================================

@app.get("/repositories/{repository_id}")
def get_repository(repository_id: str):

    print("\n========== REPOSITORY DEBUG ==========")
    print("Requested ID:", repository_id)
    print("Available IDs:", list(app.state.repositories.keys()))
    print("Application object:", id(app))

    repository = find_repository(repository_id)

    if not repository:

        raise HTTPException(
            status_code=404,
            detail="Repository not found."
        )

    return {
        "repository_id": repository_id,
        "files": [
            Path(file_path)
            .relative_to(repository["repository_path"])
            .as_posix()
            for file_path in repository["files"]
        ],
        "total_files": repository["total_files"],
        "status": repository["status"]
    }


# ==================================================
# REPOSITORY ANALYST
# ==================================================

@app.post("/analyze/{repository_id}")
def run_repository_analysis(repository_id: str):

    repository = find_repository(repository_id)

    if not repository:

        raise HTTPException(
            status_code=404,
            detail="Repository not found. Upload it first."
        )

    try:

        analysis = analyze_repository(repository)

        app.state.analyses[repository_id] = analysis

        print("\n========== REPOSITORY ANALYSIS ==========")
        print("Repository:", repository_id)
        print("Files:", analysis["total_files"])
        print("Functions:", analysis["total_functions"])
        print("Classes:", analysis["total_classes"])
        print("Imports:", analysis["total_imports"])
        print("Syntax errors:", len(analysis["syntax_errors"]))
        print("=========================================\n")

        return analysis

    except Exception as error:

        print("ANALYSIS ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Repository analysis failed."
        )


# ==================================================
# GET REPOSITORY ANALYSIS
# ==================================================

@app.get("/analysis/{repository_id}")
def get_repository_analysis(repository_id: str):

    analysis = app.state.analyses.get(repository_id)

    if not analysis:

        raise HTTPException(
            status_code=404,
            detail="Analysis not found. Run Repository Analyst first."
        )

    return analysis


# ==================================================
# BUG INVESTIGATOR
# ==================================================

@app.post("/investigate/{repository_id}")
def run_bug_investigation(repository_id: str):

    repository = find_repository(repository_id)

    if not repository:

        raise HTTPException(
            status_code=404,
            detail="Repository not found. Upload it first."
        )

    # Repository Analyst must run first.
    if repository_id not in app.state.analyses:

        raise HTTPException(
            status_code=400,
            detail="Run Repository Analyst before Bug Investigator."
        )

    try:

        bug_report = investigate_repository(repository)

        app.state.bug_reports[repository_id] = bug_report

        print("\n========== BUG INVESTIGATION ==========")
        print("Repository:", repository_id)
        print("Total findings:", bug_report["total_findings"])
        print("Severity counts:", bug_report["severity_counts"])
        print("=======================================\n")

        return bug_report

    except Exception as error:

        print("BUG INVESTIGATION ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Bug investigation failed."
        )


# ==================================================
# GET BUG INVESTIGATION RESULTS
# ==================================================

@app.get("/bugs/{repository_id}")
def get_bug_report(repository_id: str):

    bug_report = app.state.bug_reports.get(repository_id)

    if not bug_report:

        raise HTTPException(
            status_code=404,
            detail="Bug report not found. Run Bug Investigator first."
        )

    return bug_report


# ==================================================
# TEST ENGINEER - TEST DISCOVERY
# ==================================================

@app.post("/tests/discover/{repository_id}")
def run_test_discovery(repository_id: str):

    repository = find_repository(repository_id)

    if not repository:

        raise HTTPException(
            status_code=404,
            detail="Repository not found. Upload it first."
        )

    # Repository Analyst must run first.
    if repository_id not in app.state.analyses:

        raise HTTPException(
            status_code=400,
            detail="Run Repository Analyst before Test Engineer."
        )

    try:

        test_report = discover_tests(repository)

        app.state.test_reports[repository_id] = test_report

        print("\n========== TEST DISCOVERY ==========")
        print("Repository:", repository_id)
        print("Test files:", test_report["total_test_files"])
        print("Test cases:", test_report["total_test_cases"])
        print("Syntax errors:", len(test_report["syntax_errors"]))
        print("====================================\n")

        return test_report

    except Exception as error:

        print("TEST DISCOVERY ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Test discovery failed."
        )


# ==================================================
# GET TEST DISCOVERY REPORT
# ==================================================

@app.get("/tests/{repository_id}")
def get_test_report(repository_id: str):

    test_report = app.state.test_reports.get(repository_id)

    if not test_report:

        raise HTTPException(
            status_code=404,
            detail="Test report not found. Run test discovery first."
        )

    return test_report


# ==================================================
# TEST RUNNER - DOCKER EXECUTION
# ==================================================

@app.post("/tests/run/{repository_id}")
def execute_repository_tests(repository_id: str):

    repository = find_repository(repository_id)

    if not repository:

        raise HTTPException(
            status_code=404,
            detail="Repository not found. Upload it first."
        )

    # Test discovery must run first.
    if repository_id not in app.state.test_reports:

        raise HTTPException(
            status_code=400,
            detail="Discover tests before running them."
        )

    try:

        print("\n========== DOCKER TEST EXECUTION ==========")
        print("Repository:", repository_id)

        execution_report = run_pytest(repository)

        execution_report["repository_id"] = repository_id

        app.state.test_execution_reports[repository_id] = (
            execution_report
        )

        print("Execution status:", execution_report["status"])
        print("Exit code:", execution_report["exit_code"])
        print("===========================================\n")

        return execution_report

    except Exception as error:

        print("DOCKER TEST EXECUTION ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Docker test execution failed."
        )


# ==================================================
# GET TEST EXECUTION RESULTS
# ==================================================

@app.get("/tests/results/{repository_id}")
def get_test_execution_results(repository_id: str):

    report = app.state.test_execution_reports.get(repository_id)

    if not report:

        raise HTTPException(
            status_code=404,
            detail="Test execution results not found. Run tests first."
        )

    return report
