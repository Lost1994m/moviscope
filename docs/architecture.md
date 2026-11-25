# MOVISCOPE architecture and roadmap

## Product boundaries

- MOVISCOPE — “Discover. Explore. Watch.” — presents movie metadata and
  official trailers. It does not host full-length copyrighted video.
- Public viewing options come only from verified partners and administrator-
  approved links. Paid placements must be labelled and must not be presented as
  organic rankings.
- Partner users can manage only their own verified sites, links, subscriptions,
  and analytics. Administrative functions use role-based authorization.
- The initial architecture is a modular monolith. The Next.js web application
  calls a Django REST API; PostgreSQL is the source of truth, Redis backs
  caching and Celery tasks.

## Logical data relationships

This is the planned domain model, not a claim that all entities already exist
in the database. Keep financial and moderation history immutable; use soft
deletion for user-facing records where appropriate.

```mermaid
erDiagram
    USER ||--o| USER_PROFILE : has
    USER }o--o{ ROLE : assigned
    ROLE }o--o{ PERMISSION : grants
    CONTENT ||--o{ CONTENT_TRANSLATION : translated_as
    CONTENT }o--o{ GENRE : categorized_as
    CONTENT ||--o{ TRAILER : promotes
    CONTENT ||--o{ SEASON : contains
    SEASON ||--o{ EPISODE : contains
    CONTENT }o--o{ PERSON : credits
    PARTNER ||--o{ PARTNER_SITE : owns
    PARTNER ||--o{ PARTNER_MEMBER : includes
    PARTNER_SITE ||--o{ PARTNER_LINK : submits
    CONTENT ||--o{ PARTNER_LINK : linked_to
    PARTNER ||--o{ SUBSCRIPTION : purchases
    PLAN ||--o{ SUBSCRIPTION : defines
    SUBSCRIPTION ||--o{ PAYMENT : paid_by
    PARTNER_LINK ||--o{ LINK_CLICK : records
    USER }o--o{ CONTENT : favorites_and_rates
    USER ||--o{ WATCHLIST : creates
    WATCHLIST ||--o{ WATCHLIST_ITEM : contains
    AD_CAMPAIGN ||--o{ AD_CREATIVE : uses
    AD_CAMPAIGN ||--o{ AD_EVENT : records
```

Core records will have explicit ownership, constraints, timestamps, and indexes.
Payment webhook processing must be signed, idempotent, and transactional.

## MOVISCOPE API outline

All API routes are versioned under `/api/v1/`. The current health endpoint at
`/api/health/` is infrastructure-only and is not part of the future public API.

| Area | Planned endpoints | Access |
| --- | --- | --- |
| Catalog | `GET /api/v1/contents`, `GET /api/v1/contents/{slug}`, `GET /api/v1/genres` | Public, paginated |
| Identity | `GET /api/v1/auth/csrf`, `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET/DELETE /api/v1/auth/me` | CSRF-protected session |
| User library | `/api/v1/favorites`, `/api/v1/watchlists`, `PUT /api/v1/ratings/{slug}` | Account |
| Partner | `/api/v1/partner/me`, `/api/v1/partner/sites`, `/api/v1/partner/links` | Partner-scoped |
| Billing | `/partner/plans`, `/partner/subscriptions`, payment callbacks | Partner / signed provider |
| Admin | `/admin/contents`, `/admin/moderation`, `/admin/partners` | Permission-scoped |
| Ads | `/ads/placements`, `/admin/campaigns` | Public read / admin write |

Use server-side validation, pagination, explicit permissions, and stable error
responses. A payment return URL never activates a subscription; only a verified
provider callback can do so.

## Repository layout

```text
frontend/                 Next.js public and dashboard applications
  src/app/                App Router routes and layouts
backend/                  Django REST API and Celery application
  config/                 Settings, URLs, and task queue setup
  core/                   Shared infrastructure and health endpoint
docs/                     Architecture and operational documentation
docker-compose.yml        Local frontend, API, database, cache, worker
.env.example              Local environment variable template
```

Keep catalog, accounts, partners, billing, advertising, moderation, and
analytics in separate Django apps as those phases are implemented. Avoid
premature microservices and avoid putting business rules in React components.

## Roadmap

1. **Foundation — implemented:** repository layout, Compose stack, SQLite local
   option, API health endpoint, migrations and architecture plan.
2. **Design and localization — initial implementation:** 10 locale routes,
   responsive shell, manual language selection, edge-country suggestion and
   Arabic RTL. Reviewed catalogue translations are entered in Django Admin.
3. **Public catalog — implemented:** server-paginated search and filters,
   localized details, authorized YouTube embeds, series seasons/episodes,
   partner-link display, empty states and locale-aware metadata.
4. **Accounts — core implemented:** password-hashed sign-up/sign-in, CSRF-
   protected sessions, favorites, ratings and watchlists APIs. Email
   verification and social login remain outstanding.
5. **Partner operations — partial:** partner/site registration, admin
   verification and approval, link submission/moderation and basic status
   counts. Payment automation, detailed analytics, team management, verification
   challenges and notifications remain outstanding.
6. **Billing and advertising — not implemented:** provider adapters, verified
   Click/Payme webhooks, invoices, campaigns and event reporting remain work.
7. **Administration — catalog and partner moderation implemented:** Django
   Admin covers core catalogue, translation, partner, subscription, link and
   moderation records. Granular roles, MFA, audit reporting and commercial
   dashboards remain outstanding.
8. **Launch readiness — not complete:** deployment-specific security, email,
   payment and recovery work requires the eventual hosting environment.

Each phase needs its own tests and operational checks before the next phase.

## Technical risks and controls

- **Copyright and link safety:** accept only authorized trailers; verify partner
  sites, validate external URLs, moderate links, and never auto-redirect users.
- **Payment correctness:** verify provider signatures, enforce idempotency, and
  activate subscriptions only after a confirmed backend callback.
- **Tenant isolation:** scope every partner query and analytics result to the
  authenticated partner; cover this with authorization tests.
- **International content:** store reviewed translations separately, support
  fallback rules explicitly, and avoid publishing empty localized pages.
- **Privacy and analytics:** minimize personal data, define retention and
  consent behavior, and avoid collecting precise location.
- **Operational security:** production secrets must come from a secret manager
  or deployment environment; require HTTPS, rate limits, secure uploads,
  backups, monitoring, and admin MFA before launch.
- **Scale and abuse:** paginate and index catalog queries, cache safe reads,
  move slow work to Celery, and detect fraudulent click traffic.

The included Compose stack is for local development, not production. Before
public deployment, replace development credentials, disable Django debug mode,
configure TLS, static/media storage and a CDN, and add production-grade
monitoring and secret management.

## Brand and canonical origin

The public wordmark, localized slogan and Django Admin branding use MOVISCOPE.
Set `NEXT_PUBLIC_SITE_URL` before building for deployment; Next.js metadata,
canonical links, `robots.txt` and `sitemap.xml` use that origin. The production
example `https://moviscope.com` is not a claim that the domain is registered.
In production, middleware redirects requests on noncanonical hostnames to a
configured public HTTPS origin; local and HTTP origins do not trigger it. No
domain is assumed to be registered or routed to the application.

The existing PostgreSQL database name and Compose named volumes retain their
`trailer_uz` identifiers to avoid silently creating a new database or losing
access to existing local data. Changing these identifiers requires a separate
data-preserving migration.
