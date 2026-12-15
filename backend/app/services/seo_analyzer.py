import httpx
from ..core.config import settings
from ..utils.ssrf import validate_url
from ..utils.robots import allowed_by_robots
from ..utils.seo import analyze_html
async def analyze_url(url: str):
    ok, msg = validate_url(url)
    if not ok: raise ValueError(msg)
    if not allowed_by_robots(url): raise ValueError("Blocked by robots.txt")
    async with httpx.AsyncClient(follow_redirects=True, max_redirects=5, timeout=settings.crawl_timeout_seconds, headers={"User-Agent":"RohanSEO-Bot/1.0"}) as c:
        r = await c.get(url); r.raise_for_status()
        if len(r.content) > 5_000_000: raise ValueError("Page too large (>5MB)")
        result = analyze_html(r.text, str(r.url), r.status_code)
        result["redirected_to"]=str(r.url) if str(r.url)!=url else None
        result["pagespeed"]={"available": bool(settings.pagespeed_api_key), "error": None if settings.pagespeed_api_key else "provider_not_configured"}
        return result
