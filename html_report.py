"""
CamXploit Pro - graphical HTML report.

Self-contained single-file report: cyberpunk-dark styling, SVG charts
(no external CDN), findings tables, snapshot gallery (inline base64 when
available), CVE matrix and OSINT links.
"""
import base64
import html
from datetime import datetime, timezone
from pathlib import Path

from ..art import B_MARK_ART
from .. import ORG_NAME, TAGLINE, TOOL_NAME

SEV_COLOR = {
    "critical": "#ff3355",
    "high": "#ff6e40",
    "medium": "#ffb300",
    "low": "#38b6ff",
    "info": "#7a7a8c",
}
SEV_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def _bmark_html() -> str:
    """The Bavon 'B' letter mark as colored HTML text."""
    out = []
    for line in B_MARK_ART:
        out.append("".join(
            f'<b>{html.escape(ch)}</b>' if ch.isupper() else html.escape(ch) for ch in line))
    return "<pre class='bmark'>" + "\n".join(out) + "</pre>"


def _remediation_section(results: list) -> str:
    agg: dict = {}
    for r in results:
        for f in r.get("findings", []):
            if f["key"] == "cve_match":
                continue
            a = agg.setdefault(f["key"], {"title": f["title"], "severity": f["severity"],
                                          "summary": f.get("summary", ""), "targets": []})
            a["targets"].append(r["target"])
    if not agg:
        return ""
    rows = []
    for key in sorted(agg, key=lambda k: (SEV_ORDER.get(agg[k]["severity"], 9), -len(agg[k]["targets"]))):
        a = agg[key]
        c = SEV_COLOR.get(a["severity"], "#888")
        shown = ", ".join(a["targets"][:6]) + (" …" if len(a["targets"]) > 6 else "")
        rows.append(
            f"<tr><td><span class='chip' style='border-color:{c};color:{c}'>{_e(a['severity'].upper())}</span></td>"
            f"<td><b>{_e(a['title'])}</b></td><td class='num'>{len(a['targets'])}</td>"
            f"<td>{_e(shown)}</td><td>{_e(a['summary'])}</td></tr>")
    return ("<h2>◈ Fix first — remediation summary</h2>"
            "<table class='tbl cve'><tr><th>Severity</th><th>Fix</th><th>Hosts</th>"
            "<th>Affected targets</th><th>Why / what to do</th></tr>" + "".join(rows) + "</table>")


def _e(s) -> str:
    return html.escape(str(s)) if s is not None else ""


def _donut_svg(sev_counts: dict, size: int = 150) -> str:
    total = sum(sev_counts.values()) or 1
    colors = ["#ff3355", "#ff6e40", "#ffb300", "#38b6ff", "#7a7a8c"]
    labels = ["critical", "high", "medium", "low", "info"]
    r = size / 2 - 14
    cx = cy = size / 2
    circ = 2 * 3.14159 * r
    offset = 0.0
    segs = []
    for color, key in zip(colors, labels):
        frac = sev_counts.get(key, 0) / total
        if frac <= 0:
            continue
        seg = (frac * circ)
        segs.append(
            f'<circle r="{r}" cx="{cx}" cy="{cy}" fill="none" stroke="{color}" '
            f'stroke-width="18" stroke-dasharray="{seg:.1f} {circ - seg:.1f}" '
            f'stroke-dashoffset="{-offset:.1f}" transform="rotate(-90 {cx} {cy})" />'
        )
        offset += seg
    center = f'<text x="{cx}" y="{cy+5}" text-anchor="middle" fill="#e8e9f0" font-size="22" font-weight="700">{sum(sev_counts.values())}</text>'
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<circle r="{r}" cx="{cx}" cy="{cy}" fill="none" stroke="#22222e" stroke-width="18"/>'
            + "".join(segs) + center + "</svg>")


