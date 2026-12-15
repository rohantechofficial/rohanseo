from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..core.db import get_db
from ..core.deps import get_current_user, require_admin
from ..models import User
from ..models import Backlink, Competitor
from ..schemas import CompareIn
from ..utils.ssrf import normalize_domain
router=APIRouter(prefix="/competitors", tags=["competitors"])
@router.post("/compare")
def compare(data: CompareIn, user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    mine=normalize_domain(data.domain); comps=[normalize_domain(c) for c in data.competitors]
    def stats(d):
        links=db.query(Backlink).filter(Backlink.target_domain==d).all()
        return {"domain":d,"backlinks":len(links),"referring_domains":len({l.source_url.split('/')[2] for l in links if '://' in l.source_url}),"dofollow":sum(1 for l in links if l.link_type=="dofollow")}
    mine_s=stats(mine); comp_s=[stats(c) for c in comps]
    # Common linking domains (from collected data only)
    def doms(d): return {l.source_url.split('/')[2] for l in db.query(Backlink).filter(Backlink.target_domain==d).all() if '://' in l.source_url}
    common=set(doms(mine))
    for c in comps: common &= doms(c)
    return {"yours":mine_s,"competitors":comp_s,"common_linking_domains":sorted(common),
    "opportunities":"Domains linking to competitors but not to you (from collected data only).","note":"Comparison uses collected/provided data only; without a provider, counts are 0."}
