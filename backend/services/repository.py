import shutil
import stat
import uuid
import zipfile

from pathlib import Path, PurePosixPath

# Keep storage relative to the backend directory, regardless of where
# the server is launched from.
BACKEND_DIR = Path(__file__).resolve().parent.parent
STORAGE = BACKEND_DIR / "storage"

MAX_EXTRACTED_SIZE = 50 * 1024 * 1024  # 50 MB
MAX_FILES = 100


def extract_repository(zip_path: str):
    repository_id = str(uuid.uuid4())
    destination = STORAGE / repository_id

    total_size = 0
    python_files = []
    seen_paths = set()

    STORAGE.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(zip_path, "r") as archive:
            entries = archive.infolist()

            if len(entries) > MAX_FILES:
                raise ValueError("Too many files in repository. Maximum: 100.")

            for entry in entries:
                raw_name = entry.filename
                path = PurePosixPath(raw_name)

                # Reject unsafe paths.
                if (
                    path.is_absolute()
                    or ".." in path.parts
                    or "\\" in raw_name
                    or (path.parts and ":" in path.parts[0])
                ):
                    raise ValueError("Unsafe file path detected.")

                if entry.flag_bits & 0x1:
                    raise ValueError("Encrypted ZIP files are not supported.")

                # Reject symbolic links.
                unix_mode = entry.external_attr >> 16
                if stat.S_ISLNK(unix_mode):
                    raise ValueError("Symbolic links are not supported.")

                if entry.is_dir():
                    continue

                relative_path = path.as_posix()

                if relative_path in seen_paths:
                    raise ValueError("Duplicate file paths detected.")

                seen_paths.add(relative_path)

                if entry.file_size > MAX_EXTRACTED_SIZE:
                    raise ValueError("A file exceeds the extraction size limit.")

                total_size += entry.file_size

                if total_size > MAX_EXTRACTED_SIZE:
                    raise ValueError("Repository exceeds the 50 MB extraction limit.")

                # MVP: retain only Python source files.
                if path.suffix.lower() != ".py":
                    continue

                target = destination.joinpath(*path.parts)

                # Extra containment check before writing.
                if not target.resolve().is_relative_to(destination.resolve()):
                    raise ValueError("Unsafe extraction path detected.")

                target.parent.mkdir(parents=True, exist_ok=True)

                with archive.open(entry) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)

                python_files.append(str(target))

        if not python_files:
            raise ValueError("No Python source files found in the ZIP.")

        return {
            "repository_id": repository_id,
            "repository_path": str(destination),
            "files": python_files,
            "total_files": len(python_files),
            "status": "uploaded"
        }

    except Exception:
        shutil.rmtree(destination, ignore_errors=True)
        raise