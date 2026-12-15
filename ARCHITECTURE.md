# Architecture
## Stack
Frontend React 18 + Vite + Tailwind + Chart.js + react-router-dom. Backend FastAPI + SQLAlchemy + Alembic, Pydantic validation, JWT (python-jose) + bcrypt (passlib), SlowAPI rate limiting, Celery+Redis (sync fallback). Crawler httpx + BeautifulSoup, robots.txt respected, SSRF-guarded (see below).
## Flow
Browser -> Nginx -> Frontend (static) / Backend /api -> FastAPI routers -> services -> Postgres; heavy crawls -> Celery task `run_crawl_job` -> CrawlJob/CrawlResult rows.
## SSRF / crawler safety
- Only http/https, DNS resolved and every resolved IP checked against private/reserved/loopback/link-local/multicast (`app/utils/ssrf.py`).
- 15s timeout, max 5 redirects, 5MB page cap, depth<=2, pages<=50/job, robots.txt checked, User-Agent `RohanSEO-Bot/1.0`.
## Backlink honesty
Proprietary crawler discovers links only from pages it actually crawls (seed pages). It cannot see the whole web. A complete index needs a commercial provider (Ahrefs/Majestic) via `app/services/backlink_provider.py`. Without one, `provider_not_configured` + discovered=0. DA/DR/traffic are provider metrics only — never generated.
## Database schema (PostgreSQL, see app/models.py + alembic 0001)
- **users**(id, email UNIQUE, name, password_hash bcrypt, role user|admin, is_active, plan, daily_limit, reset_token, reset_expires, created_at, updated_at)
- **websites**(id, user_id FK, domain, created_at)
- **projects**(id, user_id FK, name, domain, created_at)
- **backlinks**(id, target_domain INDEX, source_url, destination_url, anchor_text, link_type dofollow|nofollow|sponsored|ugc, status_code, is_broken, source crawled|third_party, first_seen, last_checked)
- **referring_domains**(id, target_domain INDEX, domain, link_count, country NULL unless provider, first_seen, last_checked)
- **backlink_history**(id, target_domain INDEX, date, total_backlinks, referring_domains, dofollow, nofollow, new_links, lost_links, broken_links)
- **crawl_jobs**(id, user_id FK, kind, target, status pending|running|completed|failed, pages_crawled, error, created_at, finished_at)
- **crawl_results**(id, job_id FK, url, status_code, title, links_found, created_at)
- **keywords**(id, user_id FK, keyword, domain, location, created_at)
- **ranking_history**(id, keyword_id FK, position NULL unless provider, provider, checked_at)
- **competitors**(id, user_id FK, domain, competitor_domain, created_at)
- **api_integrations**(id, provider UNIQUE, is_configured, last_error, last_checked, updated_at)
- **usage_records**(id, user_id FK, action, count, date)
- **audit_logs**(id, user_id FK, action, detail, created_at)
## API
See API.md. All /api routes except /auth/* and /health require Bearer JWT. Admin routes require role=admin.
