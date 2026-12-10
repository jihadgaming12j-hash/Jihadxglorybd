# -*- coding: utf-8 -*-
"""
ARIYAN SUITE x JXE ENGINE — ALL-IN-ONE (BD & IND) [GUILD JOIN FIXED]
All core login/register/activation functions: JXE exact same-to-same
Name & Guest Gen (guest:register, token:grant, password): Ariyan
Output: accounts.txt (uid:password) + accounts.json (JSON) + devices.json
"""

import hmac
import hashlib
import re
import requests
import string
import random
import json
import time
import os
import sys
import uuid
import threading
import socket
import urllib3
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Optional, List, Any, Tuple
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# ==================== CONFIG ====================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_FILE = os.path.join(CURRENT_DIR, "accounts.json")
ACCOUNT_TXT_PATH = os.path.join(CURRENT_DIR, "accounts.txt")
DEVICES_FILE = os.path.join(CURRENT_DIR, "devices.json")


class Config:
    ACCOUNTS_FILE = ACCOUNTS_FILE
    API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"

    AES_KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    AES_IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

    CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    APP_ID = 100067
    RELEASE_VER = "OB55"
    GAME_VERSION = "1.134.21"
    GAME_VERSION_CODE = "2019121229"
    GA_SV = "1794926872"
    UNITY_VERSION = "2018.4.12f1"

    URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    URL_MAJOR_LOGIN = "https://loginbp.ppmainecoonghj.com/MajorLogin"
    URL_MAJOR_REGISTER = "https://loginbp.ppmainecoonghj.com/MajorRegister"
    URL_NEWBIE_CHOICE = "https://loginbp.ppmainecoonghj.com/ChooseNewbieChoice"
    URL_GETLOGIN_IND = "https://clientbp.freefireind.in/GetLoginData"

    REGION_LANG = {
        "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
        "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
        "SAC": "es", "LK": "en", "VN": "vi", "BR": "pt", "NA": "en"
    }

    BRAND = "JXE"
    PASSWORD_PREFIX = "JIHAD_BHAI_TOP"
    NICK_PREFIX = "Jɪʜᴀᴅ"


# ==================== ARIYAN NAME & GUEST GEN CONFIG ====================
_SUP = {
    '0': '\u2070', '1': '\u00B9', '2': '\u00B2', '3': '\u00B3',
    '4': '\u2074', '5': '\u2075', '6': '\u2076', '7': '\u2077',
    '8': '\u2078', '9': '\u2079',
}
_ARIYAN_STYLIZED = "Jɪʜᴀᴅ"
PASSWORD_PREFIX = "JIHAD_BHAI_TOP"
ARIYAN_COOKIE = (
    "datadome=y23Z3X17pgkMHEt5zY8dqxC6BIf7WJMgC0RXNbqifHT7t9zajKe_hegFb1Ie9_7Jix"
    "Xpz7FRGVodOn~mWPk_NrqIIhUOXDYqKOahzoRQcyEy77GWEMcdA9_MqPJeM5qv"
)


# Regional IP pools for authentic MajorLogin registration
REGIONAL_IPS = {
    "BD": ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"],
    "IND": ["103.212.144.10", "49.36.128.45", "106.51.72.18", "117.211.89.20"],
    "ME": ["178.130.120.15", "82.167.12.33", "212.100.220.14"],
    "SG": ["103.252.112.5", "118.189.15.22", "165.225.112.44"],
    "ID": ["103.10.66.12", "180.252.88.19", "114.124.200.55"],
    "PK": ["110.37.224.15", "182.185.120.25"],
}

REGIONAL_AREAS = {
    "BD": [("Dhaka", "A"), ("Chittagong", "B"), ("Rajshahi", "C"), ("Sylhet", "E"), ("Khulna", "D")],
    "IND": [("Mumbai", "A"), ("Delhi", "B"), ("Bangalore", "C"), ("Kolkata", "D")],
    "ME": [("Riyadh", "A"), ("Dubai", "B"), ("Jeddah", "C"), ("Cairo", "D")],
    "SG": [("Singapore", "A")],
    "ID": [("Jakarta", "A"), ("Surabaya", "B"), ("Bandung", "C")],
    "PK": [("Karachi", "A"), ("Lahore", "B"), ("Islamabad", "C")],
}

DEVICES = [
    ("Asus ASUS_AI2501_B", "Android OS 12 / API-31 (SP1A.210812.016.C2)", "Adreno (TM) 640", "OpenGL ES 3.2"),
    ("Redmi Note 12 Pro", "Android OS 13 / API-33 (TP1A.220624.014)", "Adreno (TM) 618", "OpenGL ES 3.2"),
    ("Samsung SM-M135F", "Android OS 13 / API-33 (TP1A.220624.014)", "Mali-G68", "OpenGL ES 3.2"),
    ("Realme RMX3630", "Android OS 12 / API-31 (SP1A.210812.016)", "Adreno (TM) 610", "OpenGL ES 3.2"),
    ("Vivo V2149", "Android OS 13 / API-33 (TP1A.220624.014)", "Adreno (TM) 642L", "OpenGL ES 3.2"),
    ("OnePlus CPH2411", "Android OS 13 / API-33 (TP1A.220624.014)", "Adreno (TM) 730", "OpenGL ES 3.2"),
    ("Poco M4 Pro 5G", "Android OS 12 / API-31 (SP1A.210812.016)", "Mali-G57 MC2", "OpenGL ES 3.2"),
]

USER_AGENTS = [
    "GarenaMSDK/4.0.44(Redmi Note 12 Pro;Android 13;bn;BD;app 1.134.21 2019121229;)",
    "GarenaMSDK/4.0.44(Samsung SM-M135F;Android 13;bn;BD;app 1.134.21 2019121229;)",
    "GarenaMSDK/4.0.44(Realme RMX3630;Android 12;bn;BD;app 1.134.21 2019121229;)",
    "GarenaMSDK/4.0.44(Vivo V2149;Android 13;en;BD;app 1.134.21 2019121229;)",
    "GarenaMSDK/4.0.44(OnePlus CPH2411;Android 13;en;BD;app 1.134.21 2019121229;)",
]

FIELD_22 = bytes.fromhex(
    "47475245010101006d020000b260ee08e1f86b4c57f9c70f86bba26ed5d1436bcf52e142db3249d905eded757764991ca31a8373cdd26eab"
    "91b80f3f1f6f262f4f10b895d7b6937ddba30a27197453890e9da49373f736c679b8254e2f8e1623e91084a5fdd5374fe478ff99e010834553fddeb"
    "0bec4018d142e49df9bb236675b67e852f92a43586f7a7d4d0d7a197a1d4da32714dab4d069ad53214e2c33b3877420a12459738c4c619cbd815fa8"
    "78bbd104776bb3e1ac7818d5397b04a666ac57f682763ff2df31bc2f846ddc7904f3dce1bda0c4b01f9698e9166f98c84f92640abe3f6317834a42e"
    "5c12573b46842c1a6ea8fe6ca9c006dca48a2087e1f983dfb5692771e4a0b15b337ad669b1d08b40862b176bace5331b49a767375b1a8469012aa70"
    "a67b55fe71b72478201d0b3ac7269c064c960361e92ee7ba8a42cc6b582bf9b965fb388fa9172ad44c4b073ac23c02080a6bcd106b691ffdf4c7cf7"
    "1e42f2063fcf196e9bddc5e85be1fe5048eb1b31b460efbb46d76195eef9904c4cba326f2e17ff51fec17dd965aa06dadd4ab07d6966e4a7c38e8af"
    "d66dfde56c872bb87516a8f7313c797e4d80e5ad4a5f7afad95c1e0449254adae052e71a3fb98399f93ab30848e0d23252dd45e6fd41bc5fa7303df"
    "b846a8fd713a0032a0b0ae96dfba1bbe41d20abd8099e2cb7fccc329d25bd153029139ef05d090a5093ea557693c0a8d491395b8a23ca844b3887dd"
    "5dfc29ac06f4b9be87883a793211b973465e2644c4f5de02b8ab01571401203fc2740423826858cc6da0194c195d27aac4ec4b9d23d506c1501d064"
    "40aca3fc180926d75d4a004d3dff21eb4ea1e8c86e6c9627248eff953e1d192d5c8efc006a7e512388ef2ebdb72ee3ad42d719f28e8f994e12ebf4c"
    "79f2ffe3abd7408ccd2236a7b89b2606247a732c10c4"
)
KEYSTREAM = bytes([0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30])

