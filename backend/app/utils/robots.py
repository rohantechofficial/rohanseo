import httpx
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser
_cache={}
def allowed_by_robots(url: str, user_agent="RohanSEO-Bot/1.0") -> bool:
    try:
        p=urlparse(url); base=f"{p.scheme}://{p.netloc}"
        if base not in _cache:
            rp=RobotFileParser(); rp.set_url(urljoin(base,"/robots.txt"))
            try: rp.read()
            except Exception: _cache[base]=None; return True
            _cache[base]=rp
        rp=_cache.get(base)
        return True if rp is None else bool(rp.can_fetch(user_agent, url))
    except Exception: return True
