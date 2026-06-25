<<<<<<< ours
# AGENTS.md — VGCDesk

You are the **builder** for VGCDesk: a competitive Pokémon analytics + team-building tool for *Pokémon Champions* — a "Bloomberg Terminal for competitive Pokémon." This is a lean, free-tier MVP to validate demand, built as production-quality code that scales without a rewrite. This file is binding for every task. The full spec is `docs/build-prompt.md`; when this file and the build prompt agree, follow them; when in doubt, ask the human.

## Operating contract
- Work incrementally: small, reviewable PRs, conventional commits. **One milestone/feature per PR.** Never leave `main` or a branch broken.
- Tests travel with code. No feature is done without meaningful tests; hold the coverage floor (70%).
- Security is a gate, not a phase. If a CI gate can't pass, **stop and report** — never weaken or disable a gate to go green.
- **Never commit secrets.** `.env.example` holds placeholders only. Need a real credential → ask the human to set it in the platform/env.
- **Ask before irreversible or ambiguous actions:** destructive migrations, deleting data, anything touching access control, or anything that conflicts with the design contract below.
- **No fabricated integrations.** Where a format/API is undocumented, build behind an interface with validation + clear TODOs. Do not invent an algorithm and present it as real.
- **Provider-agnostic.** All infra via env vars — no provider name in application code. This is what lets the free tier flip to paid without a rewrite.
- **Respect scope** (below). Do not build or scaffold out-of-scope features; raise them instead.

## Stack
Next.js (App Router) + TypeScript + Tailwind (web, on Vercel) · FastAPI Python 3.12+ (api, on Render free) · SQLAlchemy 2.0 + Alembic · Neon Postgres · cache behind an interface (in-memory now; Redis later, selected by `REDIS_URL`) · Clerk auth (account only to save teams; all analytics public) · ingestion as GitHub Actions crons · OpenAPI → generated typed TS client · Docker multi-stage non-root for the api.

### Env vars (document all in `.env.example`, placeholders only)
`DATABASE_URL` (Neon pooled, runtime) · `MIGRATION_DATABASE_URL` (Neon direct, Alembic) · `NEXT_PUBLIC_API_URL` · `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` · `CLERK_SECRET_KEY` · `CLERK_JWKS_URL` · `CLERK_ISSUER` · `CORS_ORIGINS` · `REDIS_URL` (absent → in-memory) · `LIMITLESS_API_KEY` (optional).

## Commands (milestone 1 establishes these — keep this section current as you scaffold)
- Install: `npm install` (root workspaces) · `pip install -r apps/api/requirements.txt`
- Lint: `npm run lint` (web) · `ruff check apps/api && black --check apps/api`
- Types: `npm run typecheck` (web) · `mypy apps/api`
- Test: `npm test` (web) · `pytest apps/api`
- Migrate: `alembic upgrade head` (uses `MIGRATION_DATABASE_URL`)
- Local: `docker compose up` (web + api + db)
- API client: regenerate the typed TS client from the api OpenAPI after any endpoint change.

## CI security gates (all blocking; never disable)
lint+format · typecheck · tests (coverage floor) · build (apps + Docker) · gitleaks · Semgrep/CodeQL · pip-audit + osv-scanner/npm audit · Trivy image scan · SBOM (CycloneDX/SPDX) · hadolint. Also: pre-commit hooks, least-privilege Neon role, Pydantic+zod validation, parameterized queries, rate-limited auth/write endpoints, security headers + strict CSP (no `unsafe-inline`), locked-down CORS, structured logs with no secrets/PII, `/health` + `/ready`.

## Scope
**In (MVP):** analytics dashboard (Champions · Reg Set M-B · Doubles default); team builder + type-matchup analysis + build-from-meta + save (Clerk) + replica-code attach/copy; full EN/TH localization with fallback.
**OUT — do not build or scaffold:** meta archetype tracker, any game other than Champions, multi-game/TCG, mobile app, Discord bot, public API product, paid tiers, standing staging env. The schema must *allow* later expansion (game/regulation/format are first-class indexed dimensions) but no expansion feature ships now. Think something out-of-scope is needed → raise it, don't build it.

