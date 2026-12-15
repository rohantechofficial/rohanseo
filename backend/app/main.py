from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from .core.db import Base, engine
from .core.config import settings
from .core.limiting import limiter
from .routers import auth, users, dashboard, backlinks, referring, competitors, broken, authority, seo, bulk, keywords, internal, reports, admin
Base.metadata.create_all(bind=engine)
app=FastAPI(title="RohanSEO", version="1.0.0", description="All-in-One SEO Platform — RohanSEO")
app.state.limiter=limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
# CORS: localhost for local dev + the deployed frontend URL from env
# (FRONTEND_URL). Split hosting (e.g. Vercel frontend + Render backend)
# only works if FRONTEND_URL exactly matches the frontend origin.
_cors_origins = ["http://localhost:5173", "http://localhost:80"]
if settings.frontend_url and settings.frontend_url not in _cors_origins:
    _cors_origins.append(settings.frontend_url)
app.add_middleware(CORSMiddleware, allow_origins=_cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
@app.get("/health")
def health(): return {"status":"ok","service":"rohan-seo-tools"}
for r in (auth, users, dashboard, backlinks, referring, competitors, broken, authority, seo, bulk, keywords, internal, reports, admin):
    app.include_router(r.router, prefix="/api")
