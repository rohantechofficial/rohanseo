"""Proprietary crawler: honest seed-based discovery.
Backlinks cannot be invented by fetching the target alone — a link TO a domain lives on OTHER pages.
So: (1) verify target homepage exists, (2) crawl seed pages already in DB / target's own pages,
(3) record any outbound link whose host == target domain as a crawled backlink (source=crawled).
Without seeds or a provider, discovered=0 with a clear explanation — never fake numbers."""
import httpx
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from ..core.config import settings
from ..utils.ssrf import validate_url
from ..utils.robots import allowed_by_robots
def _host(u): return urlparse(u).netloc.lower().removeprefix("www.")
async def crawl_target_homepage(domain: str):
    url=f"https://{domain}/"
    ok,msg=validate_url(url)
    if not ok: return {"exists":False,"error":msg}
    try:
        async with httpx.AsyncClient(follow_redirects=True, max_redirects=5, timeout=settings.crawl_timeout_seconds, headers={"User-Agent":"RohanSEO-Bot/1.0"}) as c:
            r=await c.get(url); return {"exists": r.status_code<400, "status_code": r.status_code, "final_url": str(r.url)}
    except Exception as e: return {"exists":False,"error":str(e)}
async def discover_from_seeds(target_domain: str, seed_urls: list[str], db=None):
    """Crawl seed URLs (max 50, depth 1 here) and record links to target_domain. Returns discovered list."""
    found=[]
    for seed in seed_urls[:settings.crawl_max_pages]:
        ok,_=validate_url(seed)
        if not ok or not allowed_by_robots(seed): continue
        try:
            async with httpx.AsyncClient(follow_redirects=True, max_redirects=5, timeout=settings.crawl_timeout_seconds, headers={"User-Agent":"RohanSEO-Bot/1.0"}) as c:
                r=await c.get(seed)
                if r.status_code>=400: continue
                soup=BeautifulSoup(r.text,"lxml")
                for a in soup.find_all("a", href=True):
                    href=urljoin(seed, a["href"])
                    if _host(href)==target_domain.lower().removeprefix("www."):
                        rel=" ".join(a.get("rel",[])).lower()
                        lt="nofollow" if "nofollow" in rel else "sponsored" if "sponsored" in rel else "ugc" if "ugc" in rel else "dofollow"
                        found.append({"source_url":seed,"destination_url":href,"anchor_text":a.get_text(strip=True),"link_type":lt,"status_code":r.status_code,"source":"crawled"})
        except Exception: continue
    return found
