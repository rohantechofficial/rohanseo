# Deployment
## VPS (Ubuntu)
1. Install Docker + Docker Compose, clone repo, `cp .env.example .env` and set `SECRET_KEY`, `DATABASE_URL` (Postgres), provider keys.
2. `docker compose up -d --build`
3. SSL: `sudo certbot --nginx -d example.com` (or place certs and add `listen 443 ssl` in nginx.conf — see nginx.conf comment).
4. Migrations: `docker compose exec backend alembic upgrade head` (also run on container start).
5. Check: `curl https://example.com/health` (via nginx /api proxy — use /api/health if proxied; direct backend :8000/health).
## Notes
- Worker service runs Celery; if Redis is down, backlink analysis falls back to synchronous execution in the request.
- Backups: `pg_dump` the `db` volume nightly. Never commit `.env`.
- Rate limits: SlowAPI 200/min default; free plan 10 analyses/day, 100 bulk URLs (env-tunable).
