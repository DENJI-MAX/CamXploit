"""
CamXploit Pro - scan orchestrator.

Coordinates host discovery, port scanning, camera detection, RTSP/ONVIF
checks, credential tests, snapshots, GeoIP, CVE matching and risk scoring.
"""
import ipaddress
from pathlib import Path
import re
from concurrent.futures import ThreadPoolExecutor

from rich.progress import (BarColumn, MofNCompleteColumn, Progress, SpinnerColumn,
                           TaskProgressColumn, TextColumn, TimeElapsedColumn)

from .core import data as D
from .core.detect import (detect_brand, grab_snapshot, find_login_pages,
                          probe_http)
from .core.detect import _pmap as http_pmap
from .core.geoip import get_geo_info, maps_links
from .core.onvif import probe_onvif_http
from .core.rtsp import (probe_rtsp_ports, rtsp_describe, suggest_rtsp_urls,
                        test_rtsp_credentials)
from .core.scanner import discover_hosts, scan_ports, tcp_ping
from .theme import make_console
from .ui import render_target_summary
from .vuln.risk import match_cves, score_target


HTTP_PROBE_PORTS = (
    80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 443, 8080, 8443,
    8000, 8001, 8008, 8888, 9000, 8081, 8082, 8083, 8084,
    8085, 8086, 8087, 8088, 8089, 8090,
)


def parse_targets(spec: str):
    """
    Accept: single IP, IP:PORT, CIDR, range a.b.c.d-a.b.c.e or hostname.
    Returns (targets:list[str], forced_ports:list[int])
    """
    forced = []
    spec = spec.strip()
    m = re.match(r"^([\w.\-]+):(\d+)$", spec)
    if m and not m.group(1).count(":") > 1:
        host = m.group(1)
        forced = [int(m.group(2))]
        spec = host
    targets = []
    try:
        net = ipaddress.ip_network(spec, strict=False)
        if "/" in spec:
            targets = [str(h) for h in net.hosts()] or [str(net.network_address)]
            if net.num_addresses == 1:
                targets = [str(net.network_address)]
        else:
            targets = [str(net.network_address)]
        return targets, forced
    except ValueError:
        pass
    # Range like 192.168.1.10-20 (same last octet expansion)
    m = re.match(r"^(\d+\.\d+\.\d+)\.(\d+)-(\d+)$", spec)
    if m:
        a, b = int(m.group(2)), int(m.group(3))
        if a <= b <= 255:
            targets = [f"{m.group(1)}.{i}" for i in range(a, b + 1)]
            return targets, forced
    # Full range like 10.0.0.250-10.0.1.5 (may cross octet boundaries)
    m = re.match(r"^(\d+\.\d+\.\d+\.\d+)-(\d+\.\d+\.\d+\.\d+)$", spec)
    if m:
        try:
            start, end = ipaddress.IPv4Address(m.group(1)), ipaddress.IPv4Address(m.group(2))
        except ipaddress.AddressValueError:
            start = end = None
        if start is not None and start <= end and int(end) - int(start) <= 65536:
            targets = [str(ipaddress.IPv4Address(i)) for i in range(int(start), int(end) + 1)]
            return targets, forced
    # hostname fallback
    targets = [spec]
    return targets, forced


def load_target_file(path: Path):
    out, forced = [], []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        ts, fs = parse_targets(line)
        out.extend(ts)
        forced.extend(fs)
    return out, forced


