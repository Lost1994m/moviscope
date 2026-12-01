# MOVISCOPE

MOVISCOPE — “Discover. Explore. Watch.” — is a multilingual movie and series
discovery platform. It lists catalogue metadata, embeds authorized YouTube
trailers, and displays only moderated partner links to legal viewing options.
It does not host full-length copyrighted video.

## What works now

- Responsive, localized public pages in English, Uzbek, Russian, Turkish,
  Arabic (RTL), Spanish, French, German, Simplified Chinese and Hindi.
- Locale-prefixed home, catalogue, movie, series, account and partner pages.
- Search, genre/year/type filters, sorting and server-side pagination against
  the Django API. If the API is unreachable, the frontend shows clearly labelled
  fictional demo titles without writing them to the database.
- Django admin content and translation management, official YouTube trailer
  validation, genres, seasons/episodes, partners, subscriptions and moderation.
- Email/password registration and login, secure session cookies and CSRF checks,
  favorites, ratings and watchlists APIs.
- Partner account/site registration and viewing-link submission. Public detail
  pages show only links belonging to verified sites with an active subscription
  and approved moderation status. Sponsored links are labelled.
- PostgreSQL/Redis/Celery Docker Compose setup. Local development can use SQLite
  without Docker.

See [the architecture and current roadmap](docs/architecture.md) for what is
implemented and what remains.

## Run locally without Docker (Windows)

Use the Python interpreter selected in VS Code, or any Python 3.12+ install.

1. Start the API and apply migrations:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   $env:DJANGO_DEBUG = "1"
   $env:DJANGO_SECRET_KEY = "local-development-only-change-before-deployment"
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py createsuperuser
   .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
   ```

2. In a second terminal, start the website:

   ```powershell
   cd frontend
   npm install
   $env:NEXT_PUBLIC_API_BASE_URL = "http://localhost:8000/api"
   $env:API_INTERNAL_BASE_URL = "http://localhost:8000/api"
   npm run dev
   ```

3. Open <http://localhost:3000>. The Django administration panel is at
   <http://localhost:8000/admin/>.

Add reviewed translations and publish real content through Django Admin. A
partner needs admin approval, a verified site, and an active subscription before
submitting viewing links. Subscription payment is not automated yet.

To preview the interface without entering catalogue content manually, you may
run `.\.venv\Scripts\python.exe manage.py seed_demo`. It creates one fictional
record prominently labelled as demo content. The command is never run
automatically, and the demo record is not real film metadata. The frontend also
has a small in-memory demo catalogue that is used only while the API is
unreachable; it does not replace or modify database content.

## Run with Docker Compose

Install Docker Desktop, copy `.env.example` to `.env`, replace the local
development values, then run:

```powershell
docker compose -f docker-compose.yml up --build
```

The site is at <http://localhost:3000> and the API health check at
<http://localhost:8000/api/health/>. Stop with
`docker compose -f docker-compose.yml down`. Do not add `-v` unless you
intentionally want to delete the local database volume.

## Tests

```powershell
cd backend
$env:DJANGO_DEBUG = "1"
$env:DJANGO_SECRET_KEY = "local-test-only-secret"
.\.venv\Scripts\python.exe manage.py test core catalog

cd ..\frontend
npm run typecheck
npm run lint
npm run build
```

## Before public deployment

Domain registration and hosting are intentionally left to the project owner.
The canonical origin used by metadata, canonical links, `robots.txt` and
`sitemap.xml` comes from `NEXT_PUBLIC_SITE_URL`. Keep it at
`http://localhost:3000` locally. Before a production build, set it to the
registered and configured origin, for example `https://moviscope.com`; this is
only an example and does not imply that the domain is available or owned.
In production, requests on other hostnames are permanently redirected to that
HTTPS canonical host. This behavior stays disabled for local and HTTP origins.
Configure `DJANGO_ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS` and the Django secret
for the selected deployment as well. No domain redirects are configured.

Before public deployment, use HTTPS, PostgreSQL and managed Redis, configure
email verification, backups and monitoring, and test payment webhooks.
Click/Payme processing, automated billing, advertising campaigns, advanced
analytics, admin MFA, email verification, social login and full production
hardening are not implemented. Existing `trailer_uz` PostgreSQL database
identifiers and Compose volume names are retained for compatibility; rename
them only as a separate planned data migration.

## Deploy with Supabase, Render and Vercel

The existing Render Docker service uses `backend/Dockerfile` and is connected
to this GitHub repository. The container runs migrations, collects Django
static files, and starts Gunicorn. In Render, set `DATABASE_URL` to the
Supabase project's **Session pooler** connection URI. Keep the database
password private. Production startup intentionally fails if neither
`DATABASE_URL` nor `POSTGRES_HOST` is configured; it will not silently use
ephemeral SQLite storage.

In Vercel, import the same repository and set **Root Directory** to `frontend`.
After Render is available, set these Vercel environment variables for
Production:

- `NEXT_PUBLIC_API_BASE_URL` = `/api`
- `API_INTERNAL_BASE_URL` = `https://<your-render-host>/api`
- `API_PROXY_BASE_URL` = `https://<your-render-host>`
- `NEXT_PUBLIC_SITE_URL` = `https://<your-vercel-domain>`

Redeploy Vercel after saving them. In Render, set both
`CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` to
`https://<your-vercel-domain>` (include any custom production domain), then
redeploy the API. The Vercel rewrite proxies browser `/api/*` requests to
Render, keeping authentication cookies same-origin.

### Create the initial Django admin once

The Render Docker startup can create one Django superuser without an interactive
Shell. In the Render service's Environment settings, temporarily add:

- `DJANGO_BOOTSTRAP_ADMIN_ONCE` = `1`
- `DJANGO_BOOTSTRAP_ADMIN_USERNAME` = the admin login
- `DJANGO_BOOTSTRAP_ADMIN_EMAIL` = the admin email
- `DJANGO_BOOTSTRAP_ADMIN_PASSWORD` = a strong password stored as a Render secret

Generate and enter the password directly in Render; do not put it in source
files, commit it, or send it in chat. Save the settings and deploy the service.
Migrations run first, then the bootstrap command creates the account. The
database records a completion marker, so later starts skip bootstrap; an
existing superuser is not recreated or given a new password. A conflicting
non-admin username or invalid password fails startup explicitly.

After the deploy succeeds, remove all four temporary variables from Render and
deploy once more. The container also unsets them before starting Gunicorn.
Then open `https://<your-render-host>/admin/` and sign in with the credentials
you entered directly in Render.