def _bar_svg(per_target: dict) -> str:
    """Horizontal bars: risk score per target."""
    width = 640
    bar_h = 26
    h = max(60, len(per_target) * (bar_h + 12) + 20)
    maxv = 100
    parts = [f'<svg width="100%" height="{h}" viewBox="0 0 {width} {h}" preserveAspectRatio="xMinYMin meet">']
    y = 10
    for tgt, score in per_target.items():
        w = width - 220
        fill = ("#ff3355" if score >= 70 else "#ff6e40" if score >= 45 else
                "#ffb300" if score >= 20 else "#38b6ff" if score >= 1 else "#7a7a8c")
        parts.append(f'<text x="0" y="{y + bar_h - 8}" fill="#9aa0b5" font-size="13">{_e(tgt[:26])}</text>')
        parts.append(f'<rect x="140" y="{y}" width="{w}" height="{bar_h}" rx="6" fill="#1c1c26"/>')
        bw = max(2, int(w * score / maxv))
        parts.append(f'<rect x="140" y="{y}" width="{bw}" height="{bar_h}" rx="6" fill="{fill}" opacity="0.92"/>')
        parts.append(f'<text x="{140 + bw + 8}" y="{y + bar_h - 8}" fill="#e8e9f0" font-size="13" font-weight="600">{score}</text>')
        y += bar_h + 12
    parts.append("</svg>")
    return "".join(parts)


def _snapshot_gallery(results: list) -> str:
    cards = []
    for r in results:
        for snap in r.get("snapshots", []):
            img_html = ""
            saved = snap.get("saved")
            if saved:
                p = Path(saved)
                if p.exists() and p.stat().st_size < 800_000:
                    b64 = base64.b64encode(p.read_bytes()).decode()
                    img_html = f'<img src="data:image/jpeg;base64,{b64}" alt="snapshot"/>'
            if not img_html:
                img_html = '<div class="nophoto">JPEG captured — file saved on disk</div>'
            cards.append(
                f'<div class="snapcard">{img_html}<div class="snapmeta">'
                f'<b>{_e(r["target"])}</b><br/>{_e(snap["url"])}</div></div>'
            )
    if not cards:
        return ""
    return '<h2>◈ Snapshot Gallery</h2><div class="gallery">' + "".join(cards) + "</div>"


