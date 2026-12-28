<div align="center">

<img src="assets/camxploit-banner.svg" alt="Bavon Security / CamXploit Pro" width="100%">

<h1>CAMXPLOIT PRO</h1>
<h3>BAVON SECURITY EDITION</h3>

<p><b>CCTV Exposure Assessment · Terminal Interface · Visual Security Reports</b></p>
<p><i>See what the cameras expose.</i></p>

<a href="https://github.com/DENJI-MAX/CamXploit"><img src="https://img.shields.io/badge/PROJECT-CAMXPLOIT-ff304f?style=for-the-badge&logo=github&logoColor=white" alt="Project"></a>
<img src="https://img.shields.io/badge/RELEASE-FIRST_PUBLIC_RELEASE-171717?style=for-the-badge" alt="First public release">
<img src="https://img.shields.io/badge/PYTHON-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+">
<img src="https://img.shields.io/badge/PLATFORM-WINDOWS%20%7C%20LINUX-555555?style=for-the-badge" alt="Windows and Linux">
<img src="https://img.shields.io/badge/LICENSE-AGPL--3.0-yellow?style=for-the-badge" alt="AGPL-3.0">

</div>

---

<div align="center">

### ⚠️ AUTHORIZED SECURITY TESTING ONLY

**Use CamXploit only on devices and networks you own, or where you have explicit written permission.**

</div>

> **Release identity:** This repository represents the **first publicly distributed release** of CamXploit Pro. The application identifies itself as version **4.0.0**. This page documents that release; it is not an announcement of a newer version.

## ◈ What is CamXploit?

**CamXploit Pro** is a Python-based CCTV exposure-assessment project from **Bavon Security**. It brings service observations, device identification clues, configuration findings, risk summaries, and report generation together in a terminal-driven workflow.

The project is designed to make assessment results easier to review. Instead of leaving observations scattered across terminal output, CamXploit can organize findings into structured summaries and a standalone HTML report.

<div align="center">

| TERMINAL EXPERIENCE | REPORTING EXPERIENCE |
|:---:|:---:|
| Interactive text interface | Standalone HTML report |
| Organized assessment output | Structured finding summaries |
| Clear status and risk presentation | JSON and CSV data exports |

</div>

## ◈ Visual identity

<div align="center">

### BAVON SECURITY · BRAND MARK

<img src="assets/camxploit-preview-mark-fixed%20(2).png" alt="Bavon Security logo mark" width="520">

### CAMXPLOIT PRO · TERMINAL SPLASH

<img src="assets/camxploit-preview-skull-fixed.png" alt="CamXploit Pro skull terminal artwork" width="720">

### CAMXPLOIT PRO · HTML EXPOSURE REPORT

<img src="assets/preview-report.png" alt="CamXploit Pro sample HTML exposure report" width="100%">

<sub>Preview images are included in the repository under <code>assets/</code>.</sub>

</div>

The application uses a dark terminal aesthetic with red accents and Bavon Security ASCII artwork. Its report view follows the same visual direction: a dark interface, high-contrast severity indicators, summary cards, charts, and remediation notes.

The report is intended to help an authorized operator review the results of an assessment and decide which defensive configuration issues should be addressed first.

## ◈ Highlights

<table>
<tr>
<td width="50%" valign="top">

### 🖥 Terminal interface
A terminal-based control panel with a consistent visual theme and structured output.

</td>
<td width="50%" valign="top">

### 📡 Device observations
Organizes device and service identification information collected during an authorized assessment.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🧩 Configuration review
Presents observations such as exposed interfaces, transport-security concerns, and reachable services.

</td>
<td width="50%" valign="top">

### 🛡 Risk overview
Groups findings by severity to make review and remediation prioritization easier.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 📊 HTML report
Creates a browser-readable report with summary information, risk visualization, and finding details.

</td>
<td width="50%" valign="top">

### 📁 Structured exports
Supports report data in HTML, JSON, and CSV formats for review and record keeping.

</td>
</tr>
</table>

## ◈ Installation

### Requirements

| Requirement | Version / detail |
|:--|:--|
| Python | 3.9 or newer |
| Git | Required to clone the repository |
| Operating system | Windows 10/11 or Linux |
| Network | Internet access for the initial download and package installation |

The project dependencies are declared in `requirements.txt`. A virtual environment is recommended so the project's Python packages remain separate from other applications.

### 🪟 Windows 10 / 11

1. Install Python and Git if they are not already installed.
2. Open **PowerShell** or **Command Prompt**.
3. Copy and run the following commands:

