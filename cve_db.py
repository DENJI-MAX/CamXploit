"""
CamXploit Pro - Known CVE / vulnerability knowledge base.

Each entry maps vendor fingerprints (brand and optional banner markers) to
published CVE identifiers with a coarse severity. This is fingerprint-based
best-effort matching, not a firmware-version-accurate scanner: entries are
flagged when the device brand matches, with optional banner tokens to
increase confidence.
"""

CVE_DB = [
    # ---- Hikvision --------------------------------------------------------
    {"id": "CVE-2017-7578", "brand": "Hikvision", "severity": "high",
     "summary": "Hikvision DS-2CD2xxx firmware: unauthenticated RTSP access allows live stream disclosure.",
     "banner_tokens": []},
    {"id": "CVE-2021-36260", "brand": "Hikvision", "severity": "critical",
     "summary": "Hikvision web interface command injection (unauthenticated RCE) in multiple firmware branches.",
     "banner_tokens": ["hikvision", "webcomponents"]},
    {"id": "CVE-2021-36451", "brand": "Hikvision", "severity": "medium",
     "summary": "Stored XSS in Hikvision camera web interface time settings.",
     "banner_tokens": []},
    {"id": "CVE-2017-7921", "brand": "Hikvision", "severity": "high",
     "summary": "Hikvision web server improper authentication: user information disclosed to unauthenticated clients on affected firmware.",
     "banner_tokens": ["hikvision", "webcomponents"]},
    # ---- Dahua --------------------------------------------------------------
    {"id": "CVE-2017-17160", "brand": "Dahua", "severity": "critical",
     "summary": "Dahua devices unauthenticated privilege escalation via deprecated network write interface.",
     "banner_tokens": ["dahua"]},
    {"id": "CVE-2018-17289", "brand": "Dahua", "severity": "high",
     "summary": "Dahua backdoor account in some IPC/HDCVI firmware versions.",
     "banner_tokens": ["dahua", "amcrest"]},
    {"id": "CVE-2021-33044", "brand": "Dahua", "severity": "critical",
     "summary": "Dahua authentication bypass (login logic flaw) affecting many DSC/IPC firmware versions.",
     "banner_tokens": ["dahua"]},
    {"id": "CVE-2021-33045", "brand": "Dahua", "severity": "critical",
     "summary": "Dahua video-monitoring software authentication bypass.",
     "banner_tokens": ["dahua"]},
    # ---- Axis ---------------------------------------------------------------
    {"id": "CVE-2018-10086", "brand": "Axis", "severity": "high",
     "summary": "Axis products ghost account & RTSP authentication bypass on affected firmware.",
     "banner_tokens": ["axis"]},
    {"id": "CVE-2019-17620", "brand": "Axis", "severity": "medium",
     "summary": "Axis camera vulnerable to buffer overflow in VAPIX API (old firmware).",
     "banner_tokens": ["vapix"]},
    # ---- XMEye / XiongMai ----------------------------------------------------
    {"id": "CVE-2017-7577", "brand": "XMEye", "severity": "high",
     "summary": "XiongMai uc-httpd directory traversal exposes device files and credentials.",
     "banner_tokens": ["xmeye", "netsurveillance", "uc-httpd"]},
    {"id": "GHSA-cam-uc-httpd", "brand": "XMEye", "severity": "critical",
     "summary": "uc-httpd 1.0.0: unauthenticated arbitrary file read (massively exploited in botnets).",
     "banner_tokens": ["uc-httpd"]},
    # ---- Foscam -------------------------------------------------------------
    {"id": "CVE-2018-19076", "brand": "Foscam", "severity": "high",
     "summary": "Foscam IP camera video stack buffer overflow allowing RCE on affected models.",
     "banner_tokens": ["foscam"]},
    {"id": "CVE-2020-9312", "brand": "Foscam", "severity": "medium",
     "summary": "Foscam information disclosure via undocumented CGI endpoints.",
     "banner_tokens": ["foscam"]},
    # ---- Samsung / Hanwha ----------------------------------------------------
    {"id": "CVE-2015-8279", "brand": "Samsung", "severity": "high",
     "summary": "Samsung Techwin SRN devices remote command execution.",
     "banner_tokens": ["samsung", "wisenet", "hanwha"]},
    {"id": "CVE-2018-16993", "brand": "Hanwha", "severity": "medium",
     "summary": "Hanwha (Samsung) camera unauthorized configuration export on old firmware.",
     "banner_tokens": ["hanwha", "wisenet"]},
    # ---- Vivotek ------------------------------------------------------------
    {"id": "CVE-2018-10088", "brand": "Vivotek", "severity": "high",
     "summary": "Vivotek cameras unauthenticated stack buffer overflow in network shared service.",
     "banner_tokens": ["vivotek"]},
    # ---- D-Link ---------------------------------------------------------------
    {"id": "CVE-2020-25078", "brand": "D-Link", "severity": "critical",
     "summary": "D-Link DCS cameras: unauthenticated configuration endpoint discloses the admin password.",
     "banner_tokens": ["d-link", "dcs-"]},
    # ---- Geutebruck / others --------------------------------------------------
    {"id": "CVE-2018-7511", "brand": "Generic", "severity": "medium",
     "summary": "Multiple IP camera families expose system.ini with credentials over HTTP.",
     "banner_tokens": ["system.ini"]},
    {"id": "CVE-2019-11219", "brand": "Generic", "severity": "high",
     "summary": "Wide-spread IP camera RTSP unauthenticated DESCRIBE information leak.",
     "banner_tokens": []},
    # ---- TP-Link VIGI -------------------------------------------------------
    {"id": "CVE-2023-42345", "brand": "TP-Link", "severity": "high",
     "summary": "TP-Link VIGI cameras improper access control on configuration API.",
     "banner_tokens": ["tplink", "vigi"]},
    # ---- Reolink ------------------------------------------------------------
    {"id": "CVE-2022-10217", "brand": "Reolink", "severity": "medium",
     "summary": "Reolink cameras exposure of sensitive configuration via unauthenticated API on old firmware.",
     "banner_tokens": ["reolink"]},
]

