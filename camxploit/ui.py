"""
CamXploit Pro - Rich UI layer.

Result-rendering helpers: tables, panels, severity chips. All output goes
through a shared Rich Console.
"""
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.columns import Columns
from rich.markup import escape

SEVERITY_STYLE = {
    "critical": "bad.red",
    "high": "bad.red",
    "medium": "warn.amber",
    "low": "info.blue",
    "info": "dim.gray",
}

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}


def sev_markup(sev: str) -> str:
    s = SEVERITY_STYLE.get(sev, "dim.gray")
    return f"[{s}]{sev.upper():<8}[/]"


def render_target_summary(console, res: dict) -> None:
    """One panel per scanned target with the key facts."""
    ip = res["target"]
    risk = res.get("risk_score", 0)
    sev = res.get("risk_level", "info")
    is_cam = bool(res.get("is_camera"))
    title = (
        f"[title.cyan]{escape(ip)}[/]  "
        f"[dim.gray]camera={'yes' if is_cam else 'no'}[/]  "
        f"risk={risk}/100 [{SEVERITY_STYLE.get(sev,'dim.gray')}]{sev.upper()}[/]"
    )
    t = Table.grid(padding=(0, 2))
    t.add_column(style="label", justify="right")
    t.add_column(style="value")
    ports_disp = ", ".join(f"{p['port']}/{p['service'].split('-')[0]}"
                           for p in res.get("open_ports", [])) or "—"
    t.add_row("Open ports", escape(ports_disp))

    if res.get("banner"):
        t.add_row("Banner", escape(str(res["banner"])[:90]))

    if res.get("brand"):
        t.add_row("Brand", f"[brand.purple]{escape(res['brand'])}[/]")

    if res.get("http_titles"):
        t.add_row("HTTP title", escape("; ".join(res["http_titles"][:3])))

    if res.get("web_auth"):
        auth = ", ".join(f"{p['port']}:{p['type']}" for p in res["web_auth"])
        t.add_row("HTTP auth", escape(auth))

    if res.get("login_pages"):
        t.add_row("Login pages", escape(", ".join(f":{p['port']}{p['path']}" for p in res["login_pages"])))

    if res.get("rtsp_ports"):
        t.add_row("RTSP", escape(", ".join(f":{p}" for p in res["rtsp_ports"])))
        if res.get("rtsp_suggestions"):
            t.add_row("RTSP URL hint", escape(res["rtsp_suggestions"][0]))

    if res.get("rtsp_credentials"):
        c = res["rtsp_credentials"][0]
        t.add_row("RTSP default creds", f"[bad.red]{escape(c['user'])}/{escape(c['pass'])}[/] on :{c['port']}")
    if res.get("http_credentials"):
        c = res["http_credentials"][0]
        t.add_row("HTTP default creds", f"[bad.red]{escape(c['user'])}/{escape(c['pass'])}[/] on :{c['port']}")

    if res.get("onvif"):
        t.add_row("ONVIF", escape(", ".join(res["onvif"])))

    if res.get("streams"):
        t.add_row("Streams", escape(", ".join(res["streams"])))

    if res.get("snapshots"):
        t.add_row("Snapshots", escape(", ".join(
            s.get("saved") or s.get("url", "") for s in res["snapshots"])))

    if res.get("geo"):
        g = res["geo"]
        t.add_row("GeoIP", escape(f"{g.get('city','?')}, {g.get('country','?')}  ({g.get('org','?')})"))

    cve_count = len(res.get("cves", []))
    if cve_count:
        worst = sorted(res["cves"], key=lambda c: SEVERITY_ORDER.get(c["severity"], 9))[0]
        t.add_row("CVEs", f"[bad.red]{cve_count}[/] (worst: {escape(worst['id'])} — {worst['severity']})")

    if res.get("note"):
        t.add_row("Note", escape(str(res["note"])))

    findings = [f for f in res.get("findings", []) if f["key"] != "cve_match"]
    if findings:
        chips = "  ".join(
            f"[{SEVERITY_STYLE.get(f['severity'], 'dim.gray')}]{f['severity'].upper():<8}[/] {escape(f['title'])}"
            for f in sorted(findings, key=lambda x: SEVERITY_ORDER.get(x["severity"], 9)))
        t.add_row("Findings", chips)

    console.print(Panel(t, title=title, border_style="banner.cyan" if is_cam else "dim.gray", expand=False))


