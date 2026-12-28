"""
CamXploit Pro - RTSP probing, credential testing and smart URL suggestions.
"""
import base64
import socket

from .data import PRIORITY_CREDENTIALS, RTSP_BRAND_PATHS, RTSP_GENERIC_PATHS


def rtsp_describe(ip: str, port: int, path: str = "/", creds: tuple | None = None,
                  timeout: float = 4.0):
    """
    Send a minimal RTSP DESCRIBE. Returns dict with:
      reachable, server, auth_required, status
    """
    if not path.startswith("/"):
        path = "/" + path
    auth_line = ""
    if creds:
        token = base64.b64encode(f"{creds[0]}:{creds[1]}".encode()).decode()
        auth_line = f"Authorization: Basic {token}\r\n"
    req = (
        f"DESCRIBE rtsp://{ip}:{port}{path} RTSP/1.0\r\n"
        f"CSeq: 1\r\n"
        f"{auth_line}"
        "User-Agent: CamXploitPro\r\n"
        "Accept: application/sdp\r\n"
        "\r\n"
    )
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            s.connect((ip, int(port)))
            s.sendall(req.encode())
            data = s.recv(4096)
            resp = data.decode("utf-8", "replace")
    except OSError:
        return {"reachable": False, "server": "", "auth_required": False, "status": 0}
    first_line = resp.splitlines()[0] if resp else ""
    status = 0
    if "RTSP/" in first_line:
        try:
            status = int(first_line.split()[1])
        except (IndexError, ValueError):
            status = 0
    server = ""
    for line in resp.splitlines():
        if line.lower().startswith("server:"):
            server = line.split(":", 1)[1].strip()
            break
    return {
        "reachable": status > 0,
        "server": server,
        "auth_required": status in (401, 403),
        "status": status,
        "body": resp[:1200],
    }


def probe_rtsp_ports(ip: str, open_ports, timeout: float = 4.0):
    """
    For every open port, quickly check if it speaks RTSP.
    Returns list of RTSP ports found (any-port RTSP detection).
    """
    rtsp_ports = []
    for entry in open_ports:
        port = entry["port"] if isinstance(entry, dict) else entry
        if port in (80, 443, 21, 22, 23, 53):
            continue
        res = rtsp_describe(ip, port, "/", None, timeout=timeout)
        if res["reachable"]:
            rtsp_ports.append(port)
    return rtsp_ports


def test_rtsp_credentials(ip: str, port: int, brand: str | None = None,
                          max_pairs: int = 60, timeout: float = 4.0):
    """
    Test priority default credential pairs against an RTSP endpoint that
    answered 401. Returns list of working pairs.
    """
    pairs = list(PRIORITY_CREDENTIALS)
    if brand == "XMEye":
        pairs = [("admin", "123456"), ("admin", "admin"), ("admin", "")] + pairs
    working = []
    for user, pwd in pairs[:max_pairs]:
        res = rtsp_describe(ip, port, "/", (user, pwd), timeout=timeout)
        if res["status"] == 200:
            working.append({"port": port, "user": user, "pass": pwd})
        if res["status"] == 404:
            # auth OK but wrong path -> credentials worked
            working.append({"port": port, "user": user, "pass": pwd})
    return working


def suggest_rtsp_urls(ip: str, port: int, brand: str | None, creds=None):
    """Generate likely-valid RTSP URLs for a detected brand."""
    templates = RTSP_BRAND_PATHS.get(brand, ["rtsp://{ip}:{port}/" + p for p in RTSP_GENERIC_PATHS])
    urls = []
    for t in templates[:6]:
        url = t.format(ip=ip, port=port, channel=1,
                       user=(creds["user"] if creds else "admin"),
                       pass_="", **{"pass": (creds["pass"] if creds else "12345")})
        urls.append(url)
    if not urls:
        urls = [f"rtsp://{ip}:{port}/" + p for p in RTSP_GENERIC_PATHS[:6]]
    return urls
