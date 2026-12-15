"""Rank tracking via legitimate SERP APIs only. Never scrapes Google."""
from ..core.config import settings
def provider_status():
    if settings.serpapi_api_key: return {"provider":"serpapi","configured":True}
    if settings.valueserp_api_key: return {"provider":"valueserp","configured":True}
    return {"provider":None,"configured":False,"error":"provider_not_configured","message":"No SERP API key configured. Set SERPAPI_API_KEY or VALUESERP_API_KEY. Google results are not scraped."}
def check_rank(keyword, domain, location="US"):
    st=provider_status()
    if not st["configured"]: return {"configured":False,"error":"provider_not_configured","position":None,"message":st["message"]}
    return {"configured":True,"position":None,"message":"Provider configured; live SERP query to be wired per provider docs in API.md."}