class Engine:
    def __init__(self, opts):
        self.opts = opts
        self.console = make_console(no_color=opts.no_color, quiet=opts.quiet)

    def _progress(self):
        return Progress(
            SpinnerColumn(style="banner.cyan"),
            TextColumn("[progress.description]{task.description}", style="label"),
            BarColumn(bar_width=30, style="banner.purple", complete_style="banner.cyan"),
            TaskProgressColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=self.console, transient=False,
        )

    # ------------------------------------------------------------------
    def scan_target(self, ip: str, forced_ports: list) -> dict:
        o = self.opts
        res = {"target": ip, "open_ports": [], "banner": "", "brand": None,
               "http_titles": [], "web_auth": [], "login_pages": [],
               "rtsp_ports": [], "rtsp_suggestions": [], "rtsp_credentials": [],
               "http_credentials": [], "onvif": [], "streams": [], "snapshots": [],
               "geo": {}, "cves": [], "findings": []}

        if not tcp_ping(ip, timeout=o.timeout) and not (
                forced_ports and tcp_ping(ip, ports=forced_ports, timeout=o.timeout)):
            res["is_camera"] = False
            res["note"] = "host unreachable (TCP ping failed)"
            score_target(res)
            return res

        ports = D.COMMON_PORTS + [p for p in forced_ports if p not in D.COMMON_PORTS]
        res["open_ports"] = scan_ports(ip, ports=ports, timeout=o.timeout,
                                       threads=o.threads)

        # ---- banner / service refinement -------------------------------
        banners = [p["banner"] for p in res["open_ports"] if p.get("banner")]
        res["banner"] = banners[0] if banners else ""

        # ---- HTTP probing ----------------------------------------------
        http_ports = [p["port"] for p in res["open_ports"]
                      if p["service"].startswith(("HTTP", "HTTPS")) or p["port"] in
                      HTTP_PROBE_PORTS or p["port"] in forced_ports]
        page_texts = []
        for port, info in zip(http_ports, http_pmap(
                lambda pt: probe_http(ip, pt, timeout=max(o.timeout, 3.0)), http_ports)):
            if not info:
                continue
            if info["title"]:
                res["http_titles"].append(f"port {port}: {info['title']}")
            if info["auth_type"]:
                res["web_auth"].append({"port": port, "type": info["auth_type"]})
            if info["is_stream"]:
                res["streams"].append(f"http://{ip}:{port}/ ({info['content_type']})")
            page_texts.append(info["body"])
            page_texts.append(info["server"])
        res["login_pages"] = find_login_pages(ip, http_ports, timeout=max(o.timeout, 3.0))

        # ---- RTSP --------------------------------------------------------
        res["rtsp_ports"] = probe_rtsp_ports(ip, res["open_ports"], timeout=max(o.timeout, 3.0))
        rtsp_creds = []
        for port, desc in zip(res["rtsp_ports"], http_pmap(
                lambda pt: rtsp_describe(ip, pt, "/", None, timeout=max(o.timeout, 3.0)),
                res["rtsp_ports"])):
            if desc["auth_required"]:
                if o.test_creds:
                    found = test_rtsp_credentials(ip, port, brand=None,
                                                  timeout=max(o.timeout, 3.0))
                    rtsp_creds.extend(found)
            else:
                res["rtsp_no_auth"] = True
        res["rtsp_credentials"] = rtsp_creds

        # ---- ONVIF -------------------------------------------------------
        onvif_hits = []
        onvif_ports = [p["port"] for p in res["open_ports"]
                       if p["port"] in (3702, 80, 8080, 8000, 8899, 2020)]
        for port, hit in zip(onvif_ports, http_pmap(
                lambda pt: probe_onvif_http(ip, pt, timeout=max(o.timeout, 3.0)), onvif_ports)):
            if hit:
                onvif_hits.append(hit["url"])
        res["onvif"] = onvif_hits

        # ---- brand -------------------------------------------------------
        brand = None
        haystack = " ".join([res["banner"]] + page_texts +
                            [str(p.get("banner", "")) for p in res["open_ports"]])
        brand = detect_brand(haystack)
        if not brand and onvif_hits:
            brand = detect_brand(" ".join(onvif_hits))
        res["brand"] = brand

        # ---- snapshots ---------------------------------------------------
        if o.screenshots:
            for port in http_ports[:3]:
                snap = grab_snapshot(ip, port, timeout=8.0, out_dir=o.output_dir)
                if snap:
                    res["snapshots"].append(snap)
                    break

        # ---- suggestions -------------------------------------------------
        for port in res["rtsp_ports"][:2]:
            cred = res["rtsp_credentials"][0] if res["rtsp_credentials"] else None
            res["rtsp_suggestions"].extend(suggest_rtsp_urls(ip, port, brand, cred))
        res["rtsp_suggestions"] = res["rtsp_suggestions"][:5]

        # ---- camera verdict ----------------------------------------------
        cam_signals = 0
        if res["rtsp_ports"]:
            cam_signals += 1
        if res["rtsp_suggestions"]:
            cam_signals += 1
        if any(k in " ".join(page_texts).lower() for k in
               ("camera", "cctv", "nvr", "dvr", "webcomponents", "surveillance")):
            cam_signals += 1
        if brand:
            cam_signals += 1
        if res["login_pages"]:
            cam_signals += 1
        if any(p["port"] in (554, 8554, 37777, 37778, 8000, 3702) for p in res["open_ports"]):
            cam_signals += 1
        res["is_camera"] = cam_signals >= 2

        # ---- CVE + risk ---------------------------------------------------
        res["cves"] = match_cves(brand, banners + page_texts)
        score_target(res)

        # ---- GeoIP --------------------------------------------------------
        try:
            ip_is_public = not ipaddress.ip_address(ip).is_private
        except ValueError:
            ip_is_public = True  # hostname targets: let GeoIP resolve
        if ip_is_public:
            res["geo"] = get_geo_info(ip)
            res["maps"] = maps_links(ip, res["geo"].get("loc", ""))
        return res

    # ------------------------------------------------------------------
    def run(self, targets, forced_ports):
        o = self.opts
        all_results = []
        with self._progress() as prog:
            # host discovery phase for big lists
            if len(targets) > 8:
                task = prog.add_task("host discovery", total=len(targets))
                alive = discover_hosts(targets, timeout=o.timeout, threads=o.threads,
                                       progress_cb=lambda d, t: prog.update(task, completed=d))
                self.console.print(
                    f"  [label]discovery:[/] [value]{len(alive)}/{len(targets)}[/] hosts alive")
                targets = alive
            if not targets:
                return all_results

            task = prog.add_task("scanning targets", total=len(targets))
            for idx, ip in enumerate(targets, 1):
                res = self.scan_target(ip, forced_ports)
                all_results.append(res)
                prog.update(task, completed=idx)
                self.console.print(
                    f"  [dim.gray]({idx}/{len(targets)})[/] "
                    f"[title.cyan]{ip}[/] "
                    f"[{'ok.green' if res.get('is_camera') else 'dim.gray'}]"
                    f"{'CAMERA' if res.get('is_camera') else 'no camera'}[/] "
                    f"risk={res.get('risk_score', 0)}"
                )
                if not o.quiet:
                    render_target_summary(self.console, res)
        return all_results
