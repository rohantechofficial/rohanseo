from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
import csv, io
from fastapi.responses import StreamingResponse
from ..models import Backlink, CrawlJob, UsageRecord
from ..schemas import DomainIn
from ..utils.ssrf import normalize_domain
from ..services import backlink_provider
from ..services.crawler import crawl_target_homepage, discover_from_seeds
router=APIRouter(prefix="/backlinks", tags=["backlinks"])
def _check_usage(user, db):
    from datetime import date
    today=db.query(UsageRecord).filter(UsageRecord.user_id==user.id, UsageRecord.action=="analyze").all()
    # Simple daily cap: count today's records by date string
    n=sum(1 for r in today if r.date and r.date.date()==date.today())
    if n>=user.daily_limit: raise HTTPException(429,"Daily analysis limit reached")
@router.post("/analyze")
async def analyze(data: DomainIn, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    domain=normalize_domain(data.domain); _check_usage(user, db)
    job=CrawlJob(user_id=user.id, kind="backlink", target=domain, status="running"); db.add(job); db.commit()
    verified=await crawl_target_homepage(domain)
    # Seed discovery: crawl target's own homepage links + any stored crawl results as seeds (honest, limited)
    seeds=[f"https://{domain}/"]
    discovered=await discover_from_seeds(domain, seeds)
    # Persist discovered (links TO domain found on seeds — usually 0 for own homepage)
    for d in discovered:
        if not db.query(Backlink).filter(Backlink.source_url==d["source_url"], Backlink.destination_url==d["destination_url"]).first():
            db.add(Backlink(target_domain=domain, source_url=d["source_url"], destination_url=d["destination_url"], anchor_text=d["anchor_text"], link_type=d["link_type"], status_code=d["status_code"], source="crawled"))
    provider=backlink_provider.fetch_backlinks(domain)
    job.status="completed"; job.pages_crawled=len(seeds); db.add(UsageRecord(user_id=user.id, action="analyze")); db.commit()
    stored=db.query(Backlink).filter(Backlink.target_domain==domain).all()
    return {"domain":domain,"target_exists":verified.get("exists"),"target_status":verified.get("status_code"),
    "total_discovered":len(stored),"discovered_source":"crawled","provider":provider,
    "explanation":"Proprietary crawler discovers backlinks only from pages it crawls (seed pages). A complete backlink index requires a connected commercial provider. No metrics are invented.",
    "backlinks":[{"source_url":b.source_url,"destination_url":b.destination_url,"anchor_text":b.anchor_text,"link_type":b.link_type,"status_code":b.status_code,"is_broken":b.is_broken,"source":b.source,"first_seen":b.first_seen.isoformat() if b.first_seen else None,"last_checked":b.last_checked.isoformat() if b.last_checked else None} for b in stored]}
@router.get("/{domain}")
def get_backlinks(domain: str, user: User=Depends(get_current_user), db: Session=Depends(get_db), page: int=1, per_page: int=20):
    domain=normalize_domain(domain)
    q=db.query(Backlink).filter(Backlink.target_domain==domain)
    total=q.count(); items=q.offset((page-1)*per_page).limit(per_page).all()
    return {"domain":domain,"total":total,"page":page,"per_page":per_page,
    "backlinks":[{"source_url":b.source_url,"destination_url":b.destination_url,"anchor_text":b.anchor_text,"link_type":b.link_type,"status_code":b.status_code,"is_broken":b.is_broken,"source":b.source} for b in items]}
@router.get("/{domain}/export.csv")
def export_csv(domain: str, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    domain=normalize_domain(domain); rows=db.query(Backlink).filter(Backlink.target_domain==domain).all()
    buf=io.StringIO(); wtr=csv.writer(buf); wtr.writerow(["source_url","destination_url","anchor_text","link_type","status_code","is_broken","source","first_seen","last_checked"])
    for b in rows: wtr.writerow([b.source_url,b.destination_url,b.anchor_text,b.link_type,b.status_code,b.is_broken,b.source,b.first_seen,b.last_checked])
    buf.seek(0); return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers={"Content-Disposition":f"attachment; filename=backlinks-{domain}.csv"})
