# Railway — deploy notes (backend + frontend)

Railway has **no permanent free tier**. New accounts historically get a
small trial credit (about $5) — after it runs out, usage is pay-as-you-go
and a card is required. The Postgres plugin is also paid from that same
credit. Treat Railway as a *cheap trial host*, not a free-forever host.
Re-check railway.com/pricing before deploying; if the trial credit is
gone, use Render (see DEPLOY_FREE.md) instead.

## What `railway.json` (repo root) does

It is the **backend** service config only. Railway reads it when the
service's Root Directory is `backend/`:

- Builder: Nixpacks (auto-detects Python from `requirements.txt`)
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  (`$PORT` is set by Railway — never hardcode 8000)
- Health check: `GET /health`, 300s timeout, restart on failure

## Backend service — exact steps

1. Push this repo to GitHub.
2. Railway Dashboard → New Project → Deploy from GitHub Repo → pick the repo.
3. Click the new service → Settings → set **Root Directory** to `backend`.
4. Variables tab → add:
   - `DATABASE_URL` — see step 5, or set it manually (see note below)
   - `SECRET_KEY` — generate one: `python -c "import secrets; print(secrets.token_hex(32))"`
   - `FRONTEND_URL` — your frontend URL (step 7), e.g.
     `https://rohan-seo-frontend.up.railway.app`
   - Optional provider keys only if you have them: `AHREFS_API_KEY`,
     `MAJESTIC_API_KEY`, `MOZ_ACCESS_ID`, `MOZ_SECRET_KEY`,
     `SERPAPI_API_KEY`, `VALUESERP_API_KEY`, `PAGESPEED_API_KEY`.
     Leave them out and the app reports `provider_not_configured`.
5. Add Postgres: New → Database → Add PostgreSQL. Railway injects
   `DATABASE_URL` into every service in the project automatically.
   **Note:** Railway's `DATABASE_URL` starts with `postgres://` (or
   `postgresql://`). The app normalises it to `postgresql+psycopg://`
   on startup (`backend/app/core/db.py`), so no manual conversion
   is needed.
6. Settings → Networking → **Generate Domain**. Note the URL, e.g.
   `https://rohan-seo-backend.up.railway.app`.
7. Verify: open `https://<your-backend>/health` → `{"status":"ok",...}`
   and `https://<your-backend>/docs` for the API docs.

## Frontend service — separate service, same project

1. New → GitHub Repo → same repo → Settings → Root Directory `frontend`.
2. Variables → `VITE_API_URL` = your backend URL from step 6
   (e.g. `https://rohan-seo-backend.up.railway.app`, no trailing slash).
   Vite bakes this in at **build** time — change it and you must redeploy.
3. Start command (Settings → Deploy → Custom Start Command):
   `npx vite preview --port $PORT --host 0.0.0.0`
   (build command is the default: `npm install && npm run build`).
4. Settings → Networking → Generate Domain → open it, register, and
   check the Dashboard loads (it should show 0s until data is collected).

## Redis / Celery on Railway

No Redis service is configured. The backend runs crawl jobs
synchronously when Redis is unavailable, so the deploy works without
one. Add Railway Redis later only if you need a background worker,
then set `REDIS_URL` and run a second service with:
`celery -A app.tasks.celery_app worker --loglevel=info`
