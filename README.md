# Backup Guardian

### by mrachcore

<p align="center">
  <img src="assets/logo.png" width="220">
</p>

<p align="center">
  <b>Local backup validation & file integrity dashboard built with Python and Streamlit.</b>
</p>

<p align="center">
  Professional sysadmin-style tooling for backup verification, integrity checks, duplicate detection and reporting.
</p>

---

# 📌 Overview

Backup Guardian is a lightweight local dashboard designed to help analyze backup folders, validate backup freshness, verify file integrity, detect duplicate files, and generate reports.

The project was created as part of my learning journey during my Ausbildung as a Fachinformatiker für Systemintegration.

The application runs completely locally and does not require:

* cloud services
* paid APIs
* databases
* Docker
* external infrastructure

All file analysis is performed directly on the local machine.

---

# ✨ Features

## 🖥 Dashboard

* Modern overview page
* Quick backup validation overview
* Clean sysadmin-style UI
* Simple workflow explanation

---

## 📂 Folder Scanner

* Recursive folder scanning
* File statistics
* Largest file overview
* File extension analysis
* Modified date tracking

---

## 🕒 Backup Age Checker

* Detect outdated backups
* Configurable backup age threshold
* Status indicators:

  * OK
  * WARNING
  * CRITICAL
* Backup freshness validation

---

## 🔐 Integrity Checker

* SHA256 checksum generation
* File integrity validation
* Single file or folder hashing
* CSV checksum export

---

## 🧬 Duplicate Finder

* Duplicate file detection using SHA256 hashes
* Duplicate grouping
* Wasted storage estimation
* CSV duplicate reports

---

## 📑 Reports

* Generate local backup reports
* Plain text export
* Folder summaries
* Backup health overview

---

# 🛠 Tech Stack

| Technology   | Purpose                 |
| ------------ | ----------------------- |
| Python       | Core language           |
| Streamlit    | Dashboard UI            |
| pathlib / os | File handling           |
| hashlib      | SHA256 hashing          |
| pandas       | Tables & reports        |
| datetime     | Backup age calculations |

---

# 🎨 UI Design

The interface is inspired by:

* modern internal IT dashboards
* backup operation panels
* sysadmin workflows
* cybersecurity-inspired tooling

### Design Highlights

* Dark mode only
* Professional dashboard layout
* Clean sidebar navigation
* Modern metric cards
* Soft borders and spacing
* Status badges
* Terminal-inspired report sections
* Responsive layout

---

# 🚀 Installation & Setup

## Requirements

* Python 3.10 or newer recommended
* Local laptop or desktop
* Internet access only for installing Python packages

---

## Clone Repository

```bash
git clone https://github.com/mrachcore/backup-guardian.git
```

---

## Open Project Folder

```bash
cd backup-guardian
```

---

## Create Virtual Environment

```bash
python -m venv .venv
```

---

## Activate Virtual Environment

### Windows

```bash
.venv\Scripts\activate
```

### Linux/macOS

```bash
source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# ▶ Run The App

```bash
streamlit run app.py
```

Streamlit will print a local URL, usually:

```text
http://localhost:8501
```

Open that URL in your browser.

---

# 📂 Project Structure

```text
backup-guardian/
│
├── app.py
├── requirements.txt
├── README.md
│
├── assets/
│   └── logo.png
│
├── screenshots/
│   ├── dashboard.png
│   ├── folder-scanner.png
│   ├── backup-age-checker.png
│   ├── integrity-checker.png
│   ├── duplicate-finder.png
│   └── reports.png
│
└── utils/
    ├── file_scanner.py
    ├── checksum_tools.py
    └── report_generator.py
```

---

# 📸 Screenshots

## Dashboard

![Dashboard](screenshots/dashboard.png)

---

## Folder Scanner

![Folder Scanner](screenshots/folder-scanner.png)

---

## Backup Age Checker

![Backup Age Checker](screenshots/backup-age-checker.png)

---

## Integrity Checker

![Integrity Checker](screenshots/integrity-checker.png)

---

## Duplicate Finder

![Duplicate Finder](screenshots/duplicate-finder.png)

---

## Reports

![Reports](screenshots/reports.png)

---

# 🎯 Purpose of This Project

This project was built to:

* improve Python skills
* learn practical file handling
* understand backup validation workflows
* practice SHA256 integrity checks
* create realistic sysadmin tooling
* build a professional portfolio project

---

# 📚 What I Learned

* Recursive file scanning
* SHA256 checksum generation
* File integrity validation
* Duplicate detection logic
* Report generation
* Streamlit dashboard development
* Error handling
* Beginner-friendly project organization

---

# 🔮 Future Improvements

Possible future additions:

* ZIP backup inspection
* JSON report export
* Backup schedule tracking
* Backup comparison system
* File change history
* Multi-folder monitoring
* Cleanup assistant for duplicate files

---

# 📝 Notes

* All checks are performed locally.
* No files are uploaded anywhere.
* Large folders may take longer to scan.
* Some files may be skipped because of permission restrictions.
* Duplicate detection uses SHA256 hashes for accuracy.

---

# 👨‍💻 Author

### mrachcore

> Code. Connect. Control.

---

# 🌐 GitHub

Repository:

```text
https://github.com/mrachcore/backup-guardian
```

---

# ⚠ Disclaimer

This tool was created for educational and portfolio purposes.

Use responsibly and only on files and backup folders you are authorized to analyze.
