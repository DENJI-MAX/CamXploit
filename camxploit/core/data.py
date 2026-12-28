"""
CamXploit Pro - Static knowledge base.

Port lists, service mappings, brand fingerprints, default credential
database and interesting paths. Inherited and expanded from the original
original CamXploit project, reorganised for the modular edition.
"""

# ---------------------------------------------------------------------------
# Ports commonly used by IP cameras / CCTV devices
# ---------------------------------------------------------------------------
COMMON_PORTS = [
    # Standard web ports
    80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 443,
    8080, 8443, 8000, 8001, 8008, 8081, 8082, 8083, 8084, 8085, 8086,
    8087, 8088, 8089, 8090, 8091, 8092, 8093, 8094, 8095, 8096, 8097,
    8098, 8099,
    # RTSP ports
    554, 8554, 10554, 1554, 2554, 3554, 4554, 5554, 6554, 7554, 9554,
    # RTMP ports
    1935, 1936, 1937, 1938, 1939,
    # Dahua / vendor-specific DVR ports
    37777, 37778, 37779, 37780, 37781, 37782, 37783, 37784, 37785, 37786,
    37787, 37788, 37789, 37790, 37791, 37792, 37793, 37794, 37795, 37796,
    37797, 37798, 37799, 37800,
    # ONVIF / WS-Discovery
    3702, 3703, 3704, 3705, 3706, 3707, 3708, 3709, 3710,
    # VLC / MPEG streaming
    8100, 8110, 8120, 8130, 8140, 8150, 8160, 8170, 8180, 8190,
    # Classic services worth flagging on a camera
    21, 22, 23, 25, 53, 110, 143, 993, 995,
    # Alternative / vendor ranges
    1024, 1025, 1026, 1027, 1028, 1029, 1030,
    2000, 2001, 2002, 2003, 2004, 2005,
    3000, 3001, 3002, 3003, 3004, 3005,
    4000, 4001, 4002, 4003, 4004, 4005,
    5000, 5001, 5002, 5003, 5004, 5005, 5006, 5007, 5008, 5009, 5010,
    6000, 6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6009, 6010,
    7000, 7001, 7002, 7003, 7004, 7005, 7006, 7007, 7008, 7009, 7010,
    9000, 9001, 9002, 9003, 9004, 9005, 9006, 9007, 9008, 9009, 9010,
    8888, 8889, 8890, 8891, 8892, 8893, 8894, 8895, 8896, 8897, 8898, 8899,
    9990, 9991, 9992, 9993, 9994, 9995, 9996, 9997, 9998, 9999,
    # MMS / legacy
    1755, 1756, 1757, 1758, 1759, 1760,
    # 10k..15k step ranges
    *[p + i for p in range(10000, 16000, 1000) for i in range(11)],
    # 20k..25k
    *[p + i for p in range(20000, 26000, 1000) for i in range(11)],
    # 30k..65k
    *[p + i for p in range(30000, 65000, 1000) for i in range(11)],
    65000, 65001, 65002, 65003, 65004, 65005, 65006, 65007, 65008, 65009, 65010,
]
COMMON_PORTS = list(dict.fromkeys(COMMON_PORTS))

