<div align="center">

<img src="assets/camxploit-banner.svg" alt="Bavon Security | CamXploit Pro" width="100%">

<br>

<h1>⚡ CAMXPLOIT PRO</h1>
<h3>B A V O N&nbsp; S E C U R I T Y&nbsp; E D I T I O N</h3>

<p><b>CCTV Exposure Assessment · Terminal Interface · Visual Security Reports</b></p>
<p><i>See what the cameras expose.</i></p>

<br>

<a href="https://github.com/DENJI-MAX/CamXploit"><img src="https://img.shields.io/badge/GITHUB-DENJI--MAX%2FCAMXPLOIT-ff304f?style=for-the-badge&logo=github&logoColor=white"></a>
<img src="https://img.shields.io/badge/RELEASE-FIRST_PUBLIC_RELEASE-242424?style=for-the-badge">
<img src="https://img.shields.io/badge/VERSION-4.0.0-242424?style=for-the-badge">
<img src="https://img.shields.io/badge/PYTHON-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
<img src="https://img.shields.io/badge/OS-WINDOWS%20%7C%20LINUX-555555?style=for-the-badge">
<img src="https://img.shields.io/badge/LICENSE-AGPL--3.0-yellow?style=for-the-badge">

<br><br>

<strong>◈ FIRST PUBLIC RELEASE · BAVON SECURITY ◈</strong>

</div>

---

<div align="center">

### <img src="https://img.shields.io/badge/IMPORTANT-AUTHORIZED_TESTING_ONLY-f5a623?style=flat-square">

**Use CamXploit only on devices and networks you own, or where you have explicit written permission.**

</div>

> **Release note:** This repository represents the **first publicly distributed release** of CamXploit Pro. The application identifies itself as version **4.0.0**. This README documents that release and does not announce a newer version.

## ◈ Navigation

<div align="center">