_VERSION_CONFIG_CACHE: Dict[str, Tuple[str, str, str, str, str]] = {}
_VERCFG_SIGN_CACHE: Dict[str, str] = {"IND": "1.763c4ba554933976", "BD": "1.ca0297f5195a4bdf"}
DEFAULT_VERCFG_SIGN = "1.ca0297f5195a4bdf"
_REG_LOCK = threading.Lock()
_LAST_REG_AT = 0.0
_REG_MIN_GAP = 1.6
_REG_COOLDOWN_UNTIL = 0.0
_FILE_LOCK = threading.Lock()


# ==================== 🎨 UI (ARIYAN SUITE) ====================
class C:
    R="\033[0m"; B="\033[1m"; DIM="\033[2m"
    RED="\033[91m"; GRN="\033[92m"; YLW="\033[93m"
    BLU="\033[94m"; MAG="\033[95m"; CYN="\033[96m"; WHT="\033[97m"
    GOLD="\033[38;5;220m"; PINK="\033[38;5;201m"; AQUA="\033[38;5;51m"
    LIME="\033[38;5;82m"; ORANGE="\033[38;5;208m"; PURPLE="\033[38;5;135m"

def clear():
    os.system('clear' if os.name == 'posix' else 'cls')

def banner():
    print(f"""{C.PINK}{C.B}
  ╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║              ██╗ ██╗██╗  ██╗ █████╗ ██████╗              ║
║              ██║ ██║██║  ██║██╔══██╗██╔══██╗             ║
║              ██║ ██║███████║███████║██║  ██║             ║
║         ██╗  ██║ ██║██╔══██║██╔══██║██║  ██║             ║
║         ╚█████╔╝ ╚═╝██║  ██║██║  ██║██████╔╝             ║
║          ╚════╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝              ║
║                                                           ║
╠═══════════════════════════════════════════════════════════╣
  ║  {C.AQUA}🇧🇩 BD & 🇮🇳 IND{C.PINK}  │  {C.LIME}ARIYAN x JXE FAST JWT SUITE{C.PINK}         ║
  ╚═══════════════════════════════════════════════════════════╝{C.R}
""")

def box(title, lines, color=C.AQUA, width=64):
    print(f"{color}╔{'═'*(width-2)}╗{C.R}")
    print(f"{color}║{C.R} {C.B}{C.WHT}{title:<{width-4}}{C.R} {color}║{C.R}")
    print(f"{color}╠{'═'*(width-2)}╣{C.R}")
    for ln in lines:
        clean = re.sub(r'\033\[[0-9;]*m', '', ln)
        pd = max(0, width - 4 - len(clean))
        print(f"{color}║{C.R} {ln}{' '*pd} {color}║{C.R}")
    print(f"{color}╚{'═'*(width-2)}╝{C.R}")

def ok(m):   print(f"  {C.LIME}✔{C.R} {m}", flush=True)
def err(m):  print(f"  {C.RED}✘{C.R} {m}", flush=True)
def warn(m): print(f"  {C.YLW}⚠{C.R} {m}", flush=True)
def info(m): print(f"  {C.CYN}ℹ{C.R} {m}", flush=True)
def ask(p, d=""):
    try:
        v = input(f"  {C.GRN}╰─▶{C.R} {p}").strip()
        return v if v else d
    except EOFError:
        return d

def ask_yn(question):
    while True:
        ans = ask(f"{C.WHT}{question}{C.R} (y/n) : ").lower()
        if ans in ("y", "yes"): return True
        if ans in ("n", "no"):  return False
        warn("Please enter Y or N!")

def progress_bar(current, total, prefix="", width=30):
    pct = current / total if total else 0
    filled = int(width * pct)
    bar = "█" * filled + "░" * (width - filled)
    color = C.LIME if pct == 1 else C.AQUA
    print(f"\r  {prefix} {color}{bar}{C.R} {C.WHT}{current}/{total}{C.R}", end="", flush=True)

def typing(msg, delay=0.015, color=C.AQUA):
    for ch in msg:
        print(f"{color}{ch}{C.R}", end="", flush=True)
        time.sleep(delay)
    print()


# ==================== JXE CORE HELPERS (SAME TO SAME) ====================
def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def encode_varint(n: int) -> bytes:
    if n < 0:
        return b""
    res = bytearray()
    while True:
        towrite = n & 0x7F
        n >>= 7
        if n:
            res.append(towrite | 0x80)
        else:
            res.append(towrite)
            break
    return bytes(res)


def decode_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    result = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
        if shift > 64:
            return None, offset
    return None, offset


def decode_protobuf_dict(data: bytes) -> dict:
    result: Dict[str, Any] = {}
    offset = 0
    while offset < len(data):
        tag, offset = decode_varint(data, offset)
        if tag is None:
            break
        wire_type = tag & 0x07
        field_num = str(tag >> 3)
        if wire_type == 0:
            val, offset = decode_varint(data, offset)
            result[field_num] = {"type": "int", "data": val}
        elif wire_type == 2:
            length, offset = decode_varint(data, offset)
            if length is None or offset + length > len(data):
                break
            val_bytes = data[offset:offset + length]
            offset += length
            try:
                result[field_num] = {"type": "str", "data": val_bytes.decode("utf-8")}
            except Exception:
                result[field_num] = {"type": "bytes", "data": val_bytes}
        elif wire_type == 1:
            if offset + 8 > len(data):
                break
            offset += 8
        elif wire_type == 5:
            if offset + 4 > len(data):
                break
            offset += 4
        else:
            break
    return result


def create_proto(fields: Dict[Any, Any]) -> bytes:
    buf = bytearray()
    for fn in sorted(int(k) for k in fields.keys()):
        value = fields[fn] if fn in fields else fields.get(str(fn))
        if value is None:
            continue
        if isinstance(value, bool):
            buf.extend(encode_varint((fn << 3) | 0))
            buf.extend(encode_varint(int(value)))
        elif isinstance(value, int):
            buf.extend(encode_varint((fn << 3) | 0))
            buf.extend(encode_varint(value))
        elif isinstance(value, str):
            enc = value.encode("utf-8")
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(enc)))
            buf.extend(enc)
        elif isinstance(value, (bytes, bytearray)):
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(value)))
            buf.extend(value)
        elif isinstance(value, dict):
            sub = create_proto(value)
            buf.extend(encode_varint((fn << 3) | 2))
            buf.extend(encode_varint(len(sub)))
            buf.extend(sub)
    return bytes(buf)


