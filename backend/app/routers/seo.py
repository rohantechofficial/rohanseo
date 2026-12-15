from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..schemas import UrlIn
from ..services.seo_analyzer import analyze_url
router=APIRouter(prefix="/seo", tags=["seo"])
@router.post("/analyze")
async def analyze(data: UrlIn, user: User=Depends(get_current_user)):
    try: return await analyze_url(str(data.url))
    except ValueError as e: raise HTTPException(400, str(e))
    except Exception as e: raise HTTPException(502, f"Failed to fetch page: {e}")
