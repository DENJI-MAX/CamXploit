# CamXploit Pro 4.0
### Bavon Security Edition

<div align="center">

![CamXploit banner](assets/camxploit-banner.svg)

**A modular CCTV security-assessment toolkit with an interactive terminal interface and structured reporting.**

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-444444?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/License-AGPL--3.0-8b1e35?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/Version-4.0-bb304b?style=for-the-badge)](#)

</div>

---

## Overview

CamXploit Pro brings camera-service discovery, device fingerprinting, configuration observations, risk summaries, and report generation into one Python command-line project.

The planned workflow combines an interactive terminal menu with command-line options. Assessment results can be organized into **HTML, JSON, and CSV** reports for review and documentation.

> [!IMPORTANT]
> **Authorized environments only.** Use this project solely with devices and networks you own or have explicit written permission to assess. Never test public or third-party systems without authorization. Follow applicable laws and the agreed scope of work.

## Features at a glance

| Area | Description |
| --- | --- |
| Interactive terminal | Enter targets, adjust settings, review results, and create reports. |
| Target input | Supports individual addresses, hostnames, and scoped target lists. |
| Device fingerprinting | Organizes available service-banner and response information. |
| Security observations | Highlights configuration concerns and potential exposure indicators. |
| CVE matching | Surfaces possible product/version matches for manual verification. |
| Protocol checks | Includes checks related to RTSP and ONVIF responses. |
| Risk summaries | Groups observations by severity and provides remediation-oriented notes. |
| Report formats | Exports findings as HTML, JSON, and CSV. |
| Bavon interface | Crimson-and-bone visual theme with selectable terminal branding. |

## Requirements

- Python **3.9 or newer**
- Windows or Linux
- Network access to an authorized test environment

## Installation

1. Download the repository using **Code → Download ZIP**.
2. Extract the archive.
3. Open a terminal in the extracted project directory.
4. Install the project dependencies:

```bash
pip install -r requirements.txt
```

If your system does not recognize `pip`, use:

```bash
python -m pip install -r requirements.txt
```

## Launch

Start the interactive terminal menu from the project directory:

```bash
python -m camxploit
```

To install the package for command-line use:

```bash
pip install .
```

> **Repository note:** The current GitHub tree contains the README, license, and banner asset. The application source package and dependency manifest are not present in this commit yet, so the launch and installation commands will work once those project files have been added.

## Command-line options

The application is designed to provide options for:

| Option | Purpose |
| --- | --- |
| `-y` | Skip the interactive authorization confirmation. |
| `--no-creds` | Disable default-credential checks. |
| `--screenshots` | Save snapshots from reachable, authorized camera endpoints. |
| `--timeout` | Configure the connection timeout. |
| `--threads` | Configure worker concurrency. |
| `--logo` | Choose the terminal logo style: `skull`, `mark`, or `off`. |
| `-o` | Select the report output directory. |

Keep all testing within the written authorization scope. Avoid collecting images or device data unless they are necessary and explicitly permitted.

## Target lists

For an authorized lab inventory, a target list can contain one approved device entry per line. Lines beginning with `#` are comments.

Example format:

```text
# Authorized lab inventory
# Add only systems covered by your permission
192.0.2.10
192.0.2.20
```

The addresses above are documentation-only examples from the TEST-NET range and are not real public camera targets.

## Reports

By default, report files are organized in `camxploit_output`, or in the directory selected with the output option.

| Format | Best for |
| --- | --- |
| **HTML** | Reading a visual summary in a browser. |
| **JSON** | Structured data and further processing. |
| **CSV** | Reviewing tabular findings in spreadsheet software. |

Treat reports, network details, and any collected media as sensitive information. Store them securely and share them only with authorized people.

## Visual identity

The Bavon Security Edition uses a crimson-and-bone visual theme and a custom project banner.

The current repository includes the banner asset. Genuine terminal screenshots may be added here in a future update; sample images should never be presented as real application output.

## Responsible-use checklist

- [ ] Obtain written permission before testing.
- [ ] Confirm the exact devices and network ranges in scope.
- [ ] Follow the approved testing window and rules of engagement.
- [ ] Collect only the information needed for the assessment.
- [ ] Protect reports, addresses, device details, and snapshots.
- [ ] Verify possible CVE matches against the exact model and firmware.
- [ ] Report findings responsibly and include practical remediation notes.

## License

This project includes a `LICENSE` file. Review it for the applicable terms. The project metadata identifies **AGPL-3.0**.

## Credits

**CamXploit Pro 4.0 · Bavon Security Edition**  
Maintained by **[DENJI-MAX](https://github.com/DENJI-MAX)**.

---

<div align="center">

*Built for authorized security assessment, clear reporting, and responsible research.*

</div>