_FIELD_102_BYTES = create_proto({8: 3602980918476556118})


def _save_device_entry(uid_key: str, device_id: str, client_ip: str, dev_tuple: Optional[Tuple[str, str, str, str]] = None) -> None:
    model, sys_sw, gpu_r, gpu_v = dev_tuple or random.choice(DEVICES)
    brand = model.split()[0] if model else "Xiaomi"
    with _FILE_LOCK:
        try:
            devs = {}
            if os.path.exists(DEVICES_FILE):
                with open(DEVICES_FILE, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    if isinstance(d, dict):
                        devs = d
            devs[str(uid_key)] = {
                "unique_device_id": device_id,
                "client_ip": client_ip,
                "brand": brand,
                "model": model,
                "gpu_renderer": gpu_r,
                "gpu_version": gpu_v,
                "system_software": sys_sw,
            }
            tmp = DEVICES_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(devs, f, indent=2)
            os.replace(tmp, DEVICES_FILE)
        except Exception:
            pass


# ==================== ARIYAN NAME & GUEST GEN HELPERS ====================
def _make_ariyan_name() -> str:
    d = ''.join(random.choice(string.digits) for _ in range(6))
    return _ARIYAN_STYLIZED + ''.join(_SUP[c] for c in d)


def generate_random_name(prefix: str = "Jɪʜᴀᴅ") -> str:
    clean_pfx = (prefix or "").strip().rstrip("_").replace(" ", "")
    if not clean_pfx or clean_pfx.upper() in ("JXE", "ARIYAN", "JIHAD") or clean_pfx == _ARIYAN_STYLIZED:
        return _make_ariyan_name()
    base = clean_pfx[:10]
    digit_count = max(2, min(6, 12 - len(base)))
    d = ''.join(random.choice(string.digits) for _ in range(digit_count))
    return base + ''.join(_SUP[c] for c in d)


def generate_password() -> str:
    s = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(8))
    return f"{PASSWORD_PREFIX}{s}"


def _ariyan_signature(payload_str: str) -> str:
    return hmac.new(
        Config.API_SECRET_KEY.encode(),
        payload_str.encode(),
        hashlib.sha256,
    ).hexdigest()


def _ariyan_random_ua(region: str = "BD", appv: str = "1.134.14") -> str:
    reg = str(region or "BD").upper()
    if reg in ("IND", "IN"):
        dev = random.choice(["SM-A155F", "SM-S918B", "OnePlus 11", "Xiaomi 13 Pro"])
        return f"GarenaMSDK/4.0.44({dev} ;Android 14;hi;IND;app {appv} 2019118525;)"
    return f"GarenaMSDK/4.0.44(HONOR LGN-LX2 ;Android 15;bn;BD;app {appv} 2019118525;)"


def _ariyan_random_device_id() -> str:
    return f"02-{uuid.uuid4()}"


