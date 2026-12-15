# Fly.io — deploy notes (backend only)

## Honest pricing note — read this first

Fly.io's free offering has changed several times. There is **no
guaranteed $0-forever tier** for new accounts: new signups typically
get a small trial credit (about $5) and Fly's legacy free allowance
(roughly $5/month of usage) may or may not apply to your account.
A card is usually required. A 512 MB shared-CPU machine like the one
in `backend/fly.toml` is small, but it is **not guaranteed free** —
check fly.io/docs/about/pricing before you deploy, and watch the
dashboard for usage. If you want a host with a stated free tier,
use Render (see DEPLOY_FREE.md) instead.

`backend/fly.toml` uses `auto_stop_machines = 'stop'` with
`min_machines_running = 0`, so the machine stops when idle and you
only pay for time it actually runs — that is the cheapest Fly.io
setup, but the first request after idle takes a few seconds to wake.

## Files

- `backend/fly.toml` — app config. Deploy **from `backend/`**, because
  it points at the local `Dockerfile` there.
- `backend/Dockerfile` — already exists; Fly builds it as-is.

## Exact steps

1. Install flyctl: https://fly.io/docs/flyctl/install/ then `fly auth login`.
2. Push this repo to GitHub (or just have the files locally).
3. `cd backend`
4. First time only:
   `fly launch --no-deploy`
   - When asked for an app name, pick a **globally unique** one
     (the placeholder `rohan-seo-tools` in fly.toml is almost certainly
     taken). Accept the suggested region or pick `sin` (Singapore,
     closest to Pakistan).
   - Say **no** to adding a Postgres database at this prompt if you
     want to decide below; say yes if you want Fly Postgres.
5. Secrets (never commit these):
   ```
   fly secrets set SECRET_KEY="$(python -c "import secrets; print(secrets.token_hex(32))")"
   fly secrets set FRONTEND_URL="https://<your-frontend-url>"
   ```
   Optional provider keys only if you have them: `AHREFS_API_KEY`,
   `MAJESTIC_API_KEY`, `MOZ_ACCESS_ID`, `MOZ_SECRET_KEY`,
   `SERPAPI_API_KEY`, `VALUESERP_API_KEY`, `PAGESPEED_API_KEY`.
6. Database — pick one:
   - **Fly Postgres (recommended for real use):**
     `fly postgres create --name rohan-seo-db --region sin`
     then `fly postgres attach rohan-seo-db`
     This sets `DATABASE_URL` as a secret automatically. Fly's URL
     starts with `postgres://`; the app normalises it to
     `postgresql+psycopg://` on startup (`app/core/db.py`).
   - **SQLite (free test only):** do nothing. The app defaults to a
     local SQLite file, but on Fly that file lives on the machine's
     ephemeral disk and **all users/data are lost on redeploy/restart**.
     Use it only to prove the deploy works.
7. `fly deploy`
8. Verify: `fly open` or open `https://<your-app>.fly.dev/health`
   → `{"status":"ok","service":"rohan-seo-tools"}`.
   Then `https://<your-app>.fly.dev/docs`.
9. Frontend: deploy it separately on Vercel or Render (see
   DEPLOY_FREE.md) with `VITE_API_URL=https://<your-app>.fly.dev`.

## Notes

- `fly.toml` sets `internal_port = 8000` and `force_https = true`;
  Fly maps public 443 → 8000 for you.
- Health check `GET /health` is in `[[http_service.checks]]`.
- No Redis/worker is configured on Fly. The backend runs crawl jobs
  synchronously when Redis is unavailable, so the deploy works
  without one. Add one later with `fly redis create` if needed.
