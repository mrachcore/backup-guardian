import hashlib
from pathlib import Path

import pandas as pd

from utils.file_scanner import bytes_to_human, scan_folder, validate_file_path


def calculate_sha256(file_path):
    """Calculate a SHA256 checksum by reading the file in small chunks."""
    path = Path(file_path)
    sha256_hash = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()


def checksum_for_file(file_path):
    """Return checksum information for a single file."""
    is_valid, path, message = validate_file_path(file_path)
    if not is_valid:
        return None, message

    try:
        file_hash = calculate_sha256(path)
        size = path.stat().st_size
    except PermissionError:
        return None, "Permission denied while reading this file."
    except OSError as error:
        return None, f"Could not read this file: {error}"

    return {
        "file_name": path.name,
        "full_path": str(path),
        "size_bytes": size,
        "size_readable": bytes_to_human(size),
        "sha256": file_hash,
    }, ""


def checksum_for_folder(folder_path, max_files=50, progress_callback=None):
    """Calculate SHA256 checksums for files in a folder."""
    files_df, errors = scan_folder(folder_path)

    if files_df.empty:
        return pd.DataFrame(), errors

    limited_files = files_df.head(max_files)
    results = []
    total_files = len(limited_files)

    for index, row in enumerate(limited_files.itertuples(), start=1):
        try:
            file_hash = calculate_sha256(row.full_path)
            results.append(
                {
                    "file_name": row.file_name,
                    "full_path": row.full_path,
                    "size_bytes": row.size_bytes,
                    "size_readable": row.size_readable,
                    "sha256": file_hash,
                }
            )
        except PermissionError:
            errors.append(f"Permission denied while hashing: {row.full_path}")
        except OSError as error:
            errors.append(f"Could not hash file: {row.full_path} ({error})")

        if progress_callback:
            progress_callback(index / total_files)

    if len(files_df) > max_files:
        errors.append(f"Checksum calculation was limited to the first {max_files} files.")

    return pd.DataFrame(results), errors


def find_duplicate_files(folder_path, max_file_size_mb=500, max_files=200, progress_callback=None):
    """Find duplicate files by grouping files with the same SHA256 hash."""
    files_df, errors = scan_folder(folder_path)

    if files_df.empty:
        return pd.DataFrame(), {
            "scanned_files": 0,
            "duplicate_groups": 0,
            "duplicate_files": 0,
            "wasted_space_bytes": 0,
            "wasted_space_readable": "0 B",
        }, errors

    max_size_bytes = max_file_size_mb * 1024 * 1024
    matching_files_count = len(files_df[files_df["size_bytes"] <= max_size_bytes])
    files_df = files_df[files_df["size_bytes"] <= max_size_bytes].head(max_files)

    hash_groups = {}
    total_files = len(files_df)

    for index, row in enumerate(files_df.itertuples(), start=1):
        try:
            file_hash = calculate_sha256(row.full_path)
            if file_hash not in hash_groups:
                hash_groups[file_hash] = []

            hash_groups[file_hash].append(
                {
                    "path": row.full_path,
                    "size_bytes": row.size_bytes,
                    "size_readable": row.size_readable,
                }
            )
        except PermissionError:
            errors.append(f"Permission denied while hashing: {row.full_path}")
        except OSError as error:
            errors.append(f"Could not hash file: {row.full_path} ({error})")

        if progress_callback and total_files > 0:
            progress_callback(index / total_files)

    duplicate_rows = []
    group_number = 1
    wasted_space = 0

    for file_hash, files in hash_groups.items():
        if len(files) <= 1:
            continue

        file_size = files[0]["size_bytes"]
        wasted_space = wasted_space + file_size * (len(files) - 1)

        for duplicate_file in files:
            duplicate_rows.append(
                {
                    "group": group_number,
                    "sha256": file_hash,
                    "file_path": duplicate_file["path"],
                    "size_bytes": duplicate_file["size_bytes"],
                    "size_readable": duplicate_file["size_readable"],
                }
            )

        group_number = group_number + 1

    duplicate_df = pd.DataFrame(duplicate_rows)
    duplicate_groups = 0 if duplicate_df.empty else int(duplicate_df["group"].nunique())

    summary = {
        "scanned_files": int(total_files),
        "duplicate_groups": duplicate_groups,
        "duplicate_files": int(len(duplicate_df)),
        "wasted_space_bytes": int(wasted_space),
        "wasted_space_readable": bytes_to_human(wasted_space),
    }

    if matching_files_count > max_files:
        errors.append(f"Duplicate scan was limited to {max_files} files.")

    return duplicate_df, summary, errors
