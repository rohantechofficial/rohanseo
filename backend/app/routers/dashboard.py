from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..models import Backlink, BacklinkHistory, CrawlJob
router=APIRouter(prefix="/dashboard", tags=["dashboard"])
@router.get("/summary")
def summary(domain: str = Query(""), user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    q=db.query(Backlink)
    if domain: q=q.filter(Backlink.target_domain==domain)
    links=q.all()
    total=len(links); dofollow=sum(1 for l in links if l.link_type=="dofollow"); nofollow=sum(1 for l in links if l.link_type=="nofollow")
    broken=sum(1 for l in links if l.is_broken)
    domains=len({l.source_url.split("/")[2] for l in links if "://" in l.source_url})
    hist=db.query(BacklinkHistory).order_by(BacklinkHistory.date.desc()).limit(30).all()
    if domain: hist=[h for h in hist if h.target_domain==domain]
    new=sum(h.new_links for h in hist); lost=sum(h.lost_links for h in hist)
    analyzed=db.query(CrawlJob).count()
    return {"total_backlinks":total,"referring_domains":domains,"dofollow":dofollow,"nofollow":nofollow,"new_backlinks":new,"lost_backlinks":lost,"broken_links":broken,"analyzed_websites":analyzed,
    "growth":[{"date":h.date.isoformat(),"total":h.total_backlinks} for h in reversed(hist)],
    "link_attributes":{"dofollow":dofollow,"nofollow":nofollow,"sponsored":sum(1 for l in links if l.link_type=="sponsored"),"ugc":sum(1 for l in links if l.link_type=="ugc")},
    "recent":[{"source_url":l.source_url,"anchor_text":l.anchor_text,"link_type":l.link_type,"status_code":l.status_code,"source":l.source} for l in links[-10:]],
    "note":"All figures are from collected data only. Zero means no data yet — no metrics are invented."}
@router.get("/history")
def history(domain: str=Query(""), user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    q=db.query(CrawlJob).order_by(CrawlJob.created_at.desc()).limit(50)
    return [{"id":j.id,"kind":j.kind,"target":j.target,"status":j.status,"pages_crawled":j.pages_crawled,"created_at":j.created_at.isoformat() if j.created_at else None} for j in q.all()]
