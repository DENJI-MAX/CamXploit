# CamXploit Pro v4.0 — Bavon Security Edition

**CCTV exposure & vulnerability scanner — modular package with an interactive terminal control panel, Bavon Security branding (crimson/bone theme, "B" letter mark and skull splash), CIDR scanning, CVE fingerprinting, configuration findings with a remediation summary, stream snapshots and graphical reports.**

```
camxploit --logo skull      # full skull splash
camxploit --logo mark       # "B" letter mark + wordmark (default when the terminal is narrow)
camxploit --logo off        # no logo
```

## What's new in 4.0 (Bavon Security Edition)

| Area | 3.1 | 4.0 |
|---|---|---|
| Design | cyberpunk cyan/pink | Bavon Security identity: crimson accent on bone-white, logo + wordmark banner, selectable in *Settings → Logo* and with `--logo` |
| Findings | written to JSON/CSV only | shown in the terminal: per-target finding chips + an aggregated **Remediation Summary** ("fix first", hosts affected, why/what to do); same section in the HTML report |
| Config checks | 8 findings | + plain-HTTP login page, RTSP reachable, many web interfaces, broad port surface |
| Brand detection | first substring hit | weighted scoring with word-boundary matching for short tokens → far fewer false brands |
| Speed | serial HTTP/ONVIF/RTSP probing | pooled HTTP session + parallel probing per target |
| Targets | `a.b.c.d-e` last-octet ranges | + full ranges across octets (`10.0.0.250-10.0.1.5`) |
| Fixes | 401 login pages skipped, forced ports probed even when closed, duplicate `/` fetch | fixed |

The scanner never attempts exploits. CVE entries are fingerprint matches by brand/banner and must be verified against the firmware version.

> Based on the original CamXploit (AGPL-3.0), rebuilt and extended.
> ⚠️ Authorized testing only — use exclusively on devices you own or have written permission to assess. Unauthorized camera access is illegal.

---

## What's new vs. the original CamXploit 2.x

| Area | Original (2.x) | Pro (3.1) |
|---|---|---|
| UI | raw ANSI codes | Rich cyberpunk theme: gradient banner, live progress bars, panels, severity tables |
| Interaction | plain `input()` prompts | **interactive control panel** — enter targets, rescan, tweak settings, write reports, all in-app |
| Targets | single IP / IP:PORT | + CIDR (`/24`), IP ranges (`10.0.0.10-20`), target files, host discovery |
| Vulnerabilities | brand-name listing | fingerprint-based CVE matching (brand + banner tokens) + config findings |
| Risk | none | 0–100 risk score with Critical/High/Medium/Low/Info levels |
| Streams | RTSP URLs | + snapshot capture (JPEG & MJPEG frame grab) saved to disk and embedded in the HTML report |
| Reports | terminal only | JSON + CSV + self-contained graphical HTML report (inline SVG charts, snapshot gallery) |
| Code | 1,400-line script | modular pip-installable package |
| Extras | — | banner grabbing, HTTP auth-type detection, login-page discovery (deduped), ONVIF direct probe, RTSP credential testing with priority pairs, GeoIP, OSINT links, consent gate |

## Feature list

- **Interactive control panel** — run `camxploit` with no arguments and get a terminal menu: enter targets, rescan the last target with one keypress, change settings live, write reports, re-show findings.
- **Professional terminal UI** — cyberpunk dark theme, gradient banner, per-target summary panels, aggregate findings table, CVE matrix.
- **Flexible targets** — `IP`, `IP:PORT`, `10.0.0.0/24`, `10.0.0.10-10.0.0.20`, hostnames, or a `--file targets.txt` list.
- **Host discovery** — fast TCP ping sweep before scanning large ranges.
- **Threaded port scanning** of ~1,000 CCTV-common ports with service identification and banner grabbing.
- **Camera detection** — brand fingerprinting (70+ brands: Hikvision, Dahua, Axis, Samsung/Hanwha, Sony, Bosch, Panasonic, Vivotek, CP Plus, Uniview, Foscam, TP-Link, Reolink, XMEye, Ezviz, Imou, Tuya, Xiaomi, Swann, Lorex, FLIR, Honeywell, Mobotix, Verkada, Ubiquiti, QNAP, Synology, Beward, RVi, Trassir, IDIS, GEUTEBRÜCK, Dallmeier and more) from page bodies, HTTP headers and service banners.
- **CVE fingerprint matching** — known CVEs (CVE-2021-36260, CVE-2021-33044, CVE-2017-17160, uc-httpd traversal, and others) matched by brand/banner with match-reason transparency.
- **Risk scoring** — weighted severity model → 0–100 score + severity level per target.
- **RTSP** — any-port detection, DESCRIBE probing, unauthenticated-stream flagging, default-credential testing (priority pairs first), per-brand smart URL suggestions, VLC viewing guide.
- **HTTP** — WWW-Auth type detection (basic/digest), exposed login-page discovery, unauthenticated interface flagging.
- **Snapshots** — pulls JPEGs from 14 common snapshot endpoints or extracts a frame from MJPEG streams; saved to the output dir and embedded (base64) in the HTML report.
- **ONVIF** — direct `GetSystemDateAndTime` probe on common ports + optional WS-Discovery multicast.
- **GeoIP & OSINT** — location/ASN info for public IPs, plus one-click Shodan / Censys / ZoomEye / Google-dork / Maps links.
- **Reports** — `--json`, `--csv`, `--html`, or `--all` for timestamped versions of all three.

