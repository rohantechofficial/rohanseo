from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..models import Backlink
from ..utils.ssrf import normalize_domain
router=APIRouter(prefix="/referring-domains", tags=["referring"])
@router.get("/{domain}")
def referring(domain: str, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    domain=normalize_domain(domain); links=db.query(Backlink).filter(Backlink.target_domain==domain).all()
    by={}
    for l in links:
        try: d=l.source_url.split("/")[2]
        except Exception: continue
        by.setdefault(d, {"domain":d,"link_count":0,"links":[]}); by[d]["link_count"]+=1
        by[d]["links"].append({"source_url":l.source_url,"anchor_text":l.anchor_text,"link_type":l.link_type,"status_code":l.status_code})
    return {"domain":domain,"total_referring_domains":len(by),"referring_domains":list(by.values()),"note":"Country data only when a provider supplies it; otherwise null."}