| [Overview](#-overview) | [Showcase](#-visual-showcase) | [Features](#-features) | [Install](#-installation) |
|:---:|:---:|:---:|:---:|
| [Launch](#-launch) | [Reports](#-report-preview) | [Project layout](#-project-layout) | [License](#-license) |

</div>

## ◈ Overview

**CamXploit Pro** is a Python-based CCTV exposure-assessment project from **Bavon Security**. It brings service observations, device-identification clues, configuration findings, risk summaries, and report generation together in a terminal-driven workflow.

The goal is to make assessment results easier to review. Instead of leaving observations scattered across terminal output, CamXploit can organize findings into structured summaries and a standalone HTML report.

<div align="center">

| <img src="https://img.shields.io/badge/01-TERMINAL-ff304f?style=flat-square"> | <img src="https://img.shields.io/badge/02-ANALYSIS-ff304f?style=flat-square"> | <img src="https://img.shields.io/badge/03-REPORTS-ff304f?style=flat-square"> |
|:---:|:---:|:---:|
| Interactive text interface | Organized assessment observations | Browser-readable HTML output |

</div>

## ◈ Visual showcase

<div align="center">

### 01 / BAVON SECURITY · BRAND MARK

<img src="assets/camxploit-preview-mark-fixed%20(2).png" alt="Bavon Security brand mark" width="560">

<br>

### 02 / CAMXPLOIT PRO · TERMINAL SPLASH

<img src="assets/camxploit-preview-skull-fixed.png" alt="CamXploit Pro terminal artwork" width="760">

<br>

### 03 / CAMXPLOIT PRO · HTML REPORT

<img src="assets/preview-report.png" alt="CamXploit Pro HTML exposure report preview" width="100%">

<sub>Visual previews from the first public release.</sub>

</div>

## ◈ Features

<table>
<tr>
<td width="50%" valign="top">

<h3>🖥 Terminal interface</h3>
A terminal-based control panel with a consistent visual theme and structured output.

</td>
<td width="50%" valign="top">

<h3>📡 Device observations</h3>
Organizes device and service identification information collected during an authorized assessment.

</td>
</tr>
<tr>
<td width="50%" valign="top">

<h3>🧩 Configuration review</h3>
Presents observations such as exposed interfaces, transport-security concerns, and reachable services.

</td>
<td width="50%" valign="top">

<h3>🛡 Risk overview</h3>
Groups findings by severity to make review and remediation prioritization easier.

</td>
</tr>
<tr>
<td width="50%" valign="top">

<h3>📊 HTML report</h3>
Creates a browser-readable report with summary information, risk visualization, and finding details.

</td>
<td width="50%" valign="top">

<h3>📁 Structured exports</h3>
Supports report data in HTML, JSON, and CSV formats for review and record keeping.

</td>
</tr>
</table>

## ◈ Installation

### Requirements

| Component | Requirement |
|:--|:--|
| Python | 3.9 or newer |
| Git | Required to clone the repository |
| Operating system | Windows 10/11 or Linux |
| Network | Internet access for the initial download and package installation |

The project dependencies are declared in `requirements.txt`. A virtual environment is recommended so the project's Python packages remain separate from other applications.

<details open>
<summary><b>🪟 Windows 10 / 11</b></summary>

1. Install Python and Git if they are not already installed.
2. Open **PowerShell** or **Command Prompt**.
3. Clone the repository and install the project:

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

If `py -3` is unavailable but Python is installed and available in PATH, use `python -m venv .venv` to create the environment.

</details>

<details>
<summary><b>🐧 Linux</b></summary>

1. Install Python 3, pip, Git, and the virtual-environment package using your distribution's package manager.
2. Open a terminal and run:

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

If Python reports that the venv module is missing, install the `python3-venv` package for your installed Python version, then repeat the environment-creation command.

</details>

## ◈ Launch

After installation, start the application from the repository directory while the virtual environment is active:

```bash
python -m camxploit
```

<details>
<summary><b>▶ Start it again later</b></summary>

You do not need to clone or install the project again.

**Windows PowerShell**
```powershell
cd CamXploit
.venv\Scripts\activate
python -m camxploit
```

**Linux**
```bash
cd CamXploit
source .venv/bin/activate
python -m camxploit
```

</details>

When launched without a target argument, the application opens its interactive interface. Read the on-screen information carefully and make sure the assessment scope is authorized before proceeding.

## ◈ Report preview

CamXploit's report output is designed to make assessment results easier to understand and document.

| Report section | What it communicates |
|:--|:--|
| Summary | A high-level overview of the assessment |
| Risk overview | A visual grouping of findings by severity |
| Target details | Collected identification and service observations |
| Configuration findings | Defensive configuration concerns to review |
| Vulnerability references | Potential matches that need independent validation |
| Remediation summary | Suggested defensive follow-up actions |

<div align="center">

<img src="assets/preview-report.png" alt="CamXploit HTML report" width="100%">

</div>

> **Validation note:** A fingerprint or vulnerability-database match is an indication for further verification, not proof that a device is vulnerable. Confirm findings through approved vendor documentation and a controlled, authorized process.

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
│   ├── camxploit-banner.svg
│   ├── camxploit-preview-mark-fixed (2).png
│   ├── camxploit-preview-skull-fixed.png
│   └── preview-report.png
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── README.md
```

## ◈ Responsible use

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

Make sure the terminal is inside the `CamXploit` directory and that the `.venv` folder was created successfully. On PowerShell, an execution-policy setting may prevent activation scripts from running; use Command Prompt or consult the official Python documentation for the appropriate environment-specific solution.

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

<h3> B A V O N&nbsp; S E C U R I T Y </h3>

<i>See what the cameras expose.</i>

<br><br>

<a href="https://github.com/DENJI-MAX/CamXploit"><img src="https://img.shields.io/badge/VIEW_ON_GITHUB-CAMXPLOIT-ff304f?style=for-the-badge&logo=github&logoColor=white"></a>

<sub>Built for authorized assessment · First public release</sub>

</div>

---

## 🇮🇷 نسخه فارسی

<div dir="rtl" align="right">

# ⚡ کم‌اکسپلویت پرو | نسخه باوون سکیوریتی

**ارزیابی سطح در معرض دید دوربین‌های مداربسته · رابط ترمینالی · گزارش‌های امنیتی**

کم‌اکسپلویت پرو یک پروژه پایتونی برای ارزیابی وضعیت امنیتی و میزان در معرض دید بودن سرویس‌های مرتبط با دوربین‌های مداربسته است. این ابزار مشاهدات مربوط به سرویس‌ها، نشانه‌های شناسایی دستگاه، یافته‌های پیکربندی، خلاصه ریسک و خروجی گزارش را در یک روند مبتنی بر ترمینال گردآوری می‌کند.

> **هویت انتشار:** این مخزن مربوط به اولین نسخه‌ای است که به‌صورت عمومی منتشر شده است. برنامه خود را با نسخه **4.0.0** معرفی می‌کند. این صفحه معرفی نسخه اولیه است و به معنی انتشار نسخه جدیدتر نیست.

### ✨ قابلیت‌ها

| بخش | توضیحات |
|:--|:--|
| 🖥 رابط ترمینال | پنل متنی با ظاهر یکپارچه و خروجی ساختاریافته |
| 📡 مشاهده اطلاعات دستگاه | سازمان‌دهی اطلاعات شناسایی دستگاه و سرویس‌ها |
| 🧩 بررسی پیکربندی | نمایش مواردی مانند رابط‌های در معرض دسترس و نگرانی‌های امنیت انتقال |
| 🛡 نمای کلی ریسک | دسته‌بندی یافته‌ها بر اساس سطح اهمیت |
| 📊 گزارش HTML | گزارش قابل مشاهده در مرورگر همراه با خلاصه و جزئیات |
| 📁 خروجی ساختاریافته | پشتیبانی از خروجی‌های HTML، JSON و CSV |

### 📦 پیش‌نیازها

- Python نسخه 3.9 یا بالاتر
- Git
- ویندوز 10/11 یا لینوکس
- دسترسی اینترنت برای دریافت مخزن و نصب وابستگی‌ها

### 🪟 نصب در ویندوز

ابتدا Python و Git را نصب کنید، سپس PowerShell یا CMD را باز کرده و دستورات زیر را اجرا کنید:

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

### 🐧 نصب در لینوکس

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

### ▶️ اجرای دوباره برنامه

پس از نصب، نیازی به دریافت دوباره مخزن نیست. وارد پوشه پروژه شوید، محیط مجازی را فعال کنید و اجرا کنید:

**ویندوز:**
```powershell
.venv\Scripts\activate
python -m camxploit
```

**لینوکس:**
```bash
source .venv/bin/activate
python -m camxploit
```

### 📊 گزارش‌ها

گزارش‌ها برای خواندن و مستندسازی نتایج ارزیابی طراحی شده‌اند:

- **خلاصه:** نمای کلی از نتیجه ارزیابی
- **نمای ریسک:** دسته‌بندی بصری یافته‌ها
- **جزئیات هدف:** مشاهدات مربوط به دستگاه و سرویس‌ها
- **یافته‌های پیکربندی:** مواردی که نیاز به بررسی دفاعی دارند
- **مراجع آسیب‌پذیری:** تطبیق‌های احتمالی که باید جداگانه اعتبارسنجی شوند
- **پیشنهادهای اصلاحی:** موارد پیشنهادی برای پیگیری و ایمن‌سازی

توجه داشته باشید که تطبیق اثرانگشت دستگاه یا نتیجه پایگاه داده آسیب‌پذیری، به‌تنهایی اثبات‌کننده آسیب‌پذیر بودن دستگاه نیست. یافته‌ها باید با مستندات معتبر سازنده و در روندی کنترل‌شده بررسی شوند.

### ⚠️ استفاده مسئولانه

<div align="right">

این ابزار فقط برای ارزیابی قانونی و دفاعی طراحی شده است:

- فقط دستگاه‌هایی را بررسی کنید که مالک آن‌ها هستید یا مجوز صریح و معتبر برای ارزیابی آن‌ها دارید.
- پیش از ارزیابی، محدوده کار و مجوز کتبی را مشخص کنید.
- از ابزار برای دسترسی، نظارت یا ایجاد اختلال در سامانه‌های دوربین دیگران استفاده نکنید.
- گزارش‌های تولیدشده ممکن است حاوی اطلاعات حساس شبکه و دستگاه باشند؛ آن‌ها را محرمانه نگه دارید.
- یافته‌های احتمالی را مستقل از ابزار اعتبارسنجی کنید.

</div>

### 📜 مجوز

این پروژه تحت مجوز **GNU Affero General Public License v3.0 (AGPL-3.0)** منتشر شده است. برای متن کامل مجوز، فایل [LICENSE](LICENSE) را مطالعه کنید.

<div align="center">

**BAVON SECURITY**

*اولین انتشار عمومی · CamXploit Pro · نسخه 4.0.0*

</div>

</div>