## Installation

```bash
git clone <your-fork-url> CamXploit-Pro
cd CamXploit-Pro
pip install -r requirements.txt
# or install as a package:
pip install .
```

Python 3.9+ required. `requests` and `rich` are the only dependencies.

## Usage

```bash
# interactive control panel (recommended)
camxploit

# or straight to the scan:

# single device
camxploit 192.168.1.64

# device on a custom port (port is force-checked)
camxploit 192.168.1.64:85

# whole subnet with host discovery + graphical HTML report
camxploit 192.168.1.0/24 --html report.html

# target list + all report formats + snapshot capture
camxploit --file targets.txt --all --screenshots

# skip credential testing, tune speed
camxploit 10.0.0.5 --no-creds --timeout 0.8 --threads 200
```

### Control panel (interactive mode)

Running `camxploit` with no target opens the control panel:

```
╭─ ◈ CONTROL PANEL ─────────────────────────────╮
│ 1  Start scan — enter target(s) and attack    │  creds     on
│ 2  Rescan last target                         │  snapshots off
│ 3  Settings — timeout / threads / creds …     │  reports   none
│ 4  Reports — write JSON / CSV / HTML          │  output    camxploit_output
│ 5  Show last findings                         │
│ 6  Help & about                7  Exit        │
╰───────────────────────────────────────────────╯
```

Targets accept `IP`, `IP:PORT`, CIDR, ranges, hostnames, comma-separated lists, or `@path/to/targets.txt`. After a scan you can rescan instantly (option 2), change settings and rerun, or write any report format (option 4) — including opening the output folder.

Key flags:

```
-f/--file FILE       target list (one per line, # comments allowed)
-o/--output-dir DIR  output directory (default camxploit_output/)
--json/--csv/--html  report files, --all for all three (timestamped)
--timeout SEC        per-port connect timeout (default 1.0)
--threads N          scanner threads (default 100)
--ports 80,8081      extra ports to force-check
--no-creds           disable default-credential testing
--screenshots        capture exposed snapshots / MJPEG frames
--menu               force the interactive control panel
-y/--yes             skip the interactive authorization prompt
--logo MODE         auto | mark | skull | name | off (startup logo)
--no-color / --quiet clean / minimal output
```

The HTML report includes: risk donut + per-target bars (pure inline SVG, no CDN), per-target findings & CVE tables, base64 snapshot gallery, and OSINT links — a single portable file.

## Project layout

```
camxploit/
├── art.py            Bavon logo art (B mark, skull, wordmark)
├── theme.py          Bavon Rich theme + banner
├── cli.py            argparse CLI, consent gate, report dispatch
├── menu.py           interactive control panel (targets, settings, reports)
├── engine.py         scan orchestrator (phases, progress, camera verdict)
├── ui.py             Rich tables/panels/severity rendering
├── core/
│   ├── data.py       ports, credentials, brand signatures, RTSP paths
│   ├── scanner.py    TCP scan + banner grab + host discovery
│   ├── detect.py     HTTP probe, brand/login/auth, snapshot capture
│   ├── rtsp.py       DESCRIBE probe, cred tests, URL suggestions
│   ├── onvif.py      ONVIF SOAP probe + WS-Discovery
│   └── geoip.py      ipinfo.io lookup with offline fallback
├── vuln/
│   ├── cve_db.py     CVE knowledge base + config findings
│   └── risk.py       severity weighting → 0–100 score
└── report/
    ├── json_csv.py   JSON & CSV writers
    └── html_report.py single-file graphical HTML report
```

## Roadmap

- [ ] Optional `--full` 65,535-port scan mode
- [ ] SQLite history to diff scans over time
- [ ] Hikvision ISAPI shallow-info check (read-only)
- [ ] Localized UI (Persian/English)
- [ ] Docker packaging

## Credits & license

- CamXploit Pro — based on the original CamXploit by **Spyboy** (AGPL-3.0, see `LICENSE`), rebuilt and extended as a modular edition.
- Bavon Security Edition v4.0 — branding, findings/remediation UI, detection and performance work by **Bavon Security**.
- This project inherits the **AGPL-3.0** license.
