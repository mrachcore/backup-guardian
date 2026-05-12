import html
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.checksum_tools import checksum_for_file, checksum_for_folder, find_duplicate_files
from utils.file_scanner import check_backup_age, get_folder_summary, scan_folder
from utils.report_generator import dataframe_to_csv_bytes, format_date, generate_text_report


APP_DIR = Path(__file__).parent
LOGO_PATH = APP_DIR / "assets" / "logo.png"


st.set_page_config(
    page_title="Backup Guardian",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "BG",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css():
    """Add custom CSS to make Streamlit look like a polished IT dashboard."""
    st.markdown(
        """
        <style>
        :root {
            --bg: #071018;
            --panel: #0d1824;
            --panel-soft: #111f2d;
            --border: rgba(97, 218, 251, 0.18);
            --text: #e7f2f8;
            --muted: #94a9b8;
            --cyan: #32d5ff;
            --blue: #4f8cff;
            --green: #36d399;
            --orange: #fbbf24;
            --red: #fb7185;
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 0%, rgba(50, 213, 255, 0.12), transparent 24%),
                linear-gradient(135deg, #071018 0%, #09131f 50%, #08121b 100%);
            color: var(--text);
        }

        section[data-testid="stSidebar"] {
            background: #09131f;
            border-right: 1px solid rgba(97, 218, 251, 0.14);
        }

        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] p {
            color: var(--text);
        }

        section[data-testid="stSidebar"] img {
            border-radius: 8px;
            filter: drop-shadow(0 0 14px rgba(50, 213, 255, 0.28));
        }

        .sidebar-brand-title {
            text-align: center;
            font-size: 1.08rem;
            font-weight: 800;
            color: var(--text);
            margin-top: 0.55rem;
        }

        .sidebar-brand-subtitle {
            text-align: center;
            color: var(--cyan);
            font-size: 0.86rem;
            font-weight: 700;
            margin-top: -0.35rem;
            margin-bottom: 0.8rem;
        }

        .sidebar-brand-divider {
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(50, 213, 255, 0.42), transparent);
            margin: 0.85rem 0 1.05rem 0;
        }

        h1, h2, h3 {
            color: var(--text);
            letter-spacing: 0;
        }

        .subtle {
            color: var(--muted);
            font-size: 0.98rem;
        }

        .hero {
            padding: 26px 28px;
            border: 1px solid var(--border);
            border-radius: 8px;
            background: linear-gradient(135deg, rgba(17, 31, 45, 0.96), rgba(10, 23, 34, 0.96));
            box-shadow: 0 18px 60px rgba(0, 0, 0, 0.28);
            margin-bottom: 22px;
        }

        .hero h1 {
            margin: 0;
            font-size: 2.45rem;
        }

        .dashboard-logo-wrap img {
            border-radius: 8px;
            filter: drop-shadow(0 0 16px rgba(50, 213, 255, 0.30));
        }

        .dashboard-title-block {
            padding-top: 0.15rem;
        }

        .dashboard-title-block h1 {
            margin: 0;
            font-size: 2.45rem;
            line-height: 1.05;
        }

        .brand-small {
            color: var(--cyan);
            font-weight: 700;
            margin-top: 4px;
        }

        .card {
            padding: 20px;
            border: 1px solid var(--border);
            border-radius: 8px;
            background: rgba(13, 24, 36, 0.88);
            min-height: 120px;
        }

        .metric-card {
            padding: 18px;
            border: 1px solid rgba(97, 218, 251, 0.16);
            border-radius: 8px;
            background: rgba(13, 24, 36, 0.92);
        }

        .metric-label {
            color: var(--muted);
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .metric-value {
            color: var(--text);
            font-size: 1.55rem;
            font-weight: 800;
            margin-top: 6px;
            overflow-wrap: anywhere;
        }

        .status-badge {
            display: inline-block;
            padding: 8px 12px;
            border-radius: 999px;
            font-weight: 800;
            font-size: 0.85rem;
            border: 1px solid currentColor;
        }

        .status-ok { color: var(--green); background: rgba(54, 211, 153, 0.11); }
        .status-warning { color: var(--orange); background: rgba(251, 191, 36, 0.11); }
        .status-critical { color: var(--red); background: rgba(251, 113, 133, 0.11); }
        .status-neutral { color: var(--cyan); background: rgba(50, 213, 255, 0.10); }

        .terminal-box {
            padding: 18px;
            border: 1px solid rgba(54, 211, 153, 0.22);
            border-radius: 8px;
            background: #050a0f;
            color: #b9fbd8;
            font-family: Consolas, Monaco, monospace;
            white-space: pre-wrap;
            min-height: 280px;
        }

        div.stButton > button,
        div.stDownloadButton > button {
            border-radius: 8px;
            border: 1px solid rgba(50, 213, 255, 0.35);
            background: linear-gradient(135deg, #0ea5c7, #2563eb);
            color: white;
            font-weight: 700;
            padding: 0.55rem 1rem;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(97, 218, 251, 0.16);
            border-radius: 8px;
            background: rgba(13, 24, 36, 0.92);
            padding: 16px;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid rgba(97, 218, 251, 0.14);
            border-radius: 8px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_header(title, description=""):
    st.markdown(f"### {title}")
    if description:
        st.markdown(f"<p class='subtle'>{description}</p>", unsafe_allow_html=True)


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def info_card(title, text):
    st.markdown(
        f"""
        <div class="card">
            <h3>{title}</h3>
            <p class="subtle">{text}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge(status):
    status_class = {
        "OK": "status-ok",
        "WARNING": "status-warning",
        "CRITICAL": "status-critical",
    }.get(status, "status-neutral")

    st.markdown(
        f"<span class='status-badge {status_class}'>{status}</span>",
        unsafe_allow_html=True,
    )


def terminal_box(text):
    st.markdown(f"<div class='terminal-box'>{html.escape(text)}</div>", unsafe_allow_html=True)


def show_errors(errors):
    if errors:
        with st.expander("Warnings and skipped files"):
            for error in errors[:50]:
                st.warning(error)


def create_branding_section(location="sidebar"):
    """Render Backup Guardian branding.

    Replace assets/logo.png later if you want to use a different logo.
    The sidebar version uses Streamlit's native image support for responsiveness.
    """
    if location == "sidebar":
        # Sidebar branding is rendered once above the navigation menu.
        if LOGO_PATH.exists():
            left, center, right = st.sidebar.columns([1, 3, 1])
            with center:
                st.image(str(LOGO_PATH), width=140)
        else:
            st.sidebar.warning("Logo not found: assets/logo.png")

        st.sidebar.markdown(
            """
            <div class="sidebar-brand-title">Backup Guardian</div>
            <div class="sidebar-brand-subtitle">by mrachcore</div>
            <div class="sidebar-brand-divider"></div>
            """,
            unsafe_allow_html=True,
        )
        return

    # Main dashboard branding uses a smaller logo beside the page title.
    header_cols = st.columns([0.13, 0.87], vertical_alignment="center")
    with header_cols[0]:
        st.markdown('<div class="dashboard-logo-wrap">', unsafe_allow_html=True)
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=88)
        st.markdown("</div>", unsafe_allow_html=True)

    with header_cols[1]:
        st.markdown(
            """
            <div class="dashboard-title-block">
                <h1>Backup Guardian</h1>
                <div class="brand-small">by mrachcore</div>
                <p class="subtle">Local backup validation & file integrity dashboard</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def page_dashboard():
    with st.container(border=True):
        create_branding_section("dashboard")

    st.info("A local backup validation and file integrity dashboard built with Python and Streamlit.")
    st.write(
        "Backup Guardian helps a junior sysadmin inspect backup folders, validate backup age, "
        "create SHA256 checksums, find duplicate files, and export simple reports."
    )

    cols = st.columns(5)
    cards = [
        ("Folder scanning", "Analyze file counts, sizes, extensions, and timestamps."),
        ("Backup age validation", "Check whether a backup folder contains recent files."),
        ("SHA256 integrity checks", "Generate hashes to verify file integrity later."),
        ("Duplicate detection", "Find identical files by comparing SHA256 hashes."),
        ("Report export", "Create text and CSV reports for documentation."),
    ]

    for col, (title, text) in zip(cols, cards):
        with col:
            info_card(title, text)

    section_header("How to use")
    st.write("1. Select or enter a backup folder path")
    st.write("2. Scan files")
    st.write("3. Check backup age")
    st.write("4. Generate checksums")
    st.write("5. Export report")


def page_folder_scanner():
    section_header("Folder Scanner", "Scan a local backup folder and review file metadata.")
    folder_path = st.text_input("Folder path", placeholder=r"C:\Users\Name\Backups")

    if st.button("Scan Folder", type="primary"):
        files_df, errors = scan_folder(folder_path)

        if files_df.empty:
            st.warning("No files were found, or the folder could not be scanned.")
            show_errors(errors)
            return

        summary = get_folder_summary(files_df)
        cols = st.columns(4)
        with cols[0]:
            metric_card("Total files", summary["total_files"])
        with cols[1]:
            metric_card("Total size", summary["total_size_readable"])
        with cols[2]:
            metric_card("File types", summary["file_type_count"])
        with cols[3]:
            metric_card("Largest file", summary["largest_file_size"])

        cols = st.columns(2)
        with cols[0]:
            st.write(f"Newest file date: `{format_date(summary['newest_file_date'])}`")
        with cols[1]:
            st.write(f"Oldest file date: `{format_date(summary['oldest_file_date'])}`")

        st.write(f"Largest file: `{summary['largest_file_name']}`")
        show_errors(errors)

        section_header("Scanned files")
        extensions = ["All"] + sorted(files_df["extension"].unique().tolist())
        selected_extension = st.selectbox("Filter by extension", extensions)
        sort_option = st.selectbox("Sort by", ["Modified date newest", "Size largest", "File name"])

        display_df = files_df.copy()
        if selected_extension != "All":
            display_df = display_df[display_df["extension"] == selected_extension]

        if sort_option == "Modified date newest":
            display_df = display_df.sort_values("modified_date", ascending=False)
        elif sort_option == "Size largest":
            display_df = display_df.sort_values("size_bytes", ascending=False)
        else:
            display_df = display_df.sort_values("file_name", ascending=True)

        st.dataframe(display_df, use_container_width=True, hide_index=True)
        section_header("Top 10 largest files")
        st.dataframe(
            files_df.sort_values("size_bytes", ascending=False).head(10),
            use_container_width=True,
            hide_index=True,
        )


def page_backup_age():
    section_header(
        "Backup Age Checker",
        "This check helps verify whether a backup folder contains recent backup files.",
    )
    folder_path = st.text_input("Folder path", placeholder="/home/user/backups")
    max_age_days = st.number_input("Maximum allowed backup age in days", min_value=1, value=7)

    if st.button("Check Backup Age", type="primary"):
        result = check_backup_age(folder_path, int(max_age_days))
        status_badge(result["status"])
        st.write(result["message"])

        cols = st.columns(4)
        with cols[0]:
            metric_card("Backup age", "-" if result["age_days"] is None else f"{result['age_days']} days")
        with cols[1]:
            metric_card("Threshold", f"{result['threshold_days']} days")
        with cols[2]:
            metric_card("Newest file", result["newest_file"] or "-")
        with cols[3]:
            metric_card("Newest date", format_date(result["newest_date"]))

        st.write("Newest backup path:")
        st.code(result["newest_path"] or "-", language="text")
        show_errors(result.get("errors", []))


def page_integrity_checker():
    section_header(
        "Integrity Checker",
        "Checksums help verify whether files changed or became corrupted.",
    )
    mode = st.radio("Checksum mode", ["Single file", "Folder"], horizontal=True)

    if mode == "Single file":
        file_path = st.text_input("File path", placeholder=r"C:\Users\Name\Backups\backup.zip")
        if st.button("Calculate SHA256", type="primary"):
            result, message = checksum_for_file(file_path)
            if not result:
                st.error(message)
                return

            result_df = pd.DataFrame([result])
            st.dataframe(result_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download checksum CSV",
                dataframe_to_csv_bytes(result_df),
                "backup_guardian_checksum.csv",
                "text/csv",
            )
    else:
        folder_path = st.text_input("Folder path", placeholder=r"C:\Users\Name\Backups")
        max_files = st.number_input("Maximum files to hash", min_value=1, max_value=500, value=50)
        st.warning("Hashing many or very large files can take time. Start with a small limit.")

        if st.button("Calculate Folder Checksums", type="primary"):
            progress_bar = st.progress(0)
            result_df, errors = checksum_for_folder(
                folder_path,
                int(max_files),
                progress_callback=lambda value: progress_bar.progress(value),
            )

            if result_df.empty:
                st.warning("No checksums were generated.")
            else:
                st.dataframe(result_df, use_container_width=True, hide_index=True)
                st.download_button(
                    "Download checksum CSV",
                    dataframe_to_csv_bytes(result_df),
                    "backup_guardian_checksums.csv",
                    "text/csv",
                )

            show_errors(errors)


def page_duplicate_finder():
    section_header("Duplicate Finder", "Find duplicate files by comparing SHA256 hashes.")
    folder_path = st.text_input("Folder path", placeholder=r"C:\Users\Name\Backups")
    cols = st.columns(2)
    with cols[0]:
        max_file_size_mb = st.number_input("Maximum file size to hash in MB", min_value=1, value=500)
    with cols[1]:
        max_files = st.number_input("Maximum number of files to scan", min_value=1, max_value=2000, value=200)

    if st.button("Find Duplicates", type="primary"):
        progress_bar = st.progress(0)
        duplicate_df, summary, errors = find_duplicate_files(
            folder_path,
            int(max_file_size_mb),
            int(max_files),
            progress_callback=lambda value: progress_bar.progress(value),
        )

        cols = st.columns(4)
        with cols[0]:
            metric_card("Scanned files", summary["scanned_files"])
        with cols[1]:
            metric_card("Duplicate groups", summary["duplicate_groups"])
        with cols[2]:
            metric_card("Duplicate files", summary["duplicate_files"])
        with cols[3]:
            metric_card("Possible wasted space", summary["wasted_space_readable"])

        if duplicate_df.empty:
            st.success("No duplicate files were found with the selected limits.")
        else:
            st.dataframe(duplicate_df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download duplicate report CSV",
                dataframe_to_csv_bytes(duplicate_df),
                "backup_guardian_duplicates.csv",
                "text/csv",
            )

        show_errors(errors)


def page_reports():
    section_header("Reports", "Generate a clean local text report from a folder scan.")
    folder_path = st.text_input("Folder path", placeholder=r"C:\Users\Name\Backups")
    threshold_days = st.number_input("Backup age threshold in days", min_value=1, value=7)

    if st.button("Generate Report", type="primary"):
        report_text, files_df, errors = generate_text_report(folder_path, int(threshold_days))
        terminal_box(report_text)
        st.download_button(
            "Download TXT report",
            report_text.encode("utf-8"),
            "backup_guardian_report.txt",
            "text/plain",
        )

        if not files_df.empty:
            st.download_button(
                "Download scanned file list CSV",
                dataframe_to_csv_bytes(files_df),
                "backup_guardian_file_list.csv",
                "text/csv",
            )

        show_errors(errors)


def page_about():
    st.markdown(
        """
        <div class="hero">
            <h1>Backup Guardian</h1>
            <div class="brand-small">by mrachcore</div>
            <p class="subtle">Local backup validation & file integrity dashboard</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write(
        "Backup Guardian is a local backup validation and file integrity dashboard created as part "
        "of my learning path during my Ausbildung as Fachinformatiker fuer Systemintegration."
    )
    st.write("It helps check backup freshness, detect duplicate files, generate checksums, and create reports.")

    badges = [
        "Python",
        "Streamlit",
        "File Handling",
        "Backup Validation",
        "SHA256",
        "Reporting",
        "Automation",
        "Sysadmin Tools",
    ]
    st.markdown(" ".join([f"`{badge}`" for badge in badges]))
    st.markdown("[GitHub repository placeholder](https://github.com/mrachcore/backup-guardian)")
    st.info("This tool does not upload files anywhere. All checks are performed locally.")


def sidebar_navigation():
    create_branding_section("sidebar")
    return st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Folder Scanner",
            "Backup Age Checker",
            "Integrity Checker",
            "Duplicate Finder",
            "Reports",
            "About",
        ],
        label_visibility="collapsed",
    )


def main():
    load_css()
    page = sidebar_navigation()

    pages = {
        "Dashboard": page_dashboard,
        "Folder Scanner": page_folder_scanner,
        "Backup Age Checker": page_backup_age,
        "Integrity Checker": page_integrity_checker,
        "Duplicate Finder": page_duplicate_finder,
        "Reports": page_reports,
        "About": page_about,
    }

    pages[page]()


if __name__ == "__main__":
    main()