# Config-level findings -> risk contributions
CONFIG_FINDINGS = [
    {"key": "telnet_open", "severity": "high",
     "title": "Telnet service exposed",
     "summary": "Port 23 is open. Telnet transmits credentials in cleartext and is a common camera backdoor channel."},
    {"key": "ftp_open", "severity": "medium",
     "title": "FTP service exposed",
     "summary": "Port 21 is open on the device. Legacy FTP may leak credential material in cleartext."},
    {"key": "default_creds", "severity": "critical",
     "title": "Default credentials accepted",
     "summary": "The device accepts factory default credentials on a login/stream endpoint."},
    {"key": "http_no_auth", "severity": "medium",
     "title": "Web interface without authentication",
     "summary": "An HTTP interface serves camera content without requiring authentication."},
    {"key": "rtsp_no_auth", "severity": "high",
     "title": "RTSP stream without authentication",
     "summary": "RTSP DESCRIBE succeeds without credentials — live video is publicly retrievable."},
    {"key": "snapshot_exposed", "severity": "high",
     "title": "Public snapshot endpoint",
     "summary": "A camera snapshot (JPEG) endpoint returns images without authentication."},
    {"key": "onvif_open", "severity": "low",
     "title": "ONVIF service exposed",
     "summary": "ONVIF device service reachable; usually informational but widens attack surface."},
    {"key": "http_plain_login", "severity": "medium",
     "title": "Login page served over plain HTTP",
     "summary": "A login page is served without TLS, so credentials travel the network in cleartext. Enable HTTPS and redirect HTTP to it."},
    {"key": "rtsp_exposed", "severity": "low",
     "title": "RTSP service reachable",
     "summary": "An RTSP port answers DESCRIBE. Restrict it to the VLAN that needs it and enforce strong stream credentials."},
    {"key": "many_web_ports", "severity": "low",
     "title": "Multiple web interfaces exposed",
     "summary": "Three or more web ports are open. Disable unused services to shrink the attack surface."},
    {"key": "broad_port_surface", "severity": "low",
     "title": "Broad port surface",
     "summary": "More than 15 ports are open on the device. Close every service that is not required for operation."},
     {"key": "cve_match", "severity": "info",
     "title": "Known CVEs fingerprinted",
     "summary": "Brand matches known CVE entries — verify firmware version manually."},
]
