"""SSRF protection: only public http/https, DNS resolved and re-checked."""
import ipaddress, socket
from urllib.parse import urlparse
def _is_public_ip(ip_str):
    try: ip = ipaddress.ip_address(ip_str)
    except ValueError: return False
    return ip.is_global and not ip.is_private and not ip.is_reserved and not ip.is_loopback and not ip.is_link_local and not ip.is_multicast and not ip.is_unspecified
def validate_url(url: str) -> tuple[bool, str]:
    try: p = urlparse(url)
    except Exception: return False, "Invalid URL"
    if p.scheme not in ("http","https"): return False, "Only http/https allowed"
    if not p.hostname: return False, "Missing host"
    if p.username or p.password: return False, "Credentials in URL not allowed"
    try: infos = socket.getaddrinfo(p.hostname, None)
    except Exception: return False, "DNS resolution failed"
    for info in infos:
        if not _is_public_ip(info[4][0]): return False, f"Blocked private/reserved IP for {p.hostname}"
    return True, "ok"
def normalize_domain(d: str) -> str:
    d = d.strip().lower().replace("https://","").replace("http://","").split("/")[0].split("?")[0]
    if d.startswith("www."): d=d[4:]
    return d
