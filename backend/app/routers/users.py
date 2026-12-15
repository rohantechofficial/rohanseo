from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
router=APIRouter(prefix="/users", tags=["users"])
@router.get("/me/projects")
def my_projects(user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    from ..models import Project
    return [{"id":p.id,"name":p.name,"domain":p.domain} for p in db.query(Project).filter(Project.user_id==user.id).all()]
@router.post("/me/projects")
def add_project(payload: dict, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    from ..models import Project
    from ..utils.ssrf import normalize_domain
    p=Project(user_id=user.id, name=payload.get("name") or payload.get("domain"), domain=normalize_domain(payload.get("domain","")))
    db.add(p); db.commit(); db.refresh(p); return {"id":p.id,"name":p.name,"domain":p.domain}
@router.patch("/me")
def update_me(payload: dict, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    if payload.get("name"): user.name=payload["name"]
    db.commit(); return {"id":user.id,"email":user.email,"name":user.name}
