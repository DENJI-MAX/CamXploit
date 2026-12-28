"""
CamXploit Pro - HTTP probing, brand fingerprinting, camera detection.
"""
import base64
import re
from concurrent.futures import ThreadPoolExecutor

import requests
import urllib3
from requests.adapters import HTTPAdapter

from .data import (
    BRAND_SIGNATURES, HTTP_HEADERS, HTTPS_PORTS, LOGIN_INDICATORS,
    MJPEG_INDICATORS, SNAPSHOT_PATHS, STREAM_INDICATORS,
)

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# One pooled session for the whole process: keep-alive + connection reuse make
# multi-path probing noticeably faster than one-off requests.get() calls.
_SESSION = requests.Session()
_SESSION.mount("http://", HTTPAdapter(pool_connections=64, pool_maxsize=64))
_SESSION.mount("https://", HTTPAdapter(pool_connections=64, pool_maxsize=64))
MAX_HTTP_WORKERS = 12


def http_get(ip: str, port: int, path: str = "/", timeout: float = 4.0,
             auth: tuple | None = None):
    """GET a URL, returning the Response or None on failure."""
    scheme = "https" if port in HTTPS_PORTS else "http"
    url = f"{scheme}://{ip}:{port}{path}"
    try:
        return _SESSION.get(url, timeout=(timeout, timeout), verify=False, auth=auth,
                            headers=HTTP_HEADERS, stream=False, allow_redirects=True)
    except requests.RequestException:
        return None


def _pmap(fn, items, workers=MAX_HTTP_WORKERS):
    """Map fn over items in parallel, keeping input order; failures -> None."""
    items = list(items)
    if not items:
        return []
    with ThreadPoolExecutor(max_workers=max(1, min(workers, len(items)))) as pool:
        return list(pool.map(lambda it: _safe(fn, it), items))


def _safe(fn, it):
    try:
        return fn(it)
    except Exception:  # a single broken endpoint must not abort the scan
        return None


def probe_http(ip: str, port: int, timeout: float = 4.0) -> dict | None:
    """Probe the web interface on a port; detect auth, title, brand hints."""
    r = http_get(ip, port, "/", timeout=timeout)
    if r is None:
        return None
    out = {
        "port": port,
        "status": r.status_code,
        "auth_type": None,
        "server": r.headers.get("Server", ""),
        "title": "",
        "content_type": r.headers.get("Content-Type", ""),
        "is_stream": False,
        "body": "",
    }
    www_auth = r.headers.get("WWW-Authenticate", "")
    if www_auth:
        low = www_auth.lower()
        out["auth_type"] = ("basic" if "basic" in low
                            else "digest" if "digest" in low
                            else www_auth.split()[0] if www_auth.split() else "unknown")
    ctype = out["content_type"].lower()
    if any(ind in ctype for ind in STREAM_INDICATORS + MJPEG_INDICATORS):
        out["is_stream"] = True
    body = ""
    ctype_main = ctype.split(";")[0]
    if ctype_main.startswith("text/html") or ctype_main == "application/xhtml+xml":
        body = r.text[:20000]
    else:
        try:
            body = r.text[:4000]
        except Exception:
            body = ""
    out["body"] = body
    m = re.search(r"<title[^>]*>(.*?)</title>", body, re.IGNORECASE | re.DOTALL)
    if m:
        out["title"] = m.group(1).strip()[:120]
    return out


_ALNUM = re.compile(r"[a-z0-9]")


def _sig_matcher(sig: str):
    """
    Long distinctive tokens match as substrings; short or fragmentary tokens
    (e.g. "unv", "elt", "IP8", "F-") only match on word boundaries so that
    ordinary page text does not produce a false brand hit.
    """
    letters = len(_ALNUM.findall(sig.lower()))
    if letters >= 5:
        return re.compile(re.escape(sig.lower()))
    return re.compile(r"(?<![a-z0-9])" + re.escape(sig.lower()) + r"(?![a-z0-9])")


_SIG_MATCHERS = {b: [(s, _sig_matcher(s)) for s in sigs]
                 for b, sigs in BRAND_SIGNATURES.items()}


def detect_brand(text: str) -> str | None:
    """
    Match brand signatures inside any text (page body, banner, headers).
    The brand with the highest weighted number of distinct signature hits
    wins (longer, more specific signatures weigh more).
    """
    low = (text or "").lower()
    if not low:
        return None
    best, best_score = None, 0.0
    for brand, matchers in _SIG_MATCHERS.items():
        score = 0.0
        for sig, rx in matchers:
            if rx.search(low):
                score += 1 + len(sig) / 10
        if score > best_score:
            best, best_score = brand, score
    return best