PORT_SERVICE_MAP = {
    80: ("HTTP", "Web Interface"),
    81: ("HTTP-Alt", "Web Interface"),
    82: ("HTTP-Alt", "Web Interface"),
    83: ("HTTP-Alt", "Web Interface"),
    84: ("HTTP-Alt", "Web Interface"),
    85: ("HTTP-Alt", "Web Interface"),
    86: ("HTTP-Alt", "Web Interface"),
    87: ("HTTP-Alt", "Web Interface"),
    88: ("HTTP-Alt", "Web Interface"),
    89: ("HTTP-Alt", "Web Interface"),
    443: ("HTTPS", "Secure Web Interface"),
    8080: ("HTTP-Alt", "Web Interface"),
    8443: ("HTTPS-Alt", "Secure Web Interface"),
    8444: ("HTTPS-Alt", "Secure Web Interface"),
    8000: ("HTTP-Alt", "Web Interface / Hikvision SDK"),
    8001: ("HTTP-Alt", "Web Interface"),
    8008: ("HTTP-Alt", "Hikvision Web / API"),
    8888: ("HTTP-Alt", "Web Interface"),
    9000: ("HTTP-Alt", "Web Interface"),
    554: ("RTSP", "Real-Time Streaming Protocol"),
    8554: ("RTSP-Alt", "Real-Time Streaming Protocol"),
    10554: ("RTSP-Alt", "Real-Time Streaming Protocol"),
    1935: ("RTMP", "Real-Time Messaging Protocol"),
    3702: ("ONVIF", "WS-Discovery / Device Control"),
    37777: ("Dahua", "DVR/NVR Binary Service"),
    37778: ("Dahua", "DVR/NVR Binary Service"),
    1755: ("MMS", "Microsoft Media Server"),
    21: ("FTP", "File Transfer"),
    22: ("SSH", "Secure Shell"),
    23: ("Telnet", "Insecure Remote Shell"),
    25: ("SMTP", "Mail Transfer"),
    53: ("DNS", "Domain Name Service"),
    110: ("POP3", "Mail Retrieval"),
    143: ("IMAP", "Mail Retrieval"),
    993: ("IMAPS", "Secure Mail Retrieval"),
    995: ("POP3S", "Secure Mail Retrieval"),
}

HTTPS_PORTS = {443, 8443, 8444}

# Interesting paths to probe on detected web interfaces
COMMON_PATHS = [
    "/", "/admin", "/login", "/viewer", "/webadmin", "/video", "/stream",
    "/live", "/snapshot", "/onvif-http/snapshot", "/system.ini", "/config",
    "/setup", "/cgi-bin/", "/api/", "/camera", "/img/main.cgi",
]

# Default credentials commonly used on IP cameras / DVR / NVR.
DEFAULT_CREDENTIALS = {
    "admin": [
        "admin", "1234", "12345", "123456", "1234567", "12345678",
        "123456789", "admin123", "admin1234", "admin12345", "password",
        "pass", "123", "1111", "0000", "8888", "default", "admin@123",
        "Admin123", "Admin1234", "888888", "666666", "4321", "9999",
    ],
    "root": [
        "root", "toor", "1234", "12345", "123456", "pass", "password",
        "root123", "admin", "1111", "0000",
    ],
    "user": ["user", "user123", "password", "1234", "12345", "123456"],
    "guest": ["guest", "guest123", "1234", "12345", "123456"],
    "operator": ["operator", "operator123", "1234", "12345"],
    "administrator": ["administrator", "admin", "1234", "12345", "123456", "password"],
    "supervisor": ["supervisor", "1234", "12345", "123456", "password"],
    "support": ["support", "support123", "1234", "password"],
    "system": ["system", "system123", "1234", "12345", "123456"],
    "viewer": ["viewer", "viewer123", "1234", "12345"],
    "admin1": ["admin", "admin1", "1234", "12345", "123456", "password"],
    "888888": ["888888", "123456", "000000"],
    "666666": ["666666", "123456", "000000"],
}

# Priority pairs tried first (fast win path)
PRIORITY_CREDENTIALS = [
    ("admin", "admin"), ("admin", "123456"), ("admin", "1234"),
    ("admin", "admin123"), ("admin", "password"), ("root", "root"),
    ("root", "123456"), ("888888", "888888"), ("666666", "666666"),
    ("admin", "888888"), ("admin", "12345"), ("guest", "guest"),
]

