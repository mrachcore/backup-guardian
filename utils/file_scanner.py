from datetime import datetime
from pathlib import Path

import pandas as pd


def bytes_to_human(size_bytes):
    """Convert a file size in bytes into a readable value."""
    try:
        size = float(size_bytes)
    except (TypeError, ValueError):
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    unit_index = 0

    while size >= 1024 and unit_index < len(units) - 1:
        size = size / 1024
        unit_index = unit_index + 1

    if unit_index == 0:
        return f"{int(size)} {units[unit_index]}"
    return f"{size:.2f} {units[unit_index]}"


def validate_folder_path(folder_path):
    """Check whether a folder path exists and is usable."""
    if not folder_path or not folder_path.strip():
        return False, None, "Please enter a folder path."

    path = Path(folder_path).expanduser()

    if not path.exists():
        return False, path, "The selected path does not exist."

    if not path.is_dir():
        return False, path, "The selected path is not a folder."

    return True, path, ""


def validate_file_path(file_path):
    """Check whether a file path exists and is usable."""
    if not file_path or not file_path.strip():
        return False, None, "Please enter a file path."

    path = Path(file_path).expanduser()

    if not path.exists():
        return False, path, "The selected file does not exist."

    if not path.is_file():
        return False, path, "The selected path is not a file."

    return True, path, ""


def get_file_dates(file_path):
    """Return modified and created dates for a file."""
    stats = file_path.stat()
    modified = datetime.fromtimestamp(stats.st_mtime)
    created = datetime.fromtimestamp(stats.st_ctime)
    return modified, created


def scan_folder(folder_path):
    """Scan a folder recursively and return file information as a DataFrame."""
    is_valid, path, message = validate_folder_path(folder_path)
    if not is_valid:
        return pd.DataFrame(), [message]

    rows = []
    errors = []

    try:
        files = path.rglob("*")
    except PermissionError:
        return pd.DataFrame(), ["Permission denied while opening the folder."]

    for file_path in files:
        try:
            if not file_path.is_file():
                continue

            stats = file_path.stat()
            modified, created = get_file_dates(file_path)
            extension = file_path.suffix.lower() if file_path.suffix else "[no extension]"

            rows.append(
                {
                    "file_name": file_path.name,
                    "full_path": str(file_path),
                    "extension": extension,
                    "size_bytes": stats.st_size,
                    "size_mb": round(stats.st_size / (1024 * 1024), 3),
                    "size_readable": bytes_to_human(stats.st_size),
                    "modified_date": modified,
                    "created_date": created,
                }
            )
        except PermissionError:
            errors.append(f"Skipped unreadable file: {file_path}")
        except OSError as error:
            errors.append(f"Skipped file because of an OS error: {file_path} ({error})")

    return pd.DataFrame(rows), errors


def get_folder_summary(files_df):
    """Create simple summary values for a scanned folder."""
    if files_df.empty:
        return {
            "total_files": 0,
            "total_size_bytes": 0,
            "total_size_readable": "0 B",
            "newest_file_date": None,
            "oldest_file_date": None,
            "largest_file_name": "-",
            "largest_file_size": "0 B",
            "file_type_count": 0,
        }

    largest_row = files_df.sort_values("size_bytes", ascending=False).iloc[0]
    total_size = int(files_df["size_bytes"].sum())

    return {
        "total_files": int(len(files_df)),
        "total_size_bytes": total_size,
        "total_size_readable": bytes_to_human(total_size),
        "newest_file_date": files_df["modified_date"].max(),
        "oldest_file_date": files_df["modified_date"].min(),
        "largest_file_name": largest_row["file_name"],
        "largest_file_size": largest_row["size_readable"],
        "file_type_count": int(files_df["extension"].nunique()),
    }


def check_backup_age(folder_path, max_age_days):
    """Find the newest file in a folder and rate the backup freshness."""
    files_df, errors = scan_folder(folder_path)

    if files_df.empty:
        return {
            "status": "NO FILES",
            "message": "No files were found in this folder.",
            "newest_file": None,
            "newest_path": None,
            "newest_date": None,
            "age_days": None,
            "threshold_days": max_age_days,
            "errors": errors,
        }

    newest_row = files_df.sort_values("modified_date", ascending=False).iloc[0]
    now = datetime.now()
    age_days = (now - newest_row["modified_date"]).days

    if age_days <= max_age_days:
        status = "OK"
        message = "The backup folder contains recent files."
    elif age_days <= max_age_days * 2:
        status = "WARNING"
        message = "The newest backup is older than the selected threshold."
    else:
        status = "CRITICAL"
        message = "The backup folder may be too old and should be checked."

    return {
        "status": status,
        "message": message,
        "newest_file": newest_row["file_name"],
        "newest_path": newest_row["full_path"],
        "newest_date": newest_row["modified_date"],
        "age_days": int(age_days),
        "threshold_days": int(max_age_days),
        "errors": errors,
    }