def build_html_report(results: list, meta: dict) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    cam_count = sum(1 for r in results if r.get("is_camera"))
    all_cves = [c for r in results for c in r.get("cves", [])]
    sev_counts = {}
    for c in all_cves:
        sev_counts[c["severity"]] = sev_counts.get(c["severity"], 0) + 1
    for r in results:
        for f in r.get("findings", []):
            if f["key"] == "cve_match":
                continue
            sev_counts[f["severity"]] = sev_counts.get(f["severity"], 0) + 1

    per_target = {r["target"]: r.get("risk_score", 0) for r in results}

    # Target detail sections
    details = []
    for r in sorted(results, key=lambda x: -x.get("risk_score", 0)):
        sev = r.get("risk_level", "info")
        color = SEV_COLOR.get(sev, "#7a7a8c")
        rows = []
        rows.append(f"<tr><td class=k>Open ports</td><td>{_e(', '.join(str(p['port']) for p in r.get('open_ports', []))) or '—'}</td></tr>")
        if r.get("brand"):
            rows.append(f"<tr><td class=k>Brand</td><td class=brand>{_e(r['brand'])}</td></tr>")
        if r.get("banner"):
            rows.append(f"<tr><td class=k>Banner</td><td><code>{_e(r['banner'][:160])}</code></td></tr>")
        if r.get("http_titles"):
            rows.append(f"<tr><td class=k>HTTP titles</td><td>{_e(' | '.join(r['http_titles'][:4]))}</td></tr>")
        if r.get("web_auth"):
            auth_txt = ", ".join(f"port {a['port']} — {a['type']}" for a in r["web_auth"])
            rows.append(f"<tr><td class=k>HTTP auth</td><td>{_e(auth_txt)}</td></tr>")
        if r.get("login_pages"):
            lp_txt = ", ".join(f"{p['port']}{p['path']}" for p in r["login_pages"])
            rows.append(f"<tr><td class=k>Login pages</td><td>{_e(lp_txt)}</td></tr>")
        if r.get("rtsp_ports"):
            rows.append(f"<tr><td class=k>RTSP ports</td><td>{_e(', '.join(str(p) for p in r['rtsp_ports']))}</td></tr>")
        if r.get("rtsp_suggestions"):
            rows.append(f"<tr><td class=k>RTSP URLs (guess)</td><td>{'<br/>'.join('<code>' + _e(u) + '</code>' for u in r['rtsp_suggestions'][:4])}</td></tr>")
        creds = r.get("rtsp_credentials", []) + r.get("http_credentials", [])
        if creds:
            cred_txt = ", ".join(f"{c['user']}:{c['pass']} (port {c['port']})" for c in creds)
            rows.append(f"<tr><td class=k>Default creds</td><td class=bad>{_e(cred_txt)}</td></tr>")
        if r.get("streams"):
            rows.append(f"<tr><td class=k>Streams</td><td>{_e(' | '.join(r['streams']))}</td></tr>")
        if r.get("onvif"):
            rows.append(f"<tr><td class=k>ONVIF</td><td>{_e(' | '.join(r['onvif']))}</td></tr>")
        if r.get("geo") and not r["geo"].get("offline"):
            g = r["geo"]
            geo_txt = f"{g.get('city','')} {g.get('region','')} {g.get('country','')} — {g.get('org','')}"
            rows.append(f"<tr><td class=k>GeoIP</td><td>{_e(geo_txt)}</td></tr>")
        def _chip(sev_str):
            ccolor = SEV_COLOR.get(sev_str, "#888")
            return (f"<span class='chip' style='border-color:{ccolor};color:{ccolor}'>"
                    f"{_e(sev_str.upper())}</span>")
        cve_rows = "".join(
            "<tr><td>" + _chip(c["severity"]) +
            f"</td><td><b>{_e(c['id'])}</b></td><td>{_e(c.get('match',''))}</td>"
            f"<td>{_e(c.get('summary',''))}</td></tr>"
            for c in sorted(r.get("cves", []), key=lambda c: SEV_ORDER.get(c["severity"], 9))
        )
        find_rows = "".join(
            "<tr><td>" + _chip(f_row["severity"]) +
            f"</td><td><b>{_e(f_row['title'])}</b></td><td colspan=2>{_e(f_row.get('summary',''))}</td></tr>"
            for f_row in sorted(r.get("findings", []), key=lambda x: SEV_ORDER.get(x["severity"], 9))
            if f_row["key"] != "cve_match"
        )
        ip = r["target"]
        osint = (f'<a href="https://www.shodan.io/host/{ip}">Shodan</a> · '
                 f'<a href="https://search.censys.io/hosts/{ip}">Censys</a> · '
                 f'<a href="https://maps.google.com/?q={ip}">Maps</a>')
        details.append(f"""
<section class="card">
  <div class="cardhead">
    <h3>{_e(ip)} <span class="chip" style="border-color:{color};color:{color}">RISK {r.get('risk_score',0)} / {sev.upper()}</span></h3>
    <div>{'📷 identified camera' if r.get('is_camera') else 'no camera detected'} · {osint}</div>
  </div>
  <table class="tbl">{''.join(rows)}</table>
  {'<h4>Configuration findings</h4><table class="tbl cve">' + find_rows + '</table>' if find_rows else ''}
  {'<h4>Fingerprinted CVEs</h4><table class="tbl cve"><tr><th>Severity</th><th>ID</th><th>Match</th><th>Summary</th></tr>' + cve_rows + '</table>' if cve_rows else ''}
</section>""")

    html_doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/>