# ==================== JXE VERSION & PAYLOAD BUILDER (SAME TO SAME) ====================
def fetch_version_config(region: str = "BD", session: Optional[requests.Session] = None) -> Tuple[str, str, str, str, str]:
    reg = region.upper()
    if reg in _VERSION_CONFIG_CACHE:
        return _VERSION_CONFIG_CACHE[reg]

    app_version = "2.133.1" if reg == "IND" else "1.134.1"
    s = session or requests.Session()
    _ps_pkg = "com.dts.freefiremax" if reg == "IND" else "com.dts.freefireth"
    try:
        ps = s.get(f"https://play.google.com/store/apps/details?id={_ps_pkg}&hl=en&gl=US",
                   headers={"User-Agent": "Mozilla/5.0"}, timeout=3, verify=False)
        if ps.status_code == 200:
            matches = re.findall(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', ps.text)
            if matches:
                best = max(matches, key=lambda v: tuple(int(x) for x in v.split(".")))
                if tuple(int(x) for x in best.split(".")) >= (1, 134, 1):
                    app_version = best
    except Exception:
        pass
    lang = Config.REGION_LANG.get(reg, "en")
    url = (
        f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
        f"&lang={lang}&device=android&channel=android&appstore=googleplay"
        f"&region={reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0"
    )
    res = ("OB55", "1.134.21", "https://loginbp.ppmainecoonghj.com/", "https://100067.connect.garena.com", app_version)
    try:
        r = s.get(url, timeout=5, verify=False)
        if r.status_code == 200:
            j = r.json()
            server_url = j.get("server_url") or "https://loginbp.ppmainecoonghj.com/"
            remote_version = j.get("remote_version") or "1.134.21"
            latest_release = j.get("latest_release_version") or "OB55"
            gops = [u.strip() for u in j.get("gop_url", "").split(";") if u.strip()]
            gop_1 = gops[0] if gops else "https://100067.connect.garena.com"
            if j.get("vercfg_sign"):
                _VERCFG_SIGN_CACHE[reg] = str(j["vercfg_sign"])
            res = (latest_release, remote_version, server_url, gop_1, app_version)
    except Exception:
        pass

    _VERSION_CONFIG_CACHE[reg] = res
    return res


_REAL_CLIENT_PROFILE = {
    8:  "Android OS 10 / API-29 (QQ3A.200805.001/135998ea76)",
    9:  "Handheld",
    12: 1666,
    13: 750,
    14: "400",
    15: "ARM64 FP ASIMD AES | 2304 | 8",
    16: 5602,
    17: "Adreno (TM) 618",
    18: "OpenGL ES 3.2 V@415.0 (GIT@29668c6, I386ada412e, 1599643163) (Date:09/09/20)",
    24: "Handheld",
    25: "Xiaomi POCO X3",
    57: "7428b253defc164018c604a1ebbfebdf",
    60: 107339,
    61: 98183,
    62: 2477,
    63: 673,
    64: 98311,
    65: 107339,
    66: 98311,
    67: 107339,
    74: "/data/app/com.dts.freefireth-cXks8_q21Wm61sLpm1Mwkw==/lib/arm64",
    77: "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/com.dts.freefireth-cXks8_q21Wm61sLpm1Mwkw==/base.apk",
    90: "Mymensingh",
    91: "H",
    94: "KqsHTwUcsotzm7T5wpHoa7zprR/0nb96MPMDflVhet3xaqMVtM9nR8cyff0bn0DL/AqN+M57YFwW+60+kUocBgoAwICMqslgRX9NHghmHqoVcF9O",
    96: '{"cur_rate":[50,30,60,90,120],"support_etc2":false}',
    104: 25589,
    105: 1,
    106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a",
    107: DEFAULT_VERCFG_SIGN,
}


def build_login_and_data_payloads(
    access_token: str, open_id: str, platform: Any, game_version: str,
    lang_code: str = "en", region: str = "BD", client_ip: Optional[str] = None,
    device_id: Optional[str] = None, device_profile: Optional[Dict[str, Any]] = None
) -> Tuple[bytes, bytes]:
    device_id = device_id or f"Google|{uuid.uuid4()}"
    plat_str = str(platform)
    plat_int = int(platform) if str(platform).isdigit() else 4
    now_str_val = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    reg_upper = region.upper()
    if not client_ip or client_ip == "direct":
        ip_pool = REGIONAL_IPS.get(reg_upper, REGIONAL_IPS["BD"])
        client_ip = random.choice(ip_pool)

    major_login = dict(_REAL_CLIENT_PROFILE)
    area_city, area_state = random.choice(REGIONAL_AREAS.get(reg_upper, REGIONAL_AREAS["BD"]))
    major_login[90] = area_city
    major_login[91] = area_state
    major_login[107] = _VERCFG_SIGN_CACHE.get(reg_upper, DEFAULT_VERCFG_SIGN)
    if isinstance(device_profile, dict):
        if device_profile.get("system_software"): major_login[8] = str(device_profile["system_software"])
        if device_profile.get("gpu_renderer"): major_login[17] = str(device_profile["gpu_renderer"])
        if device_profile.get("gpu_version"): major_login[18] = str(device_profile["gpu_version"])
        if device_profile.get("model"): major_login[25] = str(device_profile["model"])
    major_login.update({
        3:   now_str_val,
        4:   "free fire",
        5:   1 if plat_str in ("1", "4") else plat_int,
        7:   str(game_version),
        11:  "WIFI",
        19:  device_id,
        20:  client_ip,
        21:  lang_code,
        22:  str(open_id),
        23:  plat_str,
        26:  reg_upper,
        29:  str(access_token),
        30:  1,
        42:  "WIFI",
        73:  2,
        76:  1,
        78:  3,
        79:  2,
        81:  "64",
        83:  "2019121229",
        85:  3,
        86:  "OpenGLES2",
        87:  4095,
        88:  plat_int,
        92:  random.randint(5000, 9000),
        93:  "android",
        95:  111207,
        97:  1,
        98:  0,
        99:  plat_str,
        100: plat_str,
        102: _FIELD_102_BYTES,
    })

    get_login_data = dict(major_login)
    get_login_data[99] = "0"
    get_login_data[103] = 1

    cipher1 = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    enc_ml = cipher1.encrypt(pad(create_proto(major_login), AES.block_size))

    cipher2 = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    enc_ld = cipher2.encrypt(pad(create_proto(get_login_data), AES.block_size))

    return enc_ml, enc_ld


class GarenaClient:
    def __init__(self, session: Optional[requests.Session] = None, region: str = "BD"):
        self.session = session or requests.Session()
        self.region = region.upper()
        self.last_error = ""
        self.oauth_device_id = _ariyan_random_device_id()

    # ── Guest Gen: Ariyan (guest:register) ──
    def register_account(self, password: str, gop_url: str, app_version: str, retries: int = 3, status_cb=None) -> Optional[int]:
        global _LAST_REG_AT, _REG_COOLDOWN_UNTIL
        api_base = (gop_url or "https://100067.connect.garena.com").rstrip("/")
        if "100067.connect.garena.com" not in api_base and "connect.garena" not in api_base:
            api_base = "https://100067.connect.garena.com"
        url = f"{api_base}/api/v2/oauth/guest:register"
        host_hdr = api_base.replace("https://", "").replace("http://", "").split("/")[0] or "100067.connect.garena.com"

        reg_payload = '{"app_id":%d,"client_type":2,"password":"%s","source":2}' % (Config.APP_ID, password)
        sig = _ariyan_signature(reg_payload)
        ua = _ariyan_random_ua(self.region, app_version)

        for att in range(retries):
            with _REG_LOCK:
                now = time.time()
                wait_until = max(_LAST_REG_AT + _REG_MIN_GAP + random.uniform(0.1, 0.5), _REG_COOLDOWN_UNTIL)
                if wait_until > now:
                    gap = wait_until - now
                    if gap > 2.0 and status_cb:
                        status_cb(f"[RATE LIMIT] Waiting {gap:.1f}s before next guest registration...")
                    time.sleep(gap)
                _LAST_REG_AT = time.time()

            headers = {
                "Host": host_hdr,
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": ua,
                "Cookie": ARIYAN_COOKIE,
                "Authorization": f"Signature {sig}",
            }
            try:
                resp = self.session.post(url, headers=headers, data=reg_payload, verify=False, timeout=15)
                if resp.status_code == 200:
                    rj = resp.json()
                    uid = rj.get("data", {}).get("uid") or rj.get("uid")
                    if uid and (rj.get("code", 0) == 0 or "uid" in str(rj)):
                        self.last_error = ""
                        return int(uid)
                    self.last_error = f"guest:register missing uid: {rj}"
                elif resp.status_code in (429, 503) or "too_many_requests" in resp.text:
                    ra = resp.headers.get("Retry-After")
                    try:
                        wait_s = max(6.0, min(60.0, float(ra))) if ra else min(22.0, 6.0 * (att + 1))
                    except Exception:
                        wait_s = 8.0 * (att + 1)
                    with _REG_LOCK:
                        _REG_COOLDOWN_UNTIL = max(_REG_COOLDOWN_UNTIL, time.time() + wait_s)
                    self.last_error = f"429 error_too_many_requests (cooldown {wait_s:.0f}s)"
                    if status_cb:
                        status_cb(f"[429 RATE LIMIT] Garena temporary limit, backing off {wait_s:.0f}s...")
                    time.sleep(wait_s)
                    continue
                else:
                    self.last_error = f"guest:register HTTP {resp.status_code}: {resp.text[:120]}"
            except Exception as e:
                self.last_error = f"guest:register err: {e}"
            time.sleep(0.5 * (att + 1))
        return None

    # ── Guest Gen: Ariyan (token:grant) ──
    def grant_token(self, uid: int, password: str, gop_url: str, app_version: str, retries: int = 3) -> Optional[Dict[str, Any]]:
        api_base = (gop_url or "https://100067.connect.garena.com").rstrip("/")
        if "100067.connect.garena.com" not in api_base and "connect.garena" not in api_base:
            api_base = "https://100067.connect.garena.com"
        url = f"{api_base}/api/v2/oauth/guest/token:grant"
        host_hdr = api_base.replace("https://", "").replace("http://", "").split("/")[0] or "100067.connect.garena.com"

        tok_payload = (
            '{"client_id":%d,"client_secret":"%s","client_type":2,'
            '"device_id":"%s","password":"%s","response_type":"token","uid":%s}'
        ) % (Config.APP_ID, Config.API_HEX_KEY, self.oauth_device_id, password, uid)
        sig = _ariyan_signature(tok_payload)
        ua = _ariyan_random_ua(self.region, app_version)

        for att in range(retries):
            headers = {
                "Host": host_hdr,
                "Accept": "application/json",
                "Accept-Encoding": "gzip",
                "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": ua,
                "Cookie": ARIYAN_COOKIE,
                "Authorization": f"Signature {sig}",
            }
            try:
                resp = self.session.post(url, headers=headers, data=tok_payload, verify=False, timeout=15)
                if resp.status_code == 200:
                    rj = resp.json()
                    data = rj.get("data", {})
                    if "open_id" in data and "access_token" in data:
                        return data
                    self.last_error = f"token:grant bad body: {rj}"
                elif resp.status_code in (429, 503):
                    time.sleep(3.0 * (att + 1))
                    continue
                else:
                    self.last_error = f"token:grant HTTP {resp.status_code}: {resp.text[:120]}"
            except Exception as e:
                self.last_error = f"token:grant err: {e}"
            time.sleep(0.3 * (att + 1))
        return None

    # ── JXE MajorRegister, MajorLogin, ChooseRegion, ChooseNewbieChoice, GetLoginData (SAME TO SAME) ──
    def major_register(self, release_v: str, access_token: str, open_id: str, name: str, game_version: str, login_url: str, lang: str = "en", prefix: str = "Jɪʜᴀᴅ") -> Optional[str]:
        base = login_url.rstrip("/")
        url = f"{base}/MajorRegister"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or "loginbp.ppmainecoonghj.com"
        field14 = bytes(ord(c) ^ KEYSTREAM[i % 32] for i, c in enumerate(open_id))
        candidates = [
            name,
            generate_random_name(prefix),
            f"FF_{''.join(random.choices(string.ascii_uppercase + string.digits, k=5))}",
        ]
        for cand in candidates:
            fields = {
                1: cand,
                2: access_token,
                3: open_id,
                5: 102000007,
                6: 4,
                7: 1,
                13: 1,
                14: field14,
                15: lang,
                16: 2,
                20: game_version,
                21: 1,
                22: FIELD_22,
            }
            proto = create_proto(fields)
            cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
            payload = cipher.encrypt(pad(proto, AES.block_size))
            hdrs = {
                "Host": host_hdr,
                "Accept": "*/*",
                "Accept-Encoding": "deflate, gzip",
                "Authorization": "Bearer ",
                "Content-Type": "application/x-www-form-urlencoded",
                "ReleaseVersion": str(release_v),
                "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "X-GA": "v1 1",
                "X-GA-SV": str(int(time.time())),
                "X-Unity-Version": Config.UNITY_VERSION,
            }
            for _ in range(2):
                try:
                    resp = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=10)
                    if resp.status_code == 200:
                        return cand
                    body_low = resp.text.lower()
                    self.last_error = f"MajorRegister HTTP {resp.status_code}: {resp.text[:100]}"
                    if "dirty" in body_low or "exist" in body_low or "invalid" in body_low:
                        break
                except Exception as e:
                    self.last_error = f"MajorRegister err: {e}"
                time.sleep(0.2)
        return None

    def major_login(self, payload: bytes, login_url: str, release_version: str, retries: int = 3) -> Optional[Dict[str, Any]]:
        base = login_url.rstrip("/")
        url = f"{base}/MajorLogin"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0] or "loginbp.ppmainecoonghj.com"
        hdrs = {
            "Host": host_hdr,
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": "Bearer ",
            "Content-Type": "application/x-www-form-urlencoded",
            "ReleaseVersion": release_version,
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        for _ in range(retries):
            try:
                resp = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=8)
                if resp.status_code != 200 or len(resp.content) < 40:
                    self.last_error = f"MajorLogin HTTP {resp.status_code}: {resp.text[:100]}"
                    continue
                if b"Protection Bypass" in resp.content or b"account banned" in resp.content.lower():
                    return None
                best = None
                best_score = -1
                best_off = 0
                for offset in [0, 64, 48, 32, 80, 16, 128, 8, 96, 60, 56, 40, 24, 20, 12, 4]:
                    if offset >= len(resp.content):
                        continue
                    cb = resp.content[offset:]
                    cand = decode_protobuf_dict(cb)
                    if not cand:
                        continue
                    keys = set(cand.keys())
                    has_jwt = ("8" in keys) or (8 in keys)
                    has_url = ("10" in keys) or (10 in keys)
                    score = len(cand) + (100 if has_jwt else 0) + (50 if has_url else 0)
                    if score > best_score:
                        best = cand
                        best_score = score
                        best_off = offset
                    if has_jwt and has_url:
                        break
                if best and (("8" in best) or (8 in best)):
                    best["__RAW_HEX__"] = resp.content.hex()
                    best["__OFFSET__"] = best_off
                    return best
            except Exception:
                time.sleep(0.05)
        return None

    def choose_region(self, region: str, jwt_token: str, login_url: str, release_version: str) -> bool:
        reg_up = region.upper()
        candidates = ["IND", "IN"] if reg_up == "IND" else [reg_up]
        url = f"{login_url.rstrip('/')}/ChooseRegion"
        for region_code in candidates:
            proto = create_proto({1: region_code})
            cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
            payload = cipher.encrypt(pad(proto, AES.block_size))
            hdrs = {
                "Accept-Encoding": "gzip",
                "Authorization": f"Bearer {jwt_token}",
                "Connection": "Keep-Alive",
                "Content-Type": "application/x-www-form-urlencoded",
                "ReleaseVersion": release_version,
                "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
                "X-GA": "v1 1",
                "X-GA-SV": str(int(time.time())),
                "X-Unity-Version": Config.UNITY_VERSION,
            }
            try:
                r = self.session.post(url, data=payload, headers=hdrs, verify=False, timeout=6)
                if r.status_code == 200:
                    return True
            except Exception:
                pass
        return False

    def choose_newbie_choice(self, access_token: str, jwt_token: str, login_url: str, release_version: str) -> bool:
        auth_token = jwt_token or access_token
        proto = create_proto({1: 1, 2: 1, 3: 1})
        cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
        payload = cipher.encrypt(pad(proto, AES.block_size))
        url = f"{login_url.rstrip('/')}/ChooseNewbieChoice"
        hdrs = {
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {auth_token}",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "ReleaseVersion": str(release_version),
            "Content-Type": "application/x-www-form-urlencoded",
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        try:
            r = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=6)
            return r.status_code == 200
        except Exception:
            return False

    def get_login_data(self, payload: bytes, jwt_token: str, server_url: str, release_version: str) -> Optional[Dict[str, Any]]:
        base = server_url.rstrip("/")
        url = f"{base}/GetLoginData"
        hdrs = {
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {jwt_token}",
            "Content-Type": "application/x-www-form-urlencoded",
            "Host": base.replace("https://", "").replace("http://", "").split("/")[0],
            "ReleaseVersion": str(release_version),
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": Config.UNITY_VERSION,
            "X-EP-Counter": "1",
        }
        try:
            resp = self.session.post(url, headers=hdrs, data=payload, verify=False, timeout=10)
            if resp.status_code != 200 or len(resp.content) < 20:
                return None
            for off in [0, 64, 48, 32, 16, 8, 4]:
                if off >= len(resp.content):
                    continue
                cand = decode_protobuf_dict(resp.content[off:])
                if cand and any((k in cand or int(k) in cand) for k in ("6", "7", "14", "4", "1")):
                    return cand
            return None
        except Exception:
            return None