```powershell
git clone https://github.com/DENJI-MAX/CamXploit.git
cd CamXploit

py -3 -m venv .venv
.venv\Scripts\activate

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install .

python -m camxploit
```

<details>
<summary><b>Windows: if the Python launcher command is not recognized</b></summary>

If `py -3` is unavailable but Python is installed and available in PATH, create the environment with:

```powershell
python -m venv .venv
```

Then continue with the activation and installation commands above.

</details>

### 🐧 Linux

1. Install Python 3, pip, Git, and the virtual-environment package using your distribution's package manager.
2. Open a terminal.
3. Copy and run:

```bash
git clone https://github.com/DENJI-MAX/CamXploit.git
cd CamXploit

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install .

python -m camxploit
```

<details>
<summary><b>Debian / Ubuntu: virtual environment support</b></summary>

If Python reports that the venv module is missing, install the `python3-venv` package for your installed Python version, then repeat the environment-creation command.

</details>

## ◈ Launching the application

After installation, the application can be started from the repository directory while the virtual environment is active:

```bash
python -m camxploit
```

On Windows, activate the environment first:

```powershell
.venv\Scripts\activate
python -m camxploit
```

On Linux:

```bash
source .venv/bin/activate
python -m camxploit
```

When launched without a target argument, the application opens its interactive interface. Read the on-screen information carefully and make sure the assessment scope is authorized before proceeding.

### Starting it again later

You do not need to clone or install the project again. Open a terminal in the existing `CamXploit` folder, activate the virtual environment using the relevant command above, and launch the application.

## ◈ Understanding the reports

CamXploit's report output is designed to make assessment results easier to understand and document.

| Report section | What it communicates |
|:--|:--|
| Summary | A high-level overview of the assessment |
| Risk overview | A visual grouping of findings by severity |
| Target details | Collected identification and service observations |
| Configuration findings | Defensive configuration concerns to review |
| Vulnerability references | Potential matches that need independent validation |
| Remediation summary | Suggested defensive follow-up actions |

**Important:** A fingerprint or vulnerability-database match is an indication for further verification, not proof that a device is vulnerable. Confirm findings through approved vendor documentation and a controlled, authorized process.

## ◈ Project layout

The original source files at the repository root are retained. The `camxploit/` package directory contains the package-layout copies used by the Python module entry point.

```text
CamXploit/
├── camxploit/
│   ├── __init__.py
│   ├── __main__.py
│   ├── art.py
│   ├── cli.py
│   ├── engine.py
│   ├── menu.py
│   ├── theme.py
│   ├── ui.py
│   ├── core/
│   ├── report/
│   └── vuln/
├── assets/
│   └── camxploit-banner.svg
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── README.md
```

## ◈ Responsible use and limitations

CamXploit is intended for legitimate security assessment and defensive review.

- Only assess devices you own or are explicitly authorized to test.
- Obtain written permission and define the scope before testing.
- Do not use the project to access, monitor, or interfere with third-party camera systems.
- Keep generated reports private; they may contain sensitive network or device information.
- Review potential vulnerability matches independently. Device fingerprints can be incomplete or misleading.
- Follow applicable laws, organizational policies, and vendor guidance.

## ◈ Troubleshooting

<details>
<summary><b>Python is not recognized</b></summary>

Install Python 3.9 or newer and enable the option that adds Python to PATH. Reopen the terminal after installation.

</details>

<details>
<summary><b>Git is not recognized</b></summary>

Install Git for your operating system, reopen the terminal, and retry the clone command.

</details>

<details>
<summary><b>Could not activate the virtual environment</b></summary>

Make sure the terminal is currently inside the `CamXploit` directory and that the `.venv` folder was created successfully. On PowerShell, an execution-policy setting may prevent activation scripts from running; use Command Prompt or consult the official Python documentation for the appropriate environment-specific solution.

</details>

<details>
<summary><b>A dependency installation fails</b></summary>

Confirm that the virtual environment is active and that pip belongs to that environment. Then retry the dependency installation command. Check the full error output before changing package versions.

</details>

## ◈ Credits

<div align="center">

**BAVON SECURITY**

*CamXploit Pro · First Public Release · Version 4.0.0*

</div>

## ◈ License

This project is distributed under the **GNU Affero General Public License v3.0 (AGPL-3.0)**. See the [LICENSE](LICENSE) file for the full license text.

---

<div align="center">

**BAVON SECURITY**  
*See what the cameras expose.*

<a href="https://github.com/DENJI-MAX/CamXploit">GitHub Repository</a>

</div>
