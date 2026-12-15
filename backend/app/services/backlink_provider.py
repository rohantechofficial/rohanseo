"""External backlink provider layer. Returns provider_not_configured unless a key is set. Never invents data."""
from ..core.config import settings
def provider_status():
    if settings.ahrefs_api_key: return {"provider":"ahrefs","configured":True}
    if settings.majestic_api_key: return {"provider":"majestic","configured":True}
    if settings.backlink_api_key and settings.backlink_provider: return {"provider":settings.backlink_provider,"configured":True}
    return {"provider":None,"configured":False,"error":"provider_not_configured","message":"No backlink provider API key is configured. Connect Ahrefs, Majestic or another provider in Admin > API Integrations, or use the proprietary crawler (seed-based discovery). Results depend on crawl coverage and connected providers."}
def fetch_backlinks(domain: str):
    st=provider_status()
    if not st["configured"]: return {"source":"third_party","configured":False,"error":"provider_not_configured","backlinks":[],"total":0,"message":st["message"]}
    # Real provider call would go here (Ahrefs/Majestic API). Not implemented with a key -> honest empty.
    return {"source":"third_party","configured":True,"backlinks":[],"total":0,"message":"Provider configured but live query not implemented for this provider in this build — configure via Admin and see API.md."}
