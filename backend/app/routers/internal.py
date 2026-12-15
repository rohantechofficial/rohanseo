from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
import httpx
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from ..schemas import UrlIn
from ..utils.ssrf import validate_url
from ..utils.robots import allowed_by_robots
from ..core.config import settings
router=APIRouter(prefix="/internal-links", tags=["internal"])
@router.post("/crawl")
async def crawl(data: UrlIn, user: User=Depends(get_current_user)):
    start=str(data.url); ok,msg=validate_url(start)
    if not ok: raise HTTPException(400, msg)
    host=urlparse(start).netloc; seen={start}; queue=[(start,0)]; pages=[]; links=[]
    async with httpx.AsyncClient(follow_redirects=True, max_redirects=5, timeout=settings.crawl_timeout_seconds, headers={"User-Agent":"RohanSEO-Bot/1.0"}) as c:
        while queue and len(pages)<settings.crawl_max_pages:
            url,depth=queue.pop(0)
            if depth>settings.crawl_max_depth or not allowed_by_robots(url): continue
            try: r=await c.get(url)
            except Exception as e: pages.append({"url":url,"status_code":None,"error":str(e)}); continue
            pages.append({"url":url,"status_code":r.status_code})
            if r.status_code>=400: continue
            soup=BeautifulSoup(r.text,"lxml")
            for a in soup.find_all("a", href=True):
                href=urljoin(url, a["href"]); h=urlparse(href)
                if h.netloc==host and href not in seen:
                    seen.add(href); links.append({"source":url,"target":href,"anchor_text":a.get_text(strip=True)}); queue.append((href,depth+1))
    # Broken = pages with 4xx/5xx in crawled scope; orphans = pages with no inbound link (excluding start)
    inbound={l["target"] for l in links}; orphans=[p["url"] for p in pages[1:] if p["url"] not in inbound]
    return {"start_url":start,"pages_crawled":len(pages),"internal_links":links,"broken":[{"url":p["url"],"status_code":p["status_code"]} for p in pages if p.get("status_code") and p["status_code"]>=400],"orphan_candidates":orphans,"note":"Orphan detection is limited to the crawled scope (depth<=2, max 50 pages)."}
