from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
import httpx
from ..schemas import DomainIn
from ..models import Backlink
from ..utils.ssrf import normalize_domain
router=APIRouter(prefix="/broken-links", tags=["broken"])
@router.post("/check")
async def check(data: DomainIn, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    domain=normalize_domain(data.domain)
    links=db.query(Backlink).filter(Backlink.target_domain==domain).all()
    broken=[]
    async with httpx.AsyncClient(follow_redirects=False, timeout=10, headers={"User-Agent":"RohanSEO-Bot/1.0"}) as c:
        for l in links:
            try:
                r=await c.head(l.source_url)
                if r.status_code>=400: broken.append({"source_url":l.source_url,"destination_url":l.destination_url,"source_status":r.status_code,"anchor_text":l.anchor_text})
            except Exception as e: broken.append({"source_url":l.source_url,"destination_url":l.destination_url,"source_status":None,"error":str(e)})
    return {"domain":domain,"checked":len(links),"broken":broken,"total_broken":len(broken)}
