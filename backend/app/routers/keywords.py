from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..models import Keyword, RankingHistory
from ..schemas import KeywordIn
from ..services.rank_provider import check_rank, provider_status
router=APIRouter(prefix="/keywords", tags=["keywords"])
@router.get("")
def list_kw(user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    return [{"id":k.id,"keyword":k.keyword,"domain":k.domain,"location":k.location} for k in db.query(Keyword).filter(Keyword.user_id==user.id).all()]
@router.post("")
def add_kw(data: KeywordIn, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    k=Keyword(user_id=user.id, keyword=data.keyword, domain=data.domain, location=data.location); db.add(k); db.commit(); db.refresh(k)
    return {"id":k.id,"keyword":k.keyword,"domain":k.domain,"location":k.location}
@router.delete("/{kid}")
def del_kw(kid: int, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    k=db.query(Keyword).filter(Keyword.id==kid, Keyword.user_id==user.id).first()
    if not k: raise HTTPException(404,"Not found")
    db.delete(k); db.commit(); return {"deleted":True}
@router.post("/{kid}/check")
def check_kw(kid: int, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    k=db.query(Keyword).filter(Keyword.id==kid, Keyword.user_id==user.id).first()
    if not k: raise HTTPException(404,"Not found")
    res=check_rank(k.keyword, k.domain, k.location)
    if res.get("position") is not None:
        db.add(RankingHistory(keyword_id=k.id, position=res["position"], provider=provider_status().get("provider") or "")); db.commit()
    return {"keyword":k.keyword,"domain":k.domain,**res}
@router.get("/{kid}/history")
def history(kid: int, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    return [{"position":h.position,"provider":h.provider,"checked_at":h.checked_at.isoformat() if h.checked_at else None} for h in db.query(RankingHistory).filter(RankingHistory.keyword_id==kid).order_by(RankingHistory.checked_at.desc()).limit(90).all()]
