"""
CamXploit Pro - TCP port scanner & host discovery.

Pure-stdlib threaded TCP connect scanner with optional banner grabbing and
a cheap ICMP/TCP host-discovery sweep for CIDR targets.
"""
import socket
import struct
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from .data import COMMON_PORTS, PORT_SERVICE_MAP

socket.setdefaulttimeout(None)


def _scan_port(ip: str, port: int, timeout: float):
    """Return (port, banner_or_None) when the port is open, else None."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            if s.connect_ex((ip, port)) != 0:
                return None
        banner = ""
        # Cheap banner grab for services that talk first (FTP/SSH/RTSP).
        if port in (21, 22, 23, 25, 554, 8554):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(min(timeout, 3.0))
                    s.connect((ip, port))
                    data = s.recv(256)
                    banner = data.decode("utf-8", "replace").strip()
            except OSError:
                banner = ""
        return (port, banner)
    except OSError:
        return None


def scan_ports(ip: str, ports=None, timeout: float = 1.0, threads: int = 100,
               progress_cb=None):
    """
    Threaded TCP-connect scan.

    Args:
        ip: target address.
        ports: iterable of ports (defaults to COMMON_PORTS).
        timeout: per-connection timeout in seconds.
        threads: worker thread count.
        progress_cb: optional callable(done, total) for progress UI.

    Returns:
        list of dicts: {"port", "service", "desc", "banner"}
    """
    ports = sorted(set(ports if ports is not None else COMMON_PORTS))
    results = []
    lock = threading.Lock()
    done = 0

    def worker(p):
        nonlocal done
        r = _scan_port(ip, p, timeout)
        with lock:
            done += 1
            if progress_cb:
                progress_cb(done, len(ports))
        if r:
            port, banner = r
            svc, desc = PORT_SERVICE_MAP.get(p, ("Unknown", "Unidentified service"))
            return {"port": port, "service": svc, "desc": desc, "banner": banner}
        return None

    with ThreadPoolExecutor(max_workers=max(1, threads)) as pool:
        futures = [pool.submit(worker, p) for p in ports]
        for fut in as_completed(futures):
            res = fut.result()
            if res:
                results.append(res)
    results.sort(key=lambda x: x["port"])
    return results


# ---------------------------------------------------------------------------
# Host discovery for CIDR / range targets
# ---------------------------------------------------------------------------

def tcp_ping(ip: str, ports=(80, 443, 554, 8000, 8080), timeout: float = 1.0) -> bool:
    """Fast liveness check: does any of a few ports accept a TCP connection?"""
    for p in ports:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(timeout)
                if s.connect_ex((ip, p)) == 0:
                    return True
        except OSError:
            continue
    return False


def discover_hosts(hosts, timeout: float = 1.0, threads: int = 150, progress_cb=None):
    """Filter a host iterable down to ones that look alive."""
    hosts = list(hosts)
    alive = []
    done = 0
    lock = threading.Lock()

    def worker(ip):
        nonlocal done
        ok = tcp_ping(ip, timeout=timeout)
        with lock:
            done += 1
            if progress_cb:
                progress_cb(done, len(hosts))
        return ip if ok else None

    with ThreadPoolExecutor(max_workers=max(1, threads)) as pool:
        for fut in as_completed([pool.submit(worker, h) for h in hosts]):
            ip = fut.result()
            if ip:
                alive.append(ip)
    alive.sort(key=lambda h: socket.inet_aton(h))
    return alive
