from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..core.config import settings
from ..utils.ssrf import normalize_domain
router=APIRouter(prefix="/authority", tags=["authority"])
@router.get("/{domain}")
def authority(domain: str, user: User=Depends(get_current_user)):
    domain=normalize_domain(domain)
    provider=None
    if settings.moz_access_id and settings.moz_secret_key: provider="moz"
    elif settings.ahrefs_api_key: provider="ahrefs"
    elif settings.majestic_api_key: provider="majestic"
    if not provider:
        return {"domain":domain,"provider":None,"configured":False,"error":"provider_not_configured","da":None,"dr":None,"message":"No authority provider configured. DA/DR are provider-specific metrics and are never invented. Configure Moz, Ahrefs or Majestic in Admin > API Integrations."}
    return {"domain":domain,"provider":provider,"configured":True,"da":None,"dr":None,"message":"Provider configured; live authority query to be wired per provider docs (see API.md). No score is shown until the provider returns one."}
