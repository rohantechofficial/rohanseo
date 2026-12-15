from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..models import CrawlJob, Backlink
router=APIRouter(prefix="/reports", tags=["reports"])
@router.get("")
def list_reports(user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    jobs=db.query(CrawlJob).filter(CrawlJob.user_id==user.id).order_by(CrawlJob.created_at.desc()).limit(50).all()
    return [{"id":j.id,"kind":j.kind,"target":j.target,"status":j.status,"created_at":j.created_at.isoformat() if j.created_at else None} for j in jobs]
@router.post("/generate")
def generate(payload: dict, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    domain=payload.get("domain","")
    links=db.query(Backlink).filter(Backlink.target_domain==domain).all() if domain else []
    return {"domain":domain,"total_backlinks":len(links),"dofollow":sum(1 for l in links if l.link_type=="dofollow"),"nofollow":sum(1 for l in links if l.link_type=="nofollow"),"broken":sum(1 for l in links if l.is_broken),"generated_for":user.email,"note":"Report reflects collected data only."}
