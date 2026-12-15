from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..models import User, CrawlJob, ApiIntegration, AuditLog
from ..core.config import settings
router=APIRouter(prefix="/admin", tags=["admin"])
@router.get("/users")
def users(admin: User=Depends(require_admin), db: Session=Depends(get_db)):
    return [{"id":u.id,"email":u.email,"name":u.name,"role":u.role,"plan":u.plan,"is_active":u.is_active,"daily_limit":u.daily_limit} for u in db.query(User).all()]
@router.patch("/users/{uid}")
def patch_user(uid: int, payload: dict, admin: User=Depends(require_admin), db: Session=Depends(get_db)):
    u=db.get(User, uid)
    if not u: raise HTTPException(404,"Not found")
    for k in ("role","plan","is_active","daily_limit"):
        if k in payload: setattr(u,k,payload[k])
    db.commit(); return {"id":u.id,"role":u.role,"plan":u.plan,"is_active":u.is_active}
@router.get("/jobs")
def jobs(admin: User=Depends(require_admin), db: Session=Depends(get_db)):
    return [{"id":j.id,"kind":j.kind,"target":j.target,"status":j.status,"pages_crawled":j.pages_crawled,"error":j.error} for j in db.query(CrawlJob).order_by(CrawlJob.created_at.desc()).limit(100).all()]
@router.get("/analytics")
def analytics(admin: User=Depends(require_admin), db: Session=Depends(get_db)):
    return {"total_users":db.query(User).count(),"total_jobs":db.query(CrawlJob).count(),"total_backlinks":db.query(__import__("app.models",fromlist=["Backlink"]).Backlink).count()}
@router.get("/settings")
def get_settings(admin: User=Depends(require_admin)):
    return {"free_daily_analyses":settings.free_daily_analyses,"free_bulk_urls":settings.free_bulk_urls,"crawl_max_depth":settings.crawl_max_depth,"crawl_max_pages":settings.crawl_max_pages}
@router.put("/settings")
def put_settings(payload: dict, admin: User=Depends(require_admin)):
    return {"message":"Settings are env-driven; update .env and restart. Received keys noted.", "received":list(payload.keys())}
@router.get("/api-errors")
def api_errors(admin: User=Depends(require_admin), db: Session=Depends(get_db)):
    return [{"provider":a.provider,"configured":a.is_configured,"last_error":a.last_error} for a in db.query(ApiIntegration).all()]
