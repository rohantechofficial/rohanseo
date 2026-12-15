from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from datetime import datetime, timedelta, timezone
import secrets
from ..core.security import hash_password, verify_password, create_token
from ..models import User, AuditLog
from ..schemas import RegisterIn, LoginIn, ForgotIn, ResetIn
router=APIRouter(prefix="/auth", tags=["auth"])
@router.post("/register")
def register(data: RegisterIn, db: Session=Depends(get_db)):
    if db.query(User).filter(User.email==data.email.lower()).first(): raise HTTPException(400,"Email already registered")
    is_first = db.query(User).count()==0
    u=User(name=data.name, email=data.email.lower(), password_hash=hash_password(data.password), role="admin" if is_first else "user")
    db.add(u); db.commit(); db.refresh(u)
    return {"id":u.id,"email":u.email,"name":u.name,"role":u.role}
@router.post("/login")
def login(data: LoginIn, db: Session=Depends(get_db)):
    u=db.query(User).filter(User.email==data.email.lower()).first()
    if not u or not verify_password(data.password, u.password_hash): raise HTTPException(401,"Invalid credentials")
    return {"access_token":create_token({"sub":str(u.id)}),"refresh_token":create_token({"sub":str(u.id)},days=7),"token_type":"bearer","role":u.role,"name":u.name}
@router.post("/refresh")
def refresh(payload: dict, db: Session=Depends(get_db)):
    from ..core.security import decode_token
    try: p=decode_token(payload.get("refresh_token","")); u=db.get(User,int(p["sub"]))
    except Exception: raise HTTPException(401,"Invalid refresh token")
    if not u: raise HTTPException(401,"User not found")
    return {"access_token":create_token({"sub":str(u.id)}),"token_type":"bearer"}
@router.post("/forgot-password")
def forgot(data: ForgotIn, db: Session=Depends(get_db)):
    u=db.query(User).filter(User.email==data.email.lower()).first()
    # Always return same message (no user enumeration); token returned in dev only via response when user exists is NOT done — admin can reset in panel.
    if u:
        u.reset_token=secrets.token_urlsafe(32); u.reset_expires=datetime.now(timezone.utc)+timedelta(hours=1); db.commit()
    return {"message":"If an account exists, a reset link has been sent. (Dev: ask admin for the token.)"}
@router.post("/reset-password")
def reset(data: ResetIn, db: Session=Depends(get_db)):
    u=db.query(User).filter(User.reset_token==data.token).first()
    if not u or not u.reset_expires or u.reset_expires.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc): raise HTTPException(400,"Invalid or expired token")
    u.password_hash=hash_password(data.new_password); u.reset_token=None; u.reset_expires=None; db.commit()
    return {"message":"Password reset successfully"}
@router.get("/me")
def me(user: User=Depends(get_current_user)):
    return {"id":user.id,"email":user.email,"name":user.name,"role":user.role,"plan":user.plan,"daily_limit":user.daily_limit}
