"""
CamXploit Pro - ONVIF WS-Discovery over UDP multicast.
"""
import socket
import uuid

WSDD_ADDR = ("239.255.255.250", 3702)

SOAP_TMPL = """<?xml version="1.0" encoding="UTF-8"?>
<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope"
                   xmlns:wsa="http://schemas.xmlsoap.org/ws/2004/08/addressing"
                   xmlns:dn="http://www.onvif.org/ver10/network/wsdl">
  <SOAP-ENV:Header>
    <wsa:MessageID>urn:uuid:{mid}</wsa:MessageID>
    <wsa:To SOAP-ENV:mustUnderstand="true">urn:schemas-xmlsoap-org:ws:2005:04:discovery</wsa:To>
    <wsa:Action SOAP-ENV:mustUnderstand="true">http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</wsa:Action>
  </SOAP-ENV:Header>
  <SOAP-ENV:Body>
    <dn:Probe/>
  </SOAP-ENV:Body>
</SOAP-ENV:Envelope>
"""


def discover_onvif(timeout: float = 3.0, scope: str = ""):
    """
    Broadcast an ONVIF WS-Discovery Probe; return XAddrs of devices that reply.

    Note: works only on the local L2 network segment (UDP multicast); for
    remote targets use the ONVIF port probe instead.
    """
    msg = SOAP_TMPL.format(mid=str(uuid.uuid4())).encode()
    results = []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.settimeout(timeout)
            s.sendto(msg, WSDD_ADDR)
            while True:
                try:
                    data, _addr = s.recvfrom(65535)
                except socket.timeout:
                    break
                text = data.decode("utf-8", "replace")
                addrs = _extract_xaddrs(text)
                if addrs:
                    results.extend(addrs)
    except OSError:
        return []
    return list(dict.fromkeys(results))


def _extract_xaddrs(xml_text: str):
    import re
    m = re.findall(r"<(?:[\w]+:)?XAddrs>([^<]+)</(?:[\w]+:)?XAddrs>", xml_text)
    out = []
    for chunk in m:
        for u in chunk.split():
            if u.startswith("http"):
                out.append(u)
    return out


def probe_onvif_http(ip: str, port: int, timeout: float = 4.0):
    """
    Direct ONVIF service probe on a TCP port (works for remote targets):
    POST a GetSystemDateAndTime SOAP request to /onvif/device_service.
    """
    import requests
    body = """<?xml version="1.0" encoding="UTF-8"?>
<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope">
  <s:Body xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
          xmlns:xsd="http://www.w3.org/2001/XMLSchema">
    <GetSystemDateAndTime xmlns="http://www.onvif.org/ver10/device/wsdl"/>
  </s:Body>
</s:Envelope>"""
    headers = {"Content-Type": "application/soap+xml; charset=utf-8", **{
        "User-Agent": "CamXploitPro"}}
    for path in ("/onvif/device_service", "/onvif/device"):
        try:
            r = requests.post(f"http://{ip}:{port}{path}", data=body, headers=headers,
                              timeout=timeout, verify=False)
            if r.status_code == 200 and ("SystemDateAndTime" in r.text or "GetScopes" in r.text):
                manufacturer = ""
                import re
                m = re.search(r"<(?:[\w]+:)?Manufacturer>([^<]+)<", r.text)
                if m:
                    manufacturer = m.group(1)
                return {"url": f"http://{ip}:{port}{path}", "manufacturer": manufacturer}
        except requests.RequestException:
            continue
    return None