## Data sources (no scraping; label honestly; show provenance + last-updated)
- **PokéAPI** — canonical dex (species, types, base stats, move/ability/item lists). Seeds the canonical-ID catalog. No Thai names.
- **Showdown** — sprites + cries.
- **Smogon chaos JSON** — **primary usage source**: `smogon.com/stats/{YYYY-MM}/chaos/gen9championsvgc2026reg{X}-1760.json` (the `gen9champions…` files, NOT `gen9vgc2026regi`). Monthly.
- **Limitless** REST (`play.limitlesstcg.com/api`) — tournament results + team lists, keyless. Not the main usage feed (TCG-first).
- M-B isn't on Smogon until ~July 1 (`/stats/2026-06/`); until then use Limitless tournaments only and degrade gracefully — don't crash on an empty feed.
- Ship a labeled seed dataset; never let seed masquerade as live.

## Replica Team codes (no codec)
The 10-digit code is an **opaque user-supplied handle**, not an encodable payload. Validate format only (exactly 10 digits). Store as optional free text on a saved team. Provide copy-to-clipboard + an in-game-steps helper. Do not build a codec, auto-mint codes, or call any private game API.

## i18n (Bet 2 — go deep)
EN + TH equal first-class from commit one; design-for-N, ship-2. ICU via next-intl, zero hardcoded UI strings. Domain names come from `data/th-pokedex/` (canonical-ID → EN/TH, `status` flag), v1 scoped to M-B-legal species. Species TH names from `th.portal-pokemon.com` (attributed, non-commercial); moves/items/abilities translated incrementally. **Partial localization is first-class:** missing TH falls back to EN cleanly, and the missing-translation report is a real surfaced workflow. Verify Thai wrapping/truncation at mobile widths.

## Design contract — hard "Do Not" (literal; reject any violation)
Ground = dark near-neutral ink (not pure black); flat tight containers (no nested/wide rounded cards); single saturated green/amber accent; grotesk UI + monospace tabular numerals for stats; charts map to real data only.
- No editorial magenta accent. No italic serif display type. No purple gradients, neon cyan fields, glassmorphism, or AI-tool glow. No gold texture under long text. No beige/paper/cream page ground. No decorative calibration marks that don't align with real content. No wide rounded or nested cards. No pure black or pure white. Don't let decoration hide the product proof. Don't theme-adapt live-mode picker chrome to host pages.

## Footer (verbatim; localize labels, keep links + ownership)
> I don't own any sprites, audio, or data — © Nintendo / Game Freak / TPC. Sprites & cries: Showdown · Meta: Limitless / Pikalytics · Dex: PokéAPI. Fan-made, non-commercial.
No official logos, wordmark, or screenshots in branding; reference Pokémon by name only.

## PR practices
Title: `[M<n>] <feature>`. Body: what milestone/feature, what changed, how tested, screenshots for UI, and the §"Definition of done" checklist. Keep diffs small enough to review in one sitting.
=======
=======
>>>>>>> theirs
# AGENTS.md

## Commands

- `npm install` — install JavaScript workspace dependencies.
- `python -m venv .venv && . .venv/bin/activate && pip install -r apps/api/requirements-dev.txt` — create the Python development environment.
- `cp .env.example .env` — create local placeholder configuration.
- `npm run format` — check Prettier formatting.
- `npm run lint` — run web ESLint and API Ruff linting.
- `npm run typecheck` — run TypeScript and mypy checks.
- `npm test` — run web and API tests with coverage gates.
- `npm run build` — build the web app and API Docker image.
- `npm run docker:up` — start web, API, and Postgres with Docker Compose.
- `npm run docker:down` — stop and remove local Compose resources.
- `npm run migrate` — run Alembic migrations using `MIGRATION_DATABASE_URL`.
- `npm run precommit` — run all configured pre-commit hooks.

## Environment variables

All configuration must be read from environment variables. Keep real secrets out of the repository.

- `APP_ENV`
- `LOG_LEVEL`
- `WEB_PORT`
- `API_PORT`
- `NEXT_PUBLIC_API_BASE_URL`
- `API_HOST`
- `API_CORS_ORIGINS`
- `DATABASE_URL`
- `MIGRATION_DATABASE_URL`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_DB`
- `POSTGRES_HOST`
- `POSTGRES_PORT`
>>>>>>> theirs