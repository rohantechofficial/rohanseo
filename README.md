# RohanSEO — All-in-One SEO Platform
Brand: **RohanSEO** — https://example.com/
Headline: *Free SEO Tools to Analyze Backlinks and Improve Website Performance*

## What it is
Full-stack SEO SaaS: React+Vite+Tailwind frontend, FastAPI backend, PostgreSQL (SQLite fallback for local dev), Redis+Celery, httpx/BeautifulSoup crawler, Chart.js, Nginx + Docker Compose.

**Honesty rule (built in):** no fake DA/DR/traffic/backlink numbers. Data is labelled `crawled` vs `third_party` vs `estimated`. Without a provider key, authority/rank/backlink-provider endpoints return `provider_not_configured` and the dashboard shows 0. See ARCHITECTURE.md.

## Quick start (Docker)
```bash
cp .env.example .env   # set SECRET_KEY; add provider keys if you have them
docker compose up --build
# Frontend http://localhost:80 (via nginx) / http://localhost:5173
# API http://localhost:8000/health  docs http://localhost:8000/docs
```
First registered user becomes **admin**.

## Local dev
```bash
cd backend && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
DATABASE_URL=sqlite:///./rohan_seo.db uvicorn app.main:app --reload --port 8000
cd ../frontend && npm install && npm run dev
```
## Tests
```bash
cd backend && python -m pytest -q
```
## Deploy
See DEPLOYMENT.md. Nginx + SSL (certbot), Postgres, Redis, Celery worker.

## Free hosting (no VPS, no Docker)
See [DEPLOY_FREE.md](DEPLOY_FREE.md) — step-by-step for Render (recommended),
Railway, Fly.io and Vercel (frontend only). Files: `render.yaml`,
`railway.json` (+ [RAILWAY.md](RAILWAY.md)), `backend/fly.toml`
(+ [FLY.md](FLY.md)), `frontend/vercel.json`. Honest limits are stated
in that guide: Render free sleeps after ~15 min idle and its free
Postgres expires after 90 days; Railway/Fly.io have no guaranteed $0 tier.