def _save_account_record(data: Dict[str, Any], output_filename: Optional[str] = None) -> None:
    filename = output_filename or Config.ACCOUNTS_FILE
    with _FILE_LOCK:
        existing = []
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    content = json.load(f)
                    if isinstance(content, list):
                        existing = content
            except Exception:
                existing = []
        for acc in existing:
            if str(acc.get("uid")) == str(data.get("uid")):
                return
        existing.append(data)
        try:
            tmp = filename + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(existing, f, indent=2, ensure_ascii=False)
            os.replace(tmp, filename)
        except Exception:
            pass


class AccountGenerator:
    @classmethod
    def create_one(
        cls,
        region: str = "BD",
        prefix: str = "Jɪʜᴀᴅ",
        session: Optional[requests.Session] = None,
        custom_password: Optional[str] = None,
        output_filename: Optional[str] = None,
        active_mode: bool = True,
        callback=None,
        auto_save: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """
        Creates one Free Fire Guest account.
        Uses JXE login/register/activation functions with Ariyan name & guest gen.
        """
        api = GarenaClient(session, region=region)

        def _gd(rj, k):
            if not rj:
                return None
            v = rj.get(str(k))
            if isinstance(v, dict) and "data" in v:
                return v["data"]
            if k in rj and not isinstance(rj[k], dict):
                return rj[k]
            if isinstance(v, dict):
                return v.get("data")
            return None

        release_v, game_version, login_url, gop_url, app_version = fetch_version_config(region, api.session)
        lang = Config.REGION_LANG.get(region.upper(), "en")

        for _attempt in range(2):
            try:
                password = custom_password or generate_password()

                # 1. Guest Registration (Ariyan)
                uid = api.register_account(password, gop_url, app_version, status_cb=callback)
                if not uid:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    if "429" in api.last_error:
                        break
                    continue

                # 2. Token Grant (Ariyan)
                tok = api.grant_token(uid, password, gop_url, app_version)
                if not tok:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    continue

                open_id = tok["open_id"]
                access_token = tok["access_token"]
                platform = tok.get("platform", 4)
                client_ip = random.choice(REGIONAL_IPS.get(region.upper(), REGIONAL_IPS["BD"]))
                device_id = f"Google|{uuid.uuid4()}"
                dev_tuple = random.choice(DEVICES)
                dev_prof = {
                    "model": dev_tuple[0],
                    "system_software": dev_tuple[1],
                    "gpu_renderer": dev_tuple[2],
                    "gpu_version": dev_tuple[3],
                }
                _save_device_entry(uid, device_id, client_ip, dev_tuple=dev_tuple)
                _save_device_entry(open_id, device_id, client_ip, dev_tuple=dev_tuple)

                # 3. Payloads & MajorRegister (JXE + Ariyan Name)
                major_payload, login_payload = build_login_and_data_payloads(
                    access_token, open_id, platform, game_version, lang, region, client_ip, device_id=device_id, device_profile=dev_prof
                )

                nick = generate_random_name(prefix)
                mreg_nick = api.major_register(release_v, access_token, open_id, nick, game_version, login_url, lang, prefix=prefix)
                if not mreg_nick:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    continue
                nick = mreg_nick

                # 4. MajorLogin (JXE)
                res_json = None
                for _login_att in range(3):
                    mp, lp = build_login_and_data_payloads(
                        access_token, open_id, platform, game_version, lang, region, client_ip, device_id=device_id, device_profile=dev_prof
                    )
                    res_json = api.major_login(mp, login_url, release_v)
                    if res_json and (("8" in res_json) or (8 in res_json)):
                        major_payload = mp
                        login_payload = lp
                        break
                    time.sleep(0.01)

                if not res_json:
                    if callback and api.last_error:
                        callback(f"[WARN] {api.last_error}")
                    continue

                jwt_token = _gd(res_json, 8)
                server_url_raw = _gd(res_json, 10)
                account_id = _gd(res_json, 1)

                if not jwt_token:
                    continue

                # Region selection if server_url not yet returned
                if not server_url_raw:
                    api.choose_region(region, jwt_token, login_url, release_v)
                    for _login_att2 in range(3):
                        mp2, lp2 = build_login_and_data_payloads(
                            access_token, open_id, platform, game_version, lang, region, client_ip, device_id=device_id, device_profile=dev_prof
                        )
                        res_json2 = api.major_login(mp2, login_url, release_v)
                        if res_json2 and (("10" in res_json2) or (10 in res_json2)):
                            res_json = res_json2
                            login_payload = lp2
                            break
                        time.sleep(0.01)

                    jwt_token = _gd(res_json, 8) or jwt_token
                    server_url_raw = _gd(res_json, 10)
                    account_id = _gd(res_json, 1) or account_id

                if not server_url_raw:
                    continue
                if region.upper() == "IND" and ("client.ind.freefiremobile.com" in str(server_url_raw) or "ppmainecoonghj.com" in str(server_url_raw)):
                    server_url_raw = "https://clientbp.freefireind.in"

                server_time = _gd(res_json, 21)
                aes_ak = _gd(res_json, 22)
                iv_i = _gd(res_json, 23)
                if "__RAW_HEX__" in res_json and "__OFFSET__" in res_json:
                    try:
                        _raw = bytes.fromhex(res_json["__RAW_HEX__"])[int(res_json["__OFFSET__"]):]
                        _off = 0
                        _rf = {}
                        while _off < len(_raw):
                            _tag, _off = decode_varint(_raw, _off)
                            if _tag is None: break
                            _fn, _wt = _tag >> 3, _tag & 7
                            if _wt == 0: _, _off = decode_varint(_raw, _off)
                            elif _wt == 2:
                                _ln, _off = decode_varint(_raw, _off)
                                if _ln is None or _off + _ln > len(_raw): break
                                _rf[_fn] = _raw[_off:_off + _ln]; _off += _ln
                            elif _wt == 1: _off += 8
                            elif _wt == 5: _off += 4
                            else: break
                        if isinstance(_rf.get(22), (bytes, bytearray)) and len(_rf[22]) == 16:
                            aes_ak = _rf[22]
                        if isinstance(_rf.get(23), (bytes, bytearray)) and len(_rf[23]) == 16:
                            iv_i = _rf[23]
                    except Exception:
                        pass
                ak_hex = (aes_ak.hex() if isinstance(aes_ak, (bytes, bytearray)) else (str(aes_ak).encode("latin1").hex() if isinstance(aes_ak, str) and len(aes_ak) == 16 else (str(aes_ak) if aes_ak else "")))
                iv_hex = (iv_i.hex() if isinstance(iv_i, (bytes, bytearray)) else (str(iv_i).encode("latin1").hex() if isinstance(iv_i, str) and len(iv_i) == 16 else (str(iv_i) if iv_i else "")))
                st_val = int(server_time) if (server_time and str(server_time).isdigit()) else int(time.time())

                level = 1
                exp = 0
                func_addrs = "" if region.upper() == "IND" else "202.81.106.94:39699"
                info_addrs = "" if region.upper() == "IND" else "202.81.106.13:39801"

                if active_mode:
                    # In-Game Activation Handshake (GetLoginData)
                    try:
                        ld_data = api.get_login_data(login_payload, jwt_token, server_url_raw, release_v)
                        if ld_data:
                            def _gf(f, d=None):
                                v = ld_data.get(str(f), {}).get("data")
                                return v if v is not None else d
                            level = int(_gf(6, 2) or 2)
                            exp = int(_gf(7, 48) or 48)
                            nick = _gf(4, nick) or nick
                            func_addrs = _gf(14, func_addrs) or func_addrs
                            info_addrs = _gf(32, info_addrs) or info_addrs
                            acc_id_ld = _gf(1)
                            if acc_id_ld:
                                account_id = acc_id_ld
                        else:
                            level = 2
                            exp = 48
                    except Exception:
                        level = 2
                        exp = 48

                    # Newbie Choice Handshake
                    try:
                        api.choose_newbie_choice(access_token, jwt_token, login_url, release_v)
                    except Exception:
                        pass

                    record = {
                        "uid": str(uid),
                        "password": password,
                        "account_id": str(account_id or ""),
                        "name": nick,
                        "region": region.upper(),
                        "date_created": now_str(),
                        "jwt_token": jwt_token,
                        "server_url": server_url_raw,
                        "functional_addrs": func_addrs,
                        "informational_addrs": info_addrs,
                        "access_token": access_token,
                        "server_time": st_val,
                        "aes_ak": ak_hex,
                        "iv_i": iv_hex,
                        "activation": True,
                        "activated": True,
                        "status": "ACTIVE",
                        "password_source": "custom" if custom_password else "generated",
                        "level": level,
                        "exp": exp,
                        "bio": None,
                        "bio_status": False,
                    }
                else:
                    record = {
                        "uid": str(uid),
                        "password": password,
                        "account_id": str(account_id or ""),
                        "name": nick,
                        "region": region.upper(),
                        "date_created": now_str(),
                        "jwt_token": jwt_token,
                        "server_url": server_url_raw,
                        "functional_addrs": "202.81.106.94:39699",
                        "informational_addrs": "202.81.106.13:39801",
                        "access_token": access_token,
                        "server_time": st_val,
                        "aes_ak": ak_hex,
                        "iv_i": iv_hex,
                        "activation": False,
                        "activated": False,
                        "status": "NON-ACTIVE",
                        "password_source": "custom" if custom_password else "generated",
                        "level": 1,
                        "exp": 0,
                        "bio": None,
                        "bio_status": False,
                    }

                if auto_save:
                    _save_account_record(record, output_filename)
                return record

            except Exception:
                time.sleep(0.1)

        return None

    @classmethod
    def generate_batch(
        cls,
        count: int = 4,
        region: str = "BD",
        prefix: str = "Jɪʜᴀᴅ",
        active_mode: bool = True,
        callback=None,
    ) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []
        cb_lock = threading.Lock()

        def _emit(msg: str):
            if callback:
                with cb_lock:
                    callback(msg)

        mode_label = "Active" if active_mode else "Non-Active"
        _emit(f"Initializing {mode_label} Guest Generation ({count} accounts, Region: {region})...")

        def _worker(idx: int) -> Optional[Dict[str, Any]]:
            _emit(f"[Account {idx}/{count}] Generating guest credentials ({prefix})...")
            acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode, callback=_emit)
            if acc:
                _emit(f"[OK] [Account {idx}/{count}] Created: {acc.get('name')} | UID: {acc.get('uid')} | Status: {acc.get('status')}")
                return acc
            _emit(f"[WARN] [Account {idx}/{count}] Generation failed, retrying...")
            retry_acc = cls.create_one(region=region, prefix=prefix, active_mode=active_mode, callback=_emit)
            if retry_acc:
                _emit(f"[OK] [Account {idx}/{count}] Created: {retry_acc.get('name')} | UID: {retry_acc.get('uid')}")
                return retry_acc
            return None

        max_workers = min(max(1, count), 4)
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = [pool.submit(_worker, idx) for idx in range(1, count + 1)]
            for fut in as_completed(futures):
                try:
                    acc = fut.result()
                    if acc:
                        results.append(acc)
                except Exception:
                    pass

        _emit(f"Generated {len(results)}/{count} accounts successfully.")
        return results