<title>{_e(TOOL_NAME)} — {_e(ORG_NAME)} Report</title>
<style>
  :root {{ color-scheme: dark; }}
  body {{ background:#0d0d12; color:#e8e9f0; font-family:'Segoe UI',system-ui,sans-serif; margin:0; padding:24px; }}
  h1 {{ color:#ff3b4e; margin:0 0 4px; letter-spacing:1px; }}
  h2 {{ color:#f2f0e6; margin-top:34px; }}
  .masthead {{ display:flex; gap:28px; align-items:center; flex-wrap:wrap; margin-bottom:8px; }}
  .bmark {{ margin:0; line-height:1.05; font-size:9px; color:#ff3b4e; letter-spacing:1px; }}
  .bmark b {{ color:#f2f0e6; font-weight:700; }}
  .org {{ font-size:30px; font-weight:800; color:#ff3b4e; letter-spacing:2px; }}
  .org span {{ color:#f2f0e6; }}
  .tag {{ color:#8fb8de; margin-top:2px; }}
  h4 {{ color:#ffb300; margin:14px 0 6px; }}
  .sub {{ color:#7a7a8c; margin-bottom:22px; }}
  .stats {{ display:flex; gap:14px; flex-wrap:wrap; margin:16px 0; }}
  .stat {{ background:#15151d; border:1px solid #262633; border-radius:12px; padding:12px 18px; min-width:120px; }}
  .stat .n {{ font-size:26px; font-weight:800; }}
  .stat .l {{ color:#9aa0b5; font-size:12px; text-transform:uppercase; letter-spacing:1px; }}
  .card {{ background:#13131b; border:1px solid #262633; border-left:3px solid #ff3b4e; border-radius:14px; padding:16px 20px; margin:14px 0; }}
  .cardhead h3 {{ margin:0 0 4px; color:#f2f0e6; }}
  .tbl .num {{ text-align:right; }}
  .cardhead div {{ color:#7a7a8c; font-size:13px; }}
  .tbl {{ width:100%; border-collapse:collapse; font-size:14px; }}
  .tbl td {{ padding:6px 10px; border-top:1px solid #22222e; vertical-align:top; }}
  .tbl .k {{ color:#9aa0b5; width:170px; text-align:right; }}
  .tbl.cve th {{ text-align:left; color:#9aa0b5; font-size:12px; border-bottom:1px solid #262633; padding:4px 10px; }}
  code {{ background:#1c1c26; padding:2px 6px; border-radius:6px; font-size:12.5px; color:#8fb8de; }}
  .chip {{ border:1px solid #555; border-radius:999px; padding:2px 10px; font-size:11px; font-weight:700; letter-spacing:1px; }}
  .brand {{ color:#ff8a95; font-weight:700; }}
  .bad {{ color:#ff3355; font-weight:600; }}
  a {{ color:#38b6ff; text-decoration:none; }}
  .gallery {{ display:flex; flex-wrap:wrap; gap:14px; }}
  .snapcard {{ background:#13131b; border:1px solid #262633; border-radius:12px; overflow:hidden; max-width:320px; }}
  .snapcard img {{ width:320px; display:block; }}
  .nophoto {{ padding:40px 20px; color:#7a7a8c; text-align:center; }}
  .snapmeta {{ padding:8px 12px; font-size:12px; color:#9aa0b5; word-break:break-all; }}
  .donutwrap {{ display:flex; gap:24px; align-items:center; flex-wrap:wrap; }}
  .legend {{ font-size:13px; color:#9aa0b5; line-height:1.9; }}
  .dot {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; }}
  .foot {{ color:#55555f; font-size:12px; margin-top:36px; }}
  @media print {{ body {{ background:#fff; color:#111; }} .card {{ border-color:#ccc; }} }}
</style></head><body>
<div class="masthead">{_bmark_html()}
  <div>
    <div class="org">{_e(ORG_NAME.upper().split(' ')[0])} <span>{_e(ORG_NAME.upper().split(' ',1)[1]) if ' ' in ORG_NAME else ''}</span></div>
    <div style="font-size:20px;font-weight:700;color:#f2f0e6;margin-top:6px">{_e(TOOL_NAME)} — Exposure Report</div>
    <div class="tag">{_e(TAGLINE)}</div>
  </div>
</div>
<div class="sub">Generated {ts} · scope: {_e(meta.get('scan_scope',''))} · targets scanned: {len(results)} · cameras found: {cam_count}</div>

<div class="stats">
  <div class="stat"><div class="n">{len(results)}</div><div class="l">Targets</div></div>
  <div class="stat"><div class="n" style="color:#00ff9c">{cam_count}</div><div class="l">Cameras</div></div>
  <div class="stat"><div class="n" style="color:#ff3355">{len(all_cves)}</div><div class="l">CVE hits</div></div>
  <div class="stat"><div class="n" style="color:#ffb300">{sum(1 for r in results for c in r.get('rtsp_credentials',[]) + r.get('http_credentials',[]))}</div><div class="l">Default creds</div></div>
  <div class="stat"><div class="n">{sum(len(r.get('open_ports',[])) for r in results)}</div><div class="l">Open ports</div></div>
</div>

<h2>◈ Risk per target</h2>
<div class="donutwrap">{_donut_svg(sev_counts)}
  <div class="legend">
    {''.join(f'<span class="dot" style="background:{SEV_COLOR[k]}"></span>{k}: {sev_counts.get(k,0)}<br/>' for k in ('critical','high','medium','low','info'))}
  </div>
</div>
<div style="margin-top:10px">{_bar_svg(per_target)}</div>

{_remediation_section(results)}

{''.join(details)}
{_snapshot_gallery(results)}

<div class="foot">{_e(TOOL_NAME)} · {_e(ORG_NAME)} — authorized security testing only. Fingerprint-based CVE matching is best-effort; always verify firmware versions manually.</div>
</body></html>"""
    return html_doc


def write_html(results: list, meta: dict, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_html_report(results, meta), encoding="utf-8")
    return path
