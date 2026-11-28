
import os
import tempfile
import uuid
import zipfile

from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.repository_analyst import analyze_repository
from agents.bug_investigator import investigate_repository
from agents.test_engineer import discover_tests
from agents.patch_generator import generate_patch
from agents.review_agent import generate_review

from services.repository import (
    extract_repository,
    STORAGE
)

from services.docker_runner import run_pytest
from services.patch_applier import apply_patch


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
# REQUEST MODELS
# ==================================================

class PatchGenerateRequest(BaseModel):
    finding_index: int = Field(ge=0)


class PatchApplyRequest(BaseModel):
    patch_id: str


class PatchValidateRequest(BaseModel):
    patch_id: str


# ==================================================
# APPLICATION STORAGE
# ==================================================

MAX_ARCHIVE_SIZE = 20 * 1024 * 1024  # 20 MB

app.state.repositories = {}
app.state.analyses = {}
app.state.bug_reports = {}
app.state.test_reports = {}
app.state.test_execution_reports = {}

app.state.patch_reports = {}
app.state.patch_applications = {}
app.state.patch_validation_reports = {}

app.state.review_reports = {}


# ==================================================
# HELPER: FIND REPOSITORY
# ==================================================

def find_repository(repository_id: str):

    # Reject paths and invalid repository identifiers.
    if (
        not repository_id
        or Path(repository_id).name != repository_id
        or "/" in repository_id
        or "\\" in repository_id
    ):
        return None

    storage_path = STORAGE.resolve()
    repository_path = (STORAGE / repository_id).resolve()

    # Repository must be a direct child of STORAGE.
    if repository_path.parent != storage_path:
        return None

    if not repository_path.is_dir():
        return None

    # Check in-memory registry first.
    repository = app.state.repositories.get(repository_id)

    if repository:
        return repository

    # Recover repository metadata from storage.
    python_files = sorted(
        str(path)
        for path in repository_path.rglob("*.py")
        if path.is_file() and not path.is_symlink()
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
# HELPER: GET REPOSITORY OR 404
# ==================================================

def get_repository_or_404(repository_id: str):

    repository = find_repository(repository_id)

    if not repository:
        raise HTTPException(
            status_code=404,
            detail="Repository not found. Upload it first."
        )

    return repository


# ==================================================
# HELPER: GET PATCH
# ==================================================

def get_patch_or_404(repository_id: str, patch_id: str):

    patches = app.state.patch_reports.get(repository_id, {})
    patch = patches.get(patch_id)

    if not patch:
        raise HTTPException(
            status_code=404,
            detail="Patch proposal not found."
        )

    return patch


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

        print("\n========== UPLOAD ==========")
        print("Repository ID:", repository_id)
        print("Files:", result["total_files"])
        print("============================\n")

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

    repository = get_repository_or_404(repository_id)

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

    repository = get_repository_or_404(repository_id)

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

    repository = get_repository_or_404(repository_id)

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

    repository = get_repository_or_404(repository_id)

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
# TEST ENGINEER - RUN ORIGINAL TESTS
# ==================================================

@app.post("/tests/run/{repository_id}")
def run_original_tests(repository_id: str):

    repository = get_repository_or_404(repository_id)

    if repository_id not in app.state.test_reports:
        raise HTTPException(
            status_code=400,
            detail="Run test discovery before test execution."
        )

    try:

        result = run_pytest(repository)

        app.state.test_execution_reports[repository_id] = result

        print("\n========== ORIGINAL TEST EXECUTION ==========")
        print("Repository:", repository_id)
        print("Status:", result["status"])
        print("Exit code:", result.get("exit_code"))
        print("==============================================\n")

        return result

    except Exception as error:

        print("TEST EXECUTION ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Original test execution failed."
        )


# ==================================================
# GET ORIGINAL TEST RESULTS
# ==================================================

@app.get("/tests/results/{repository_id}")
def get_original_test_results(repository_id: str):

    result = app.state.test_execution_reports.get(repository_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Test results not found. Run tests first."
        )

    return result


# ==================================================
# PATCH GENERATOR
# ==================================================

@app.post("/patch/generate/{repository_id}")
def run_patch_generation(
    repository_id: str,
    request: PatchGenerateRequest
):

    repository = get_repository_or_404(repository_id)

    bug_report = app.state.bug_reports.get(repository_id)

    if not bug_report:
        raise HTTPException(
            status_code=400,
            detail="Run Bug Investigator before generating a patch."
        )

    findings = bug_report.get("findings", [])

    if request.finding_index >= len(findings):
        raise HTTPException(
            status_code=400,
            detail="Invalid finding index."
        )

    finding = findings[request.finding_index]

    try:

        patch_result = generate_patch(
            repository,
            finding
        )

        patch_id = uuid.uuid4().hex

        patch_result["patch_id"] = patch_id

        app.state.patch_reports.setdefault(
            repository_id, {}
        )[patch_id] = patch_result

        print("\n========== PATCH GENERATION ==========")
        print("Repository:", repository_id)
        print("Patch ID:", patch_id)
        print("Status:", patch_result.get("status"))
        print("======================================\n")

        return patch_result

    except Exception as error:

        print("PATCH GENERATION ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Patch generation failed."
        )


# ==================================================
# GET PATCH PROPOSALS
# ==================================================

@app.get("/patch/{repository_id}")
def get_patch_proposals(repository_id: str):

    get_repository_or_404(repository_id)

    patches = app.state.patch_reports.get(repository_id, {})

    return {
        "repository_id": repository_id,
        "total_patches": len(patches),
        "patches": list(patches.values())
    }


# ==================================================
# PATCH APPLIER
# ==================================================

@app.post("/patch/apply/{repository_id}")
def run_patch_application(
    repository_id: str,
    request: PatchApplyRequest
):

    repository = get_repository_or_404(repository_id)

    patch = get_patch_or_404(
        repository_id,
        request.patch_id
    )

    if patch.get("status") != "proposed":
        raise HTTPException(
            status_code=400,
            detail="Only proposed patches can be applied."
        )

    try:

        application_result = apply_patch(
            repository,
            patch
        )

        app.state.patch_applications.setdefault(
            repository_id, {}
        )[request.patch_id] = application_result

        print("\n========== PATCH APPLICATION ==========")
        print("Repository:", repository_id)
        print("Patch ID:", request.patch_id)
        print("Status:", application_result.get("status"))
        print("=======================================\n")

        return {
            "patch_id": request.patch_id,
            **application_result
        }

    except Exception as error:

        print("PATCH APPLICATION ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Patch application failed."
        )


# ==================================================
# PATCH VALIDATION - DOCKER
# ==================================================

@app.post("/patch/validate/{repository_id}")
def run_patch_validation(
    repository_id: str,
    request: PatchValidateRequest
):

    get_repository_or_404(repository_id)

    applications = app.state.patch_applications.get(
        repository_id, {}
    )

    application_result = applications.get(request.patch_id)

    if not application_result:
        raise HTTPException(
            status_code=400,
            detail="Apply the patch before validation."
        )

    if application_result.get("status") != "applied":
        raise HTTPException(
            status_code=400,
            detail="Patch was not successfully applied."
        )

    patched_path = application_result.get(
        "patched_repository_path"
    )

    if not patched_path:
        raise HTTPException(
            status_code=400,
            detail="Patched repository path is missing."
        )

    patched_repository_path = Path(patched_path).resolve()

    storage_path = STORAGE.resolve()

    if not patched_repository_path.is_relative_to(storage_path):
        raise HTTPException(
            status_code=400,
            detail="Invalid patched repository location."
        )

    if not patched_repository_path.is_dir():
        raise HTTPException(
            status_code=404,
            detail="Patched repository directory not found."
        )

    # Construct repository metadata for Docker runner.
    patched_files = sorted(
        str(path)
        for path in patched_repository_path.rglob("*.py")
        if path.is_file() and not path.is_symlink()
    )

    patched_repository = {
        "repository_id": repository_id,
        "repository_path": str(patched_repository_path),
        "files": patched_files,
        "total_files": len(patched_files),
        "status": "patched"
    }

    try:

        validation_result = run_pytest(patched_repository)

        app.state.patch_validation_reports.setdefault(
            repository_id, {}
        )[request.patch_id] = validation_result

        print("\n========== PATCH VALIDATION ==========")
        print("Repository:", repository_id)
        print("Patch ID:", request.patch_id)
        print("Status:", validation_result.get("status"))
        print("Exit code:", validation_result.get("exit_code"))
        print("======================================\n")

        return {
            "patch_id": request.patch_id,
            "validation": validation_result
        }

    except Exception as error:

        print("PATCH VALIDATION ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Patch validation failed."
        )


# ==================================================
# GET PATCH VALIDATION RESULTS
# ==================================================

@app.get("/patch/results/{repository_id}")
def get_patch_validation_results(repository_id: str):

    get_repository_or_404(repository_id)

    results = app.state.patch_validation_reports.get(
        repository_id, {}
    )

    return {
        "repository_id": repository_id,
        "total_validations": len(results),
        "results": results
    }


# ==================================================
# REVIEW AGENT - FINAL CONSOLIDATED REPORT
# ==================================================

@app.post("/review/{repository_id}")
def run_final_review(
    repository_id: str,
    patch_id: str = None
):

    get_repository_or_404(repository_id)

    analysis = app.state.analyses.get(repository_id)
    bug_report = app.state.bug_reports.get(repository_id)
    test_report = app.state.test_reports.get(repository_id)

    if not analysis:
        raise HTTPException(
            status_code=400,
            detail="Run Repository Analyst first."
        )

    if not bug_report:
        raise HTTPException(
            status_code=400,
            detail="Run Bug Investigator first."
        )

    if not test_report:
        raise HTTPException(
            status_code=400,
            detail="Run Test Engineer first."
        )

    original_test_results = (
        app.state.test_execution_reports.get(repository_id, {})
    )

    patch_result = None
    application_result = None
    validation_result = None

    if patch_id:

        patch_result = get_patch_or_404(
            repository_id,
            patch_id
        )

        application_result = (
            app.state.patch_applications
            .get(repository_id, {})
            .get(patch_id, {})
        )

        validation_result = (
            app.state.patch_validation_reports
            .get(repository_id, {})
            .get(patch_id, {})
        )

    try:

        review = generate_review(
            repository_id=repository_id,
            analysis=analysis,
            bug_report=bug_report,
            test_report=test_report,
            original_test_results=original_test_results,
            patch_result=patch_result,
            application_result=application_result,
            validation_result=validation_result
        )

        review_id = uuid.uuid4().hex

        review["review_id"] = review_id

        app.state.review_reports.setdefault(
            repository_id, {}
        )[review_id] = review

        print("\n========== FINAL REVIEW ==========")
        print("Repository:", repository_id)
        print("Review ID:", review_id)
        print("Verdict:", review.get("verdict"))
        print("==================================\n")

        return review

    except Exception as error:

        print("REVIEW AGENT ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Final review generation failed."
        )


# ==================================================
# GET FINAL REVIEW REPORTS
# ==================================================

@app.get("/review/{repository_id}")
def get_final_review(repository_id: str):

    get_repository_or_404(repository_id)

    reports = app.state.review_reports.get(
        repository_id, {}
    )

    return {
        "repository_id": repository_id,
        "total_reviews": len(reports),
        "reviews": list(reports.values())
    }
