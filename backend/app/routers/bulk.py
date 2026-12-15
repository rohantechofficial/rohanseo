from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
import csv, io, httpx
from fastapi.responses import StreamingResponse
from ..models import CrawlJob, CrawlResult
from ..schemas import BulkIn
from ..utils.ssrf import validate_url
from ..core.config import settings
router=APIRouter(prefix="/bulk", tags=["bulk"])
_jobs={}
@router.post("/check")
async def check(data: BulkIn, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    if len(data.urls)>settings.free_bulk_urls: raise HTTPException(400, f"Max {settings.free_bulk_urls} URLs on free plan")
    job=CrawlJob(user_id=user.id, kind="bulk", target=f"{len(data.urls)} urls", status="running"); db.add(job); db.commit()
    results=[]
    async with httpx.AsyncClient(follow_redirects=False, timeout=10, headers={"User-Agent":"RohanSEO-Bot/1.0"}) as c:
        for u in data.urls:
            ok,msg=validate_url(u)
            if not ok: results.append({"url":u,"status_code":None,"error":msg}); continue
            try:
                r=await c.head(u); results.append({"url":u,"status_code":r.status_code,"redirect":r.headers.get("location") if r.status_code in (301,302,307,308) else None,"broken":r.status_code>=400})
            except Exception as e: results.append({"url":u,"status_code":None,"error":str(e),"broken":True})
    _jobs[job.id]=results; job.status="completed"; job.pages_crawled=len(results); db.commit()
    return {"job_id":job.id,"total":len(results),"broken":sum(1 for r in results if r.get("broken")),"results":results}
@router.post("/upload")
async def upload(file: UploadFile=File(...), user: User=Depends(get_current_user)):
    text=(await file.read()).decode("utf-8", errors="ignore")
    urls=[l.strip() for l in text.replace(",","\n").splitlines() if l.strip().startswith("http")]
    return {"urls":urls[:settings.free_bulk_urls],"count":len(urls)}
@router.get("/{job_id}/export.csv")
def export(job_id: int, user: User=Depends(get_current_user)):
    rows=_jobs.get(job_id, [])
    buf=io.StringIO(); wr=csv.writer(buf); wr.writerow(["url","status_code","redirect","broken","error"])
    for r in rows: wr.writerow([r.get("url"),r.get("status_code"),r.get("redirect"),r.get("broken"),r.get("error","")])
    buf.seek(0); return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers={"Content-Disposition":f"attachment; filename=bulk-{job_id}.csv"})
