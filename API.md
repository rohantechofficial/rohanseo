# API Documentation — base `/api`, auth: `Authorization: Bearer <JWT>`
## Auth
- POST /auth/register {name,email,password} -> user (first user = admin)
- POST /auth/login {email,password} -> {access_token, refresh_token}
- POST /auth/refresh {refresh_token}
- POST /auth/forgot-password {email} (generic reply, no enumeration)
- POST /auth/reset-password {token,new_password}
- GET /auth/me
## Dashboard / Users
- GET /dashboard/summary?domain= — totals, growth, link_attributes, recent (collected data only, 0 when none)
- GET /dashboard/history — crawl jobs
- GET /users/me/projects, POST /users/me/projects, PATCH /users/me
## Backlinks
- POST /backlinks/analyze {domain} — verifies target, seed-crawls, queries provider if configured; returns total_discovered + provider status
- GET /backlinks/{domain}?page=&per_page=
- GET /backlinks/{domain}/export.csv
## Referring / Competitors / Broken / Authority
- GET /referring-domains/{domain}
- POST /competitors/compare {domain, competitors[]}
- POST /broken-links/check {domain}
- GET /authority/{domain} — `provider_not_configured` + da/dr null unless Moz/Ahrefs/Majestic key set
## SEO / Bulk / Keywords / Internal / Reports
- POST /seo/analyze {url} — title, meta, h1/h2, alt, canonical, robots meta, https, internal/external links, status, JSON-LD, recommendations; pagespeed only if PAGESPEED_API_KEY set
- POST /bulk/check {urls[]} (max 100 free), POST /bulk/upload (CSV file), GET /bulk/{job_id}/export.csv
- GET /keywords, POST /keywords, DELETE /keywords/{id}, POST /keywords/{id}/check (SERP API only; `provider_not_configured` without key — Google is never scraped), GET /keywords/{id}/history
- POST /internal-links/crawl {url} — depth<=2, max 50 pages; broken + orphan candidates in crawled scope
- GET /reports, POST /reports/generate {domain}
## Admin (role=admin)
- GET /admin/users, PATCH /admin/users/{id}, GET /admin/jobs, GET /admin/analytics, GET/PUT /admin/settings, GET /admin/api-errors
## Errors
401 unauthenticated, 403 admin-only, 400 validation/SSRF-blocked, 429 daily/rate limit, 502 fetch failed. Provider-missing is a 200 body with `error:"provider_not_configured"`, not fake data.