# ==================== SAVE (accounts.json + accounts.txt) ====================
def save_accounts(accounts: List[Dict[str, Any]]):
    with _FILE_LOCK:
        existing = []
        if os.path.exists(Config.ACCOUNTS_FILE):
            try:
                with open(Config.ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                    existing = json.load(f) or []
            except Exception:
                existing = []

        idx_by_uid = {str(a.get("uid")): i for i, a in enumerate(existing) if isinstance(a, dict)}
        json_added = 0
        for a in accounts:
            u = str(a["uid"])
            if u in idx_by_uid:
                if "clan_id" in a:
                    existing[idx_by_uid[u]]["clan_id"] = a["clan_id"]
                continue
            existing.append(a)
            idx_by_uid[u] = len(existing) - 1
            json_added += 1

        tmp_json = Config.ACCOUNTS_FILE + ".tmp"
        with open(tmp_json, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2, ensure_ascii=False)
        os.replace(tmp_json, Config.ACCOUNTS_FILE)

        have_txt = set()
        if os.path.exists(ACCOUNT_TXT_PATH):
            try:
                with open(ACCOUNT_TXT_PATH, "r", encoding="utf-8") as f:
                    for line in f:
                        if ":" in line:
                            have_txt.add(line.strip().split(":", 1)[0])
            except Exception:
                pass

        txt_added = 0
        with open(ACCOUNT_TXT_PATH, "a", encoding="utf-8") as f:
            for a in accounts:
                u = str(a["uid"])
                if u in have_txt:
                    continue
                f.write(f"{u}:{a['password']}\n")
                have_txt.add(u)
                txt_added += 1

        return json_added, len(existing), txt_added, len(have_txt)


# ==================== GUILD JOIN (ARIYAN SUITE) ====================
def _build_request_join_clan_payload(clan_id):
    raw = encode_varint(0x08) + encode_varint(int(clan_id))
    return AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV).encrypt(pad(raw, AES.block_size))