def looks_like_login(body: str) -> bool:
    low = (body or "").lower()
    hits = sum(1 for ind in LOGIN_INDICATORS if ind in low)
    return hits >= 2


def find_login_pages(ip: str, http_ports, timeout: float = 3.0):
    """Scan common paths for exposed admin login pages."""
    paths = ["/", "/admin", "/login", "/viewer", "/webadmin", "/index.html",
             "/doc/page/login.asp", "/login.htm", "/main.html"]
    found = []
    seen = set()
    seen_body = set()
    for port in http_ports:
        for path in paths:
            r = http_get(ip, port, path, timeout=timeout)
            if r is None or r.status_code >= 400:
                continue
            body = ""
            ctype = r.headers.get("Content-Type", "").lower()
            if ctype.startswith("text/html"):
                body = r.text[:12000]
            key = (port, path)
            if key in seen:
                continue
            seen.add(key)
            if looks_like_login(body) or r.status_code == 401:
                # dedupe identical login pages served on multiple paths
                body_key = hash(body[:8000]) if body else f"401:{port}"
                if body_key in seen_body:
                    continue
                seen_body.add(body_key)
                found.append({"port": port, "path": path, "status": r.status_code})
    return found


def auth_type_of(r) -> str | None:
    """Authentication scheme demanded by a response (None when open)."""
    www = r.headers.get("WWW-Authenticate", "")
    if www or r.status_code == 401:
        low = www.lower()
        return ("basic" if "basic" in low else "digest" if "digest" in low
                else www.split()[0] if www.split() else "unknown")
    return None


def check_http_auth(ip: str, http_ports, timeout: float = 4.0):
    """Which web ports demand authentication and of which type."""
    results = []
    for port, r in zip(http_ports, _pmap(lambda p: http_get(ip, p, "/", timeout), http_ports)):
        if r is None:
            continue
        atype = auth_type_of(r)
        if atype:
            results.append({"port": port, "type": atype})
    return results


def grab_snapshot(ip: str, port: int, timeout: float = 6.0, out_dir=None) -> dict | None:
    """
    Try to pull a JPEG snapshot from well-known camera endpoints.

    Saves the image to out_dir (if provided) named '<ip>_<port>_snap.jpg'
    and returns metadata about what worked.
    """
    from pathlib import Path
    if isinstance(out_dir, str):
        out_dir = Path(out_dir)
    for path in SNAPSHOT_PATHS:
        r = http_get(ip, port, path, timeout=timeout)
        if r is None or r.status_code != 200:
            continue
        ctype = r.headers.get("Content-Type", "").lower()
        if "image/jpeg" in ctype or "image/jpg" in ctype or "image/png" in ctype:
            ext = "png" if "png" in ctype else "jpg"
            saved = None
            if out_dir:
                try:
                    out_dir.mkdir(parents=True, exist_ok=True)
                    fname = f"{ip}_{port}{path.replace('/', '_').rstrip('_')[:60]}.{ext}"
                    target = out_dir / fname
                    with open(target, "wb") as f:
                        f.write(r.content)
                    saved = str(target)
                except OSError:
                    saved = None
            return {
                "url": f"{'https' if port in HTTPS_PORTS else 'http'}://{ip}:{port}{path}",
                "port": port, "path": path, "bytes": len(r.content), "saved": saved,
            }
        # MJPEG stream: first frame is a JPEG inside multipart data
        if "multipart/x-mixed-replace" in ctype or "image/jpeg" in r.content[:64].decode("utf-8", "replace").lower():
            data = r.content
            jstart = data.find(b"\xff\xd8")
            jend = data.find(b"\xff\xd9", jstart)
            if jstart >= 0 and jend > jstart:
                saved = None
                if out_dir:
                    try:
                        out_dir.mkdir(parents=True, exist_ok=True)
                        fname = f"{ip}_{port}_mjpeg_frame.jpg"
                        target = out_dir / fname
                        with open(target, "wb") as f:
                            f.write(data[jstart:jend + 2])
                        saved = str(target)
                    except OSError:
                        saved = None
                return {"url": f"http://{ip}:{port}{path}", "port": port,
                        "path": path, "bytes": jend - jstart + 2, "saved": saved}
    return None


def basic_auth_header(user: str, pwd: str) -> str:
    token = base64.b64encode(f"{user}:{pwd}".encode()).decode()
    return f"Basic {token}"