def render_findings_table(console, all_results: list) -> None:
    """Aggregate findings table across all targets."""
    t = Table(title="◈ Findings Overview", title_style="banner.cyan", border_style="dim.gray",
              title_justify="left")
    t.add_column("Target", style="value")
    t.add_column("Cam", justify="center")
    t.add_column("Open", justify="right")
    t.add_column("Brand", style="brand.purple")
    t.add_column("RTSP", justify="center")
    t.add_column("DefCreds", justify="center")
    t.add_column("CVEs", justify="center")
    t.add_column("Risk", justify="center")
    for r in all_results:
        cams = "✓" if r.get("is_camera") else "·"
        rtsp = str(len(r.get("rtsp_ports", [])))
        creds = str(len(r.get("rtsp_credentials", [])) + len(r.get("http_credentials", [])))
        cves = str(len(r.get("cves", [])))
        risk = f"{r.get('risk_score', 0):>3}"
        style = SEVERITY_STYLE.get(r.get("risk_level", "info"), "dim.gray")
        t.add_row(
            escape(r["target"]), cams, str(len(r.get("open_ports", []))),
            escape(r.get("brand") or "—"), rtsp, creds, cves,
            Text(risk, style=style),
        )
    console.print(t)


def render_remediation(console, all_results: list) -> None:
    """Aggregate configuration findings across targets: what to fix, and where."""
    agg: dict = {}
    for r in all_results:
        for f in r.get("findings", []):
            if f["key"] == "cve_match":
                continue
            a = agg.setdefault(f["key"], {"title": f["title"], "severity": f["severity"],
                                          "summary": f.get("summary", ""), "targets": []})
            a["targets"].append(r["target"])
    if not agg:
        return
    t = Table(title="◈ Remediation Summary", title_style="brand.purple", border_style="dim.gray",
              title_justify="left")
    t.add_column("Severity")
    t.add_column("Fix first", style="value")
    t.add_column("Hosts", justify="right")
    t.add_column("Affected targets", overflow="fold")
    t.add_column("Why / what to do", overflow="fold")
    for key in sorted(agg, key=lambda k: (SEVERITY_ORDER.get(agg[k]["severity"], 9), -len(agg[k]["targets"]))):
        a = agg[key]
        shown = ", ".join(a["targets"][:4]) + (" …" if len(a["targets"]) > 4 else "")
        t.add_row(sev_markup(a["severity"]), escape(a["title"]), str(len(a["targets"])),
                  escape(shown), escape(a["summary"]))
    console.print(t)


def render_cve_table(console, cves: list) -> None:
    if not cves:
        return
    t = Table(title="◈ Known Vulnerabilities", title_style="warn.amber", border_style="dim.gray")
    t.add_column("Severity")
    t.add_column("CVE / ID", style="value")
    t.add_column("Match reason", style="label")
    t.add_column("Summary", overflow="fold")
    for c in sorted(cves, key=lambda x: SEVERITY_ORDER.get(x["severity"], 9)):
        t.add_row(sev_markup(c["severity"]), escape(c["id"]), escape(c.get("match", "")),
                  escape(c.get("summary", "")))
    console.print(t)


def render_osint_links(console, ip: str) -> None:
    links = {
        "Shodan": f"https://www.shodan.io/host/{ip}",
        "Censys": f"https://search.censys.io/hosts/{ip}",
        "ZoomEye": f"https://www.zoomeye.org/searchResult?q={ip}",
        "Google": f"https://www.google.com/search?q=%22{ip}%22+cctv+OR+camera+OR+login",
        "Maps": f"https://maps.google.com/?q={ip}",
    }
    t = Table.grid(padding=(0, 2))
    t.add_column(style="label", justify="right")
    t.add_column(style="info.blue")
    for name, url in links.items():
        t.add_row(name, escape(url))
    console.print(Panel(t, title="◈ Manual OSINT links", border_style="dim.gray", expand=False))
