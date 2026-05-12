import io

import pandas as pd

from utils.file_scanner import check_backup_age, get_folder_summary, scan_folder


def dataframe_to_csv_bytes(dataframe):
    """Convert a pandas DataFrame into downloadable CSV bytes."""
    csv_buffer = io.StringIO()
    dataframe.to_csv(csv_buffer, index=False)
    return csv_buffer.getvalue().encode("utf-8")


def format_date(value):
    """Format datetime values for reports and UI text."""
    if value is None or pd.isna(value):
        return "-"
    return value.strftime("%Y-%m-%d %H:%M:%S")


def generate_text_report(folder_path, threshold_days):
    """Create a plain text backup report from a folder scan."""
    files_df, scan_errors = scan_folder(folder_path)
    summary = get_folder_summary(files_df)
    age_result = check_backup_age(folder_path, threshold_days)

    lines = [
        "Backup Guardian Report",
        "by mrachcore",
        "",
        "Folder:",
        str(folder_path),
        "",
        "Summary:",
        f"- Total files: {summary['total_files']}",
        f"- Total size: {summary['total_size_readable']}",
        f"- Newest file date: {format_date(summary['newest_file_date'])}",
        f"- Oldest file date: {format_date(summary['oldest_file_date'])}",
        f"- File extensions: {summary['file_type_count']}",
        f"- Largest file: {summary['largest_file_name']} ({summary['largest_file_size']})",
        "",
        "Backup Age Status:",
        f"- Status: {age_result['status']}",
        f"- Message: {age_result['message']}",
        f"- Newest backup file: {age_result['newest_file'] or '-'}",
        f"- Newest backup path: {age_result['newest_path'] or '-'}",
        f"- Newest backup date: {format_date(age_result['newest_date'])}",
        f"- Backup age in days: {age_result['age_days'] if age_result['age_days'] is not None else '-'}",
        f"- Threshold in days: {threshold_days}",
        "",
        "Top Largest Files:",
    ]

    if files_df.empty:
        lines.append("- No files found.")
    else:
        top_files = files_df.sort_values("size_bytes", ascending=False).head(10)
        for row in top_files.itertuples():
            lines.append(f"- {row.file_name} | {row.size_readable} | {row.full_path}")

    all_errors = scan_errors + age_result.get("errors", [])
    if all_errors:
        lines.extend(["", "Warnings:"])
        for error in all_errors[:20]:
            lines.append(f"- {error}")

    return "\n".join(lines), files_df, all_errors