# ---------------------------------------------------------------------------
# Brand fingerprinting
# ---------------------------------------------------------------------------
BRAND_SIGNATURES = {
    "Hikvision": [
        "hikvision", "webcomponents", "hik-web", "ISAPI", "Security login",
        "webSecurity", "doc/page/login", "Hikvision DS-", "hik_intercom",
    ],
    "Dahua": [
        "dahua", "dahuasecurity", " DWC-", "DH-", "login.htm?mac",
        "amcrest", "/css/dahua", "Lechange",
    ],
    "Axis": ["axis-cgi", "AXIS ", "axis.com", "vapix", "AXIS Media Control"],
    "Sony": ["sony", "SNC-", "Sony Network Camera"],
    "Bosch": ["bosch", "FLEXIDOME", "AUTODOME", "DINION", "Bosch Security"],
    "Samsung": ["samsung", "samsungsds", "SNB-", "SNV-", "Wisenet", "Hanwha"],
    "Panasonic": ["panasonic", "WV-", "Network Camera Viewer"],
    "Vivotek": ["vivotek", "VAD-", "IP8", "SD9"],
    "CP Plus": ["cpplus", "cp-plus", "CP-UNR", "CP-USC"],
    "Uniview": ["uniview", "UNV-", "unv", "NUVOTek"],
    "Foscam": ["foscam", "FI89", "FI98", "ipc-cgi"],
    "TP-Link": ["tplink", "TP-LINK", "VIGI"],
    "Reolink": ["reolink", "RLC-", "api.cgi"],
    "HuaWei": ["huawei", "HuaWei Tech"],
    "Avigilon": ["avigilon", "ACC "],
    "Pelco": ["pelco", "Spectra", "Sarix"],
    "Hanwha": ["hanwha", "wisenet", "snu-"],
    "Lilin": ["lilin", "CMX-"],
    "Zmodo": ["zmodo", "ZMSS"],
    "XMEye": ["xmeye", "XiongMai", "NetSurveillance"],
    # --- global consumer brands ---
    "Ezviz": ["ezviz", "EZVIZ", "hik-ezviz", "CS-CV"],
    "Imou": ["imou", "lechange", "IPC-F"],
    "Xiaomi": ["xiaomi", "mi camera", "mijia", "iscope"],
    "Yi": ["yi technology", "yi camera", "xiaomi yi"],
    "Tuya": ["tuya", "tuyapi", "tuya smart"],
    "D-Link": ["d-link", "dlink", "DCS-", "SharePort"],
    "TrendNet": ["trendnet", "TV-IP"],
    "Abus": ["abus", "TVAC", "PPIC"],
    "Netatmo": ["netatmo"],
    "Swann": ["swann", "SWDVR", "SWNVK"],
    "Lorex": ["lorex", "LNR-", "LHV-", "FLIR "],
    "FLIR": ["flir", "FEX-", "ax8", "FLIR Systems"],
    "Annke": ["annke", "NKBD"],
    "Zosi": ["zosi", "ZS-GX", "ZG"],
    "Night Owl": ["night owl", "NO-SD", "WNVR"],
    "Y-cam": ["y-cam", "ycam"],
    "Dericam": ["dericam"],
    "HoTop/HooToo": ["hootoo"],
    # --- global professional / enterprise brands ---
    "Honeywell": ["honeywell", "HHD", "HNIP", "Performance series"],
    "Mobotix": ["mobotix", "M1-", "MxPEG"],
    "ACTi": ["acti", "ACM-", "KCM-"],
    "Arecont": ["arecont", "AV-"],
    "March Networks": ["march networks", "MarchNetworks"],
    "Verkada": ["verkada"],
    "Ubiquiti": ["ubiquiti", "unifi protect", "UniFi", "ubnt"],
    "QNAP": ["qnap", "QVR"],
    "Synology": ["synology", "Surveillance Station"],
    "Hanwha Techwin": ["techwin"],
    "TVT": ["tvt", "TVT-"],
    "Jovision": ["jovision", "JVS-"],
    "Meriva": ["meriva"],
    "Longse": ["longse", "LS-"],
    # --- regional brands ---
    "Beward": ["beward", "BD-", "BS-"],
    "RVi": ["rvi", "RVi-"],
    "Trassir": ["trassir", "DSSL"],
    "E LT": ["E LT ", "e.cam", "elt-"],
    "Macroscop": ["macroscop"],
    "IDIS": ["idis", "DC-"],
    "Proline": ["proline", "PR-"],
    "Zavio": ["zavio", "F-"],
    "Edimax": ["edimax", "IC-"],
    "Kare": ["kare", "KA-"],
    "Smartec": ["smartec", "ST-"],
    "Videotec": ["videotec"],
    "GEUTEBRÜCK": ["geutebruck", "geutebrück", "GCore"],
    "Dallmeier": ["dallmeier", "PView"],
    "Videor (EHD)": ["videor", "eHD"],
    "JVC": ["jvc", "VN-"],
    "Canon": ["canon network", "VB-"],
    "Siemens": ["siemens", "CCIC"],
    "GreatWall": ["greatwall"],
}
BRAND_SIGNATURES = {b: s for b, s in BRAND_SIGNATURES.items() if s}

