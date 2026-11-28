
import os
import tempfile
import zipfile
import uuid

from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from agents.repository_analyst import analyze_repository
from services.repository import extract_repository, STORAGE


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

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


# --------------------------------------------------
# CONFIGURATION AND TEMPORARY STORAGE
# --------------------------------------------------

MAX_ARCHIVE_SIZE = 20 * 1024 * 1024  # 20 MB

# Temporary in-memory storage.
app.state.repositories = {}
app.state.analyses = {}


# --------------------------------------------------
# HELPER: GET REPOSITORY
# --------------------------------------------------

def find_repository(repository_id: str):

    # First check the in-memory registry.
    repository = app.state.repositories.get(repository_id)

    if repository:
        return repository

    # Recover metadata from the extracted directory.
    repository_path = STORAGE / repository_id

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


# --------------------------------------------------
# HOME AND HEALTH CHECK
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to CodeSherlock",
        "status": "running"
    }


@app.get("/health")
def health():

    return {
        "application": "CodeSherlock",
        "status": "running"
    }


# --------------------------------------------------
# ZIP UPLOAD
# --------------------------------------------------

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

        fd, temp_path = tempfile.mkstemp(
            suffix=".zip",
            dir=STORAGE
        )

        os.close(fd)

        total_size = 0

        # Read ZIP in chunks.
        with open(temp_path, "wb") as output:

            while True:

                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_ARCHIVE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="ZIP exceeds the 20 MB upload limit."
                    )

                output.write(chunk)

        # Extract repository.
        result = extract_repository(temp_path)

        repository_id = result["repository_id"]

        # Store metadata.
        app.state.repositories[repository_id] = result

        # Debugging information.
        print("\n========== UPLOAD DEBUG ==========")
        print("Repository ID:", repository_id)
        print("Repositories:", list(app.state.repositories.keys()))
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


# --------------------------------------------------
# GET REPOSITORY DETAILS
# --------------------------------------------------

@app.get("/repositories/{repository_id}")
def get_repository(repository_id: str):

    print("\n========== GET REPOSITORY DEBUG ==========")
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


# --------------------------------------------------
# REPOSITORY ANALYST
# --------------------------------------------------

@app.post("/analyze/{repository_id}")
def run_repository_analysis(repository_id: str):

    repository = find_repository(repository_id)

    if not repository:

        raise HTTPException(
            status_code=404,
            detail="Repository not found. Upload the repository first."
        )

    try:

        analysis = analyze_repository(repository)

        app.state.analyses[repository_id] = analysis

        print("\n========== ANALYSIS COMPLETE ==========")
        print("Repository:", repository_id)
        print("Files:", analysis["total_files"])
        print("Functions:", analysis["total_functions"])
        print("Classes:", analysis["total_classes"])
        print("Imports:", analysis["total_imports"])
        print("=======================================\n")

        return analysis

    except Exception as error:

        print("ANALYSIS ERROR:", repr(error))

        raise HTTPException(
            status_code=500,
            detail="Repository analysis failed."
        )


# --------------------------------------------------
# GET ANALYSIS RESULTS
# --------------------------------------------------

@app.get("/analysis/{repository_id}")
def get_repository_analysis(repository_id: str):

    analysis = app.state.analyses.get(repository_id)

    if not analysis:

        raise HTTPException(
            status_code=404,
            detail="Analysis not found. Run the analysis first."
        )

    return analysis