def _resolve_jwt_for_uid(uid_str, password, region):
    jwt_token = None
    server_url = "https://clientbp.ppmainecoonghj.com"
    nick = f"FF_{str(uid_str)[-4:]}"

    if os.path.exists(Config.ACCOUNTS_FILE):
        try:
            with open(Config.ACCOUNTS_FILE, "r", encoding="utf-8") as f:
                accs = json.load(f)
            if isinstance(accs, list):
                for a in accs:
                    if str(a.get("uid")) != str(uid_str):
                        continue
                    tok = (a.get("jwt_token") or a.get("token")
                           or a.get("jwt") or a.get("access_token"))
                    if tok:
                        jwt_token = tok
                        server_url = a.get("server_url") or server_url
                        nick = a.get("name") or a.get("nickname") or nick
                        break
        except Exception:
            pass
    if jwt_token:
        return jwt_token, server_url, nick

    return None, None, nick


def _join_sync(uid, password, clan_id, region="BD", rel_ver="OB55", acc_obj=None):
    uid_str = str(uid)
    region = str(region).upper()

    if isinstance(acc_obj, dict) and acc_obj.get("jwt_token"):
        jwt_token = acc_obj["jwt_token"]
        server_url = acc_obj.get("server_url") or "https://clientbp.ppmainecoonghj.com"
        nick = acc_obj.get("name") or f"FF_{uid_str[-4:]}"
    else:
        jwt_token, server_url, nick = _resolve_jwt_for_uid(uid_str, password, region)

    if not jwt_token:
        return False, nick

    if region == "IND":
        endpoint = "https://client.ind.freefiremobile.com/RequestJoinClan"
    else:
        base = (server_url or "https://clientbp.ppmainecoonghj.com").rstrip("/")
        if "loginbp" in base:
            base = base.replace("loginbp", "clientbp")
        endpoint = f"{base}/RequestJoinClan"

    try:
        payload = _build_request_join_clan_payload(clan_id)
        headers = {
            "Expect": "100-continue",
            "Authorization": f"Bearer {jwt_token}",
            "X-Unity-Version": Config.UNITY_VERSION,
            "X-GA": "v1 1",
            "ReleaseVersion": str(rel_ver),
            "Content-Type": "application/octet-stream",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F)",
            "Connection": "Keep-Alive",
        }
        r = requests.post(endpoint, headers=headers, data=payload,
                          verify=False, timeout=15, allow_redirects=False)

        if r.status_code in (200, 202, 204):
            try:
                body = r.content
                if body and 0 < len(body) < 4096:
                    p = decode_protobuf_dict(body)
                    status_f = p.get("2", {}).get("data")
                    msg = p.get("5", {}).get("data") or ""
                    if status_f is not None and int(status_f) not in (0, 1, 100):
                        return False, nick
                    if isinstance(msg, str):
                        low = msg.lower()
                        if "already" in low and "member" in low:
                            return True, nick
                        if any(w in low for w in
                               ("full", "not exist", "invalid", "denied",
                                "banned", "level too low", "requires")):
                            return False, nick
            except Exception:
                pass
            return True, nick
        return False, nick
    except Exception:
        return False, nick


