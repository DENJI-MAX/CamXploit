"""
CamXploit Pro - IP intelligence (GeoIP / ASN) with graceful offline fallback.
"""
import json
import socket

import requests

GEO_TIMEOUT = 6.0

_in_memory_cache: dict = {}


def get_geo_info(ip: str, offline: bool = False) -> dict:
    """Query ipinfo.io for location/ASN data; degrade gracefully."""
    if ip in _in_memory_cache:
        return _in_memory_cache[ip]
    if offline:
        return {"ip": ip, "city": "", "country": "", "org": "", "offline": True}
    info = {"ip": ip, "city": "", "region": "", "country": "", "org": "", "loc": ""}
    try:
        r = requests.get(f"https://ipinfo.io/{ip}/json", timeout=GEO_TIMEOUT)
        if r.status_code == 200:
            data = r.json()
            info.update({
                "ip": ip,
                "city": data.get("city", ""),
                "region": data.get("region", ""),
                "country": data.get("country", ""),
                "org": data.get("org", ""),
                "loc": data.get("loc", ""),
            })
    except requests.RequestException:
        # Fallback: local reverse DNS (offline-safe)
        try:
            host, _, _ = socket.gethostbyaddr(ip)
            info["hostname"] = host
        except (OSError, socket.herror):
            pass
        info["offline"] = True
    _in_memory_cache[ip] = info
    return info


def maps_links(ip: str, loc: str = "") -> dict:
    links = {
        "google_maps": f"https://maps.google.com/?q={ip}",
        "google_earth": f"https://earth.google.com/web/search/{loc or ip}",
    }
    return links