BRAND_PORTS = {
    "Hikvision": [8000, 8008],
    "Dahua": [37777, 37778],
    "Axis": [],
    "ONVIF-Device": [3702],
}

# RTSP URL templates per brand (suggestions)
RTSP_BRAND_PATHS = {
    "Hikvision": ["rtsp://{ip}:{port}/Streaming/Channels/{channel}01",
                  "rtsp://{ip}:{port}/Streaming/Channels/101"],
    "Dahua": ["rtsp://{ip}:{port}/cam/realmonitor?channel={channel}&subtype=0"],
    "Axis": ["rtsp://{ip}:{port}/axis-media/media.amp"],
    "Sony": ["rtsp://{ip}:{port}/media/video1"],
    "Bosch": ["rtsp://{ip}:{port}/rtsp_stream"],
    "Samsung": ["rtsp://{ip}:{port}/profile1/media.smp"],
    "Panasonic": ["rtsp://{ip}:{port}/MediaInput/h264"],
    "Vivotek": ["rtsp://{ip}:{port}/live.sdp"],
    "CP Plus": ["rtsp://{ip}:{port}/cam/realmonitor?channel={channel}&subtype=0"],
    "Uniview": ["rtsp://{ip}:{port}/media/video1"],
    "Foscam": ["rtsp://{ip}:{port}/videoMain"],
    "TP-Link": ["rtsp://{ip}:{port}/stream1"],
    "Reolink": ["rtsp://{ip}:{port}/h264Preview_01_main"],
    "Hanwha": ["rtsp://{ip}:{port}/profile1/media.smp"],
    "Lilin": ["rtsp://{ip}:{port}/video1"],
    "Zmodo": ["rtsp://{ip}:{port}/0"],
    "XMEye": ["rtsp://{user}:{pass}@{ip}:{port}/user={user}_password={pass}_channel={channel}_stream=0.sdp?real_stream"],
    "D-Link": ["rtsp://{ip}:{port}/live1.sdp", "rtsp://{ip}:{port}/live2.sdp"],
    "Amcrest": ["rtsp://{ip}:{port}/cam/realmonitor?channel={channel}&subtype=0"],
}

# Generic RTSP paths to try on unknown devices
RTSP_GENERIC_PATHS = [
    "/", "/live/ch00_0", "/h264", "/h264_1", "/stream1", "/media/video1",
    "/video1", "/cam/realmonitor?channel=1&subtype=0", "/stream", "/ch0_0.264",
    "/1", "/live.sdp", "/rtsp/live1", "/onvif1", "/media.smp",
    "/axis-media/media.amp", "/mpeg4/media.amp",
]

# HTTP snapshot endpoints commonly exposed
SNAPSHOT_PATHS = [
    "/snapshot.jpg", "/snapshot.cgi", "/image/jpeg.cgi", "/jpg/image.jpg",
    "/mjpg/video.mjpg", "/video/mjpg.cgi", "/axis-cgi/jpg/image.cgi",
    "/onvif-http/snapshot", "/webcapture.jpg", "/tmpfs/snap.jpg",
    "/cgi-bin/snapshot.cgi", "/img/snapshot.jpg", "/snap.jpg",
    "/ISAPI/Streaming/channels/101/picture", "/media/jpeg",
]

# Login page indicators
LOGIN_INDICATORS = [
    "password", "login", "username", "user_name", "passwd",
    "sign in", "signin", "log in", "authenticate", "<form",
]

MJPEG_INDICATORS = ["multipart/x-mixed-replace", "boundary=", "mjpeg"]
STREAM_INDICATORS = ["video/", "application/octet-stream", "multipart"]

HTTP_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "*/*",
    "Connection": "close",
}