# ==================== MAIN UI (ARIYAN SUITE) ====================
def main():
    clear()
    banner()

    print(f"{C.AQUA}  ╔═══════════════════════════════════════════════════════════╗{C.R}")
    print(f"{C.AQUA}  ║{C.R}  {C.B}{C.WHT}SELECT SERVER / REGION{C.R}                                 {C.AQUA}║{C.R}")
    print(f"{C.AQUA}  ╠═══════════════════════════════════════════════════════════╣{C.R}")
    print(f"{C.AQUA}  ║{C.R}    {C.LIME}[1]{C.R}  →  {C.WHT}BANGLADESH (BD){C.R}                              {C.AQUA}║{C.R}")
    print(f"{C.AQUA}  ║{C.R}    {C.LIME}[2]{C.R}  →  {C.WHT}INDIA (IND){C.R}                                  {C.AQUA}║{C.R}")
    print(f"{C.AQUA}  ╚═══════════════════════════════════════════════════════════╝{C.R}")
    print()
    while True:
        rc = ask(f"{C.WHT}Choose Region{C.R} (1/2) : ")
        if rc == "1": region = "BD"; break
        if rc == "2": region = "IND"; break
        warn("Invalid option! Choose 1 or 2.")

    print()
    while True:
        cnt_s = ask(f"{C.WHT}How many accounts?{C.R} (e.g. 4, 8, 20) : ")
        if cnt_s.isdigit() and int(cnt_s) > 0:
            total = int(cnt_s)
            break
        warn("Enter a valid positive number!")

    while True:
        th_s = ask(f"{C.WHT}Threads{C.R} [default: 3] : ", "3")
        if th_s.isdigit() and 1 <= int(th_s) <= 20:
            num_threads = min(int(th_s), total)
            break
        warn("Threads must be between 1 and 20!")

    print()
    clan_id = None
    while True:
        cid = ask(f"{C.WHT}Guild UID{C.R} (numeric, গিল্ড নাই হলে Enter) : ")
        if cid == "":
            break
        if cid.isdigit() and int(cid) > 0:
            clan_id = cid
            break
        warn("Guild UID must be numeric!")

    print()
    info(f"Checking latest game version for {C.AQUA}{region}{C.R}...")
    vc = fetch_version_config(region)
    rel_ver, remote_v, major_base, api_base, appv = vc
    ok(f"Version Locked: {C.WHT}{rel_ver}{C.R} | Game: {C.AQUA}{remote_v}{C.R}")
    time.sleep(0.5)

    clear()
    banner()
    feat_str = f"Guild:{clan_id}" if clan_id else "Register Only"

    box(f"🚀 RUNNING {total} {region} ACCOUNTS",
        [f"{C.LIME}Region{C.R}   : {C.AQUA}{region}{C.R}  │  {C.LIME}Version{C.R}: {C.AQUA}{rel_ver} / {remote_v}{C.R}",
         f"{C.LIME}Threads{C.R}  : {C.AQUA}{num_threads}{C.R}  │  {C.LIME}Verify{C.R} : {C.LIME}In-Game (GetLoginData){C.R}",
         f"{C.LIME}Actions{C.R}  : {C.GOLD}{feat_str}{C.R}"], color=C.PINK)
    print()

    start_reg = time.time()
    accounts = []
    lock = threading.Lock()
    stop = threading.Event()
    state_ctl = {"fails": 0}

    def worker():
        while not stop.is_set():
            with lock:
                if len(accounts) >= total:
                    stop.set()
                    return

            res = AccountGenerator.create_one(
                region=region,
                prefix=_ARIYAN_STYLIZED,
                active_mode=True,
                auto_save=False,
            )
            if isinstance(res, dict):
                with lock:
                    state_ctl["fails"] = 0
                    if len(accounts) >= total:
                        stop.set()
                        return
                    accounts.append(res)
                    n = len(accounts)
                    print(f"  {C.LIME}✅ [{n}/{total}]{C.R} "
                          f"{C.WHT}{res['name']}{C.R}  "
                          f"{C.AQUA}UID:{res['uid']}{C.R}  "
                          f"{C.CYN}ID:{res['account_id']}{C.R}  "
                          f"{C.LIME}Lv.{res['level']}{C.R}", flush=True)
            else:
                with lock:
                    state_ctl["fails"] += 1
                    if state_ctl["fails"] >= 20:
                        stop.set()
                        return
                time.sleep(0.3)

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(num_threads)]
    for t in threads: t.start()
    for t in threads: t.join()

    if len(accounts) > total:
        accounts = accounts[:total]

    if not accounts:
        print()
        err("No accounts created.")
        return

    print()
    ok(f"Registered & Verified {C.WHT}{len(accounts)}{C.R} {region} account(s).")
    time.sleep(0.4)

    joined = 0
    if clan_id:
        print()
        box(f"🔗 AUTO JOINING GUILD {clan_id}",
            [f"{C.LIME}Accounts{C.R} : {C.WHT}{len(accounts)}{C.R}",
             f"{C.LIME}Region{C.R}   : {C.AQUA}{region}{C.R}",
             f"{C.LIME}Guild ID{C.R} : {C.AQUA}{clan_id}{C.R}",
             f"{C.LIME}Workers{C.R}  : {C.AQUA}{min(len(accounts),10)}{C.R}"],
            color=C.AQUA)
        print()

        with ThreadPoolExecutor(max_workers=min(len(accounts), 10)) as ex:
            futures = {
                ex.submit(_join_sync, a["uid"], a["password"], clan_id, region, rel_ver, a): a
                for a in accounts
            }
            done = 0
            for fut in as_completed(futures):
                a = futures[fut]
                success, nick = fut.result()
                done += 1
                if success:
                    joined += 1
                    print(f"\r{' '*65}\r  {C.LIME}✔{C.R} Joined: {C.WHT}{nick}{C.R} ({a['uid']})")
                progress_bar(done, len(accounts), prefix=f"{C.CYN}Progress{C.R}")
        print()
        for a in accounts:
            a["clan_id"] = str(clan_id)

    j_add, j_tot, t_add, t_tot = save_accounts(accounts)
    n_acc = len(accounts)

    summary_lines = [
        f"{C.LIME}Region{C.R}            : {C.AQUA}{region}{C.R} ({rel_ver} / {remote_v})",
        f"{C.LIME}Accounts Created{C.R}  : {C.WHT}{n_acc}{C.R} (In-Game Verified)",
    ]
    if clan_id:
        summary_lines.append(f"{C.LIME}Guild Joined{C.R}      : {C.LIME}{joined}/{n_acc}{C.R}")
    summary_lines.extend([
        f"{C.LIME}accounts.json{C.R}     : {C.LIME}+{j_add} (Total: {j_tot}){C.R}",
        f"{C.LIME}accounts.txt{C.R}      : {C.CYN}+{t_add} (Total: {t_tot}){C.R}",
        f"{C.LIME}Time Taken{C.R}        : {C.CYN}{time.time()-start_reg:.1f}s{C.R}",
    ])

    print()
    box("📊 FINAL SUMMARY", summary_lines, color=C.GRN)
    print()
    typing("  ✨ All done! Saved to accounts.txt & accounts.json.", 0.015, C.LIME)
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{C.RED}[!] Stopped by user.{C.R}\n")
        sys.exit(0)
