<!-- CAMXPLOIT PRO | BAVON SECURITY EDITION -->
<div align="center">

<img src="assets/camxploit-banner.svg" width="100%" alt="CamXploit Pro 4.0 - Bavon Security Edition" />

<br/>

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-AGPL--3.0-8b1e35?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-444444?style=for-the-badge)](#)
[![Version](https://img.shields.io/badge/Version-4.0-bb304b?style=for-the-badge)](#)

**A modular CCTV security assessment toolkit with an interactive terminal panel and structured reports.**

</div>

---

## ✦ Overview

CamXploit Pro 4.0 is the Bavon Security Edition of CamXploit. It brings camera-service discovery, device fingerprinting, configuration checks, risk summaries, and report generation together in a Python command-line application.

The project includes an interactive terminal menu as well as direct command-line execution. Results can be exported to HTML, JSON, and CSV for review and documentation.

> **Authorized use only.** Use this software only on devices and networks that you own or are explicitly authorized in writing to assess. Do not scan public or third-party systems without permission. Follow local laws and your organization's rules of engagement.

## ✦ Highlights

- **Interactive terminal panel:** enter targets, adjust settings, rescan, and generate reports.
- **Flexible target input:** individual IP addresses, IP:PORT values, CIDR notation, ranges, hostnames, and target files.
- **Camera fingerprinting:** identify camera brands using available web responses and service banners.
- **Security findings:** organize configuration observations and potential exposure indicators.
- **CVE fingerprint matching:** surface possible matches for manual verification against the exact product and firmware version.
- **RTSP and ONVIF checks:** inspect supported camera-service endpoints and protocol responses.
- **Risk summary:** group findings by severity and provide remediation-oriented notes.
- **Multiple report formats:** HTML, JSON, and CSV output.
- **Bavon visual identity:** crimson-and-bone theme with selectable terminal logos.

## ✦ Requirements

- Python 3.9 or newer
- Windows, Linux, or another Python-compatible terminal environment
- Network access to the authorized test environment

## ✦ Installation

Download the repository ZIP from GitHub and extract it. Open a terminal in the `CamXploit-Bavon` folder, then install the dependencies:

```bash
pip install -r requirements.txt
```

If `pip` is not recognized, try:

```bash
python -m pip install -r requirements.txt
```

## ✦ Run the interactive menu

From the project folder:

```bash
python -m camxploit
```

The interactive menu lets you enter an authorized target, adjust settings, and create reports.

To install the package for command-line use:

```bash
pip install .
```

## ✦ Command-line use

For a single device or a specifically authorized test range:

```bash
python -m camxploit 192.168.1.64
python -m camxploit 192.168.1.64:85
python -m camxploit --file targets.txt --all
python -m camxploit 192.168.1.64 --no-creds -y
```

Only use range-based targets, credential checks, and snapshot collection inside a test environment for which you have explicit authorization.

## ✦ Common options

| Option | Description |
| --- | --- |
| `-y` | Skip the interactive authorization confirmation |
| `--no-creds` | Disable default-credential checks |
| `--screenshots` | Save snapshots from reachable camera endpoints |
| `--timeout 2` | Set the connection timeout in seconds |
| `--threads 200` | Set the worker count |
| `--logo skull` | Display the full skull logo |
| `--logo mark` | Display the Bavon letter mark |
| `--logo off` | Disable the logo |
| `-o folder` | Choose the report output folder |

## ✦ Target file format

A target file such as `targets.txt` contains one authorized IP, range, or CIDR entry per line. Lines beginning with `#` are treated as comments.

Example:

```text
# Authorized lab devices
192.168.1.64
192.168.1.80
```

## ✦ Reports

Reports are saved in `camxploit_output` by default, or in the folder supplied with `-o`.

- **HTML:** open the report in a browser for a visual summary.
- **JSON:** structured output for programmatic review.
- **CSV:** tabular findings for spreadsheets and other analysis tools.

## ✦ Screenshots and visuals

The repository includes a custom Bavon Security banner. The source archive provided for this update did not contain terminal screenshots or camera preview images, so no fabricated screenshots are presented as real application output. Add genuine screenshots from your own authorized lab to this section when available.

## ✦ Responsible use

- Obtain written permission before testing devices or networks you do not own.
- Keep testing within the agreed scope and time window.
- Treat snapshots, IP addresses, device details, and reports as sensitive information.
- Do not publish scan results or camera images belonging to other people.
- Verify CVE matches against the exact model and firmware before drawing conclusions.

## ✦ License and credits

This project includes its existing `LICENSE` file. Review that file for the applicable license terms. The package metadata identifies AGPL-3.0.

**CamXploit Pro 4.0 · Bavon Security Edition**  
Maintained by **DENJI-MAX**.

---

<div align="center">
<sub>Built for authorized security assessment, clear reporting, and responsible research.</sub>
</div>
