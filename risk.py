"""
CamXploit Pro - risk scoring engine.

Combines CVE fingerprint matches and configuration findings into a single
0-100 score and a severity level per target.
"""
from .cve_db import CVE_DB, CONFIG_FINDINGS

SEVERITY_POINTS = {
    "critical": 40,
    "high": 25,
    "medium": 12,
    "low": 5,
    "info": 0,
}

LEVEL_THRESHOLDS = [
    (70, "critical"),
    (45, "high"),
    (20, "medium"),
    (1, "low"),
    (0, "info"),
]


def match_cves(brand: str | None, banner_texts: list) -> list:
    """
    Return CVE entries matching the detected brand and/or banner tokens.
    """
    matched = []
    low_banners = " ".join(t.lower() for t in banner_texts if t)
    for entry in CVE_DB:
        reasons = []
        if brand and brand.lower() == entry["brand"].lower():
            reasons.append(f"brand={entry['brand']}")
        for tok in entry["banner_tokens"]:
            if tok.lower() in low_banners:
                reasons.append(f"banner~{tok}")
        if reasons:
            matched.append({
                "id": entry["id"],
                "brand": entry["brand"],
                "severity": entry["severity"],
                "summary": entry["summary"],
                "match": ", ".join(reasons),
            })
    return matched


def config_findings(res: dict) -> list:
    """Turn scan observations into config-level findings with severity."""
    out = []
    open_ports = {p["port"] for p in res.get("open_ports", [])}
    if 23 in open_ports:
        out.append(_finding("telnet_open"))
    if 21 in open_ports:
        out.append(_finding("ftp_open"))
    if res.get("rtsp_credentials") or res.get("http_credentials"):
        out.append(_finding("default_creds"))
    if res.get("http_titles") and not res.get("web_auth") and res.get("is_camera"):
        out.append(_finding("http_no_auth"))
    if res.get("rtsp_ports") and not res.get("rtsp_credentials") and res.get("rtsp_no_auth"):
        out.append(_finding("rtsp_no_auth"))
    if res.get("snapshots"):
        out.append(_finding("snapshot_exposed"))
    if res.get("onvif"):
        out.append(_finding("onvif_open"))
    if res.get("rtsp_ports") and not res.get("rtsp_no_auth"):
        out.append(_finding("rtsp_exposed"))
    web_ports = [p for p in res.get("open_ports", [])
                 if p["service"].startswith(("HTTP", "HTTPS")) or p["port"] == 80]
    plain_login_ports = {lp["port"] for lp in res.get("login_pages", [])}
    https_ports = {p["port"] for p in web_ports if p["service"].startswith("HTTPS")}
    if (plain_login_ports - https_ports) and res.get("is_camera"):
        out.append(_finding("http_plain_login"))
    if len(web_ports) >= 3:
        out.append(_finding("many_web_ports"))
    if len(open_ports) > 15:
        out.append(_finding("broad_port_surface"))
    if res.get("cves"):
        f = _finding("cve_match")
        f["severity"] = "info"
        out.append(f)
    return out


def _finding(key: str) -> dict:
    base = next(f for f in CONFIG_FINDINGS if f["key"] == key)
    return {"key": key, "title": base["title"], "severity": base["severity"],
            "summary": base["summary"]}


def score_target(res: dict) -> dict:
    """
    Compute risk score / level / findings for one target result dict.
    Mutates res in place with 'cves', 'findings', 'risk_score', 'risk_level'.
    """
    res.setdefault("cves", [])
    res["findings"] = config_findings(res)
    pts = 0.0
    for c in res["cves"]:
        pts += SEVERITY_POINTS.get(c["severity"], 0) * 0.6  # fingerprint confidence
    for f in res["findings"]:
        if f["key"] == "cve_match":
            continue
        pts += SEVERITY_POINTS.get(f["severity"], 0)
    if res.get("is_camera"):
        pts += 5  # it is actually a camera
    score = int(min(100, round(pts)))
    level = "info"
    for th, lv in LEVEL_THRESHOLDS:
        if score >= th:
            level = lv
            break
    res["risk_score"] = score
    res["risk_level"] = level
    return res
