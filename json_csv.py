"""
CamXploit Pro - JSON & CSV report writers.
"""
import csv
import json
from pathlib import Path


def write_json(results: list, meta: dict, path: Path) -> Path:
    doc = {"meta": meta, "targets": results}
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2, ensure_ascii=False, default=str)
    return path


CSV_COLUMNS = [
    "target", "is_camera", "brand", "open_ports", "rtsp_ports",
    "web_auth", "login_pages", "http_titles", "default_credentials",
    "streams", "snapshots", "onvif", "cves", "findings", "risk_score", "risk_level",
]


def write_csv(results: list, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(CSV_COLUMNS)
        for r in results:
            creds = [f"{c['user']}:{c['pass']}@{c['port']}"
                     for c in r.get("rtsp_credentials", []) + r.get("http_credentials", [])]
            w.writerow([
                r.get("target"),
                "yes" if r.get("is_camera") else "no",
                r.get("brand") or "",
                " ".join(str(p["port"]) for p in r.get("open_ports", [])),
                " ".join(str(p) for p in r.get("rtsp_ports", [])),
                ";".join(f"{a['port']}:{a['type']}" for a in r.get("web_auth", [])),
                ";".join(f"{p['port']}{p['path']}" for p in r.get("login_pages", [])),
                " | ".join(r.get("http_titles", [])),
                ";".join(creds),
                ";".join(r.get("streams", [])),
                ";".join(s.get("url", "") for s in r.get("snapshots", [])),
                ";".join(r.get("onvif", [])),
                ";".join(c["id"] for c in r.get("cves", [])),
                ";".join(f["title"] for f in r.get("findings", [])),
                r.get("risk_score", 0),
                r.get("risk_level", ""),
            ])
    return path
