# Build Prompt — VGCDesk MVP ("Test the Waters")

> Paste this as the initial instruction to an autonomous coding agent (Claude Code, Cursor, etc.). It is a contract, not a wish list: commit to the scope, the free-tier targets, the security gates, and the design constraints, and surface questions instead of guessing. *VGCDesk* is the working name (pending your trademark/domain/handle check).

---

## 0. Operating contract

You are a senior full-stack engineer building **VGCDesk**, a competitive Pokémon analytics and team-building tool for *Pokémon Champions* — a "Bloomberg Terminal for competitive Pokémon." This is a lean MVP to validate demand, deployed entirely on free tiers, but built as production-quality code that scales without a rewrite.

Rules for the whole build:

1. **Work incrementally.** Small, reviewable commits (conventional commits). Keep CI green at every step; never end a session with a broken tree.
2. **Tests travel with code.** No feature is done without tests.
3. **Security is a gate, not a phase** (§9). If a gate can't pass, stop and report — never weaken or disable it to go green.
4. **Never commit secrets.** `.env.example` with placeholders only. Need a real credential → ask the human to set it in the environment.
5. **Ask before irreversible or ambiguous actions** (destructive migrations, deleting data, anything touching access control, or anything that conflicts with §8).
6. **Honor the design contract literally** (§8.2 is a hard Do-Not list). Feature seems to require breaking it → raise the conflict, don't override.
7. **No fabricated integrations.** Where a format/API is undocumented (§7), build behind an interface with validation and clear TODOs. Do not invent an algorithm and present it as real.
8. **Provider-agnostic.** All infra reached via env vars (`DATABASE_URL`, `REDIS_URL`, auth keys, CORS origins). No provider name in application code — this is what lets the free tier flip to paid later without a rewrite.

State your plan before large changes; report progress against §10.

---

## 1. MVP thesis & scope discipline

VGCDesk wins on two bets — build the MVP so both are obviously better than existing tools (Pikalytics, Limitless), which feel like clunky spreadsheets:

- **Bet 1 — Workflow depth.** The team-builder is the hero. Drafting, type-matchup analysis, building from the live meta, saving, and grabbing the in-game code should feel fast, modern, and mobile-flawless.
- **Bet 2 — Thai-first localization.** First-class EN + TH from the first commit — UI *and* Pokémon/move/item/ability names — with the architecture ready for more languages.

**In scope (MVP):** analytics dashboard (§5), team builder & workflow (§6), full EN/TH localization (§7-i18n), public analytics with optional accounts for saving teams.

**Explicitly OUT of scope (do not build, do not scaffold for):** meta archetype tracker (Phase 2), any game other than Champions, multi-game/TCG support, mobile app, Discord bot, public API product, paid tiers, a standing staging environment. If you think something out-of-scope is needed, raise it — don't build it.

The schema and adapters must *allow* later expansion (§3) without being a rewrite, but no expansion feature ships in the MVP.

---

## 2. Tech stack — free-tier profile

| Component | Choice | Notes |
|---|---|---|
| Frontend | **Next.js (App Router) + TypeScript + Tailwind** on **Vercel (Hobby, free)** | SSR/ISR for SEO; no sleep; CDN |
| i18n | **next-intl** (ICU MessageFormat) | per-locale routing, type-safe keys |
| Charts | **Recharts** (or visx) | composable, restrained |
| Backend | **FastAPI (Python 3.12+)** on **Render (free web service)** | spins down after 15 min idle → 30–60s cold start; acceptable for validation only |
| ORM / migrations | **SQLAlchemy 2.0 + Alembic** | JSONB for flexible set data |
| Database | **Neon (free)** Postgres | persistent, never expires, scale-to-zero. **Do NOT use Render free Postgres (30-day deletion).** |
| Cache | **Omit for MVP** — in-memory behind a cache interface | `REDIS_URL` absent → in-memory impl; never a hard dependency on the read path |
| Auth | **Clerk (free)** | account required ONLY to save teams; all analytics public/unauthenticated; FastAPI verifies Clerk JWT via JWKS |
| Ingestion | **GitHub Actions scheduled workflows** | Render workers/cron aren't free; GH Actions cron fits the cadence |
| Contract | **OpenAPI → generated typed TS client** | frontend never hand-writes request types |
| Container | Docker, multi-stage, non-root | for the FastAPI service |

**Cost target: ~$0/month.** Flip-back to paid (Render Blueprint) is connection-string + manifest changes, no rewrite.

**Canonical env var names** (the human provisions these; `.env.example` documents all of them with placeholders, never real values):
`DATABASE_URL` (Neon pooled — app runtime) · `MIGRATION_DATABASE_URL` (Neon direct — Alembic; the pooler's transaction mode breaks migration tooling) · `NEXT_PUBLIC_API_URL` (Render API base) · `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` (public) · `CLERK_SECRET_KEY` · `CLERK_JWKS_URL` + `CLERK_ISSUER` (FastAPI verifies Clerk JWTs) · `CORS_ORIGINS` · `REDIS_URL` (absent in MVP → in-memory cache) · `LIMITLESS_API_KEY` (optional; ingestion works keyless).

---

## 3. Architecture & repo layout

Monorepo, contract-first, expansion-ready.

```
vgcdesk/
├─ apps/
│  ├─ web/                 # Next.js (Vercel)
│  └─ api/                 # FastAPI (Render)
├─ packages/
│  ├─ api-client/          # generated TS client from api OpenAPI
│  └─ shared-types/        # locales, enums
├─ ingestion/              # source adapters + normalization (run by GH Actions)
├─ data/
│  └─ th-pokedex/          # Thai localization dataset (source of truth for TH names; see §7b)
├─ infra/
│  ├─ docker/              # Dockerfile(s)
│  └─ ci/                  # CI + security policies
├─ migrations/             # Alembic
├─ .github/workflows/      # CI + ingestion crons
├─ docs/                   # ADRs, SECURITY.md, runbook
├─ .env.example
└─ README.md
```

**Expansion-ready schema (build now, even though MVP is Champions-only):**
- Usage rows carry `game`, `regulation`, `format`, `source`, `snapshot_date` as first-class, indexed columns. MVP only populates `game = champions`, `regulation = M-B`, `format = doubles`, but the dimensions exist so adding formats/games later is data, not migration-churn.
- A **canonical-ID catalog** with per-locale display-name tables for species / moves / items / abilities / natures. This single structure is load-bearing for three things at once: cross-source name reconciliation (§4), i18n (§7), and display.
- Teams store `{ team_data, replica_code? }` (§7).
- Cache behind one interface, two impls (in-memory now, Redis later) selected by `REDIS_URL`.

Frontend talks to backend only through the generated client. Ingestion writes to Postgres; the API reads pre-computed aggregates.

---

## 4. Data sources & ingestion

**Four attributed sources, no scraping. Label sources honestly in the UI** ("tournament usage" vs "Showdown ladder usage") and always show "last updated".

*Static / catalog (the canonical-ID catalog and assets):*
1. **PokéAPI** (`pokeapi.co`) — canonical dex data: species, types, base stats, and the move/ability/item/nature lists. Seeds the canonical-ID catalog (§3). Carries names in several languages but **not Thai**, so it provides EN/JA/KO scaffolding only.
2. **Pokémon Showdown** (`play.pokemonshowdown.com`, `@pkmn` data) — sprites and cries, plus a useful structured-data cross-reference.

*Usage / results:*
3. **Smogon** monthly usage — **primary usage source for Champions.** Ingest the **chaos JSON**, not the `.txt`:
   `smogon.com/stats/{YYYY-MM}/chaos/gen9championsvgc2026reg{X}-1760.json`
   Use the **`gen9champions…`** files — NOT `gen9vgc2026regi`, which is the Scarlet/Violet ladder. Monthly cadence (~1st of the following month).
4. **Limitless** public REST API (`play.limitlesstcg.com/api`) — tournament results and team lists. Limitless is TCG-first, so use it for tournament data, not as the main usage feed. **Works keyless;** the `/decks` endpoint needs a key reserved for live public-facing projects — defer applying until post-launch. Continuous cadence; poll a few times daily.

**Required behavior:**
- **Source-adapter pattern** in `ingestion/`: each source implements its interface (fetch raw → normalize → idempotent upsert). Normalize species/move/item/ability naming into the canonical catalog (§3).
- Reconcile cadence mismatch (Smogon monthly vs Limitless continuous) at ingestion.
- **M-B not yet on Smogon at launch:** the first M-B chaos file publishes ~July 1 in `/stats/2026-06/`. Until then, M-B usage = Limitless tournaments only. Handle the gap gracefully (show what exists, label it, don't crash).
- Ship a labeled **seed dataset** so the UI is fully demonstrable before live data is wired. Never let seed data masquerade as live — show provenance.
- Run as **GitHub Actions** crons (monthly Smogon job; periodic Limitless job; one-off PokéAPI/Showdown catalog sync) connecting to Neon via the `DATABASE_URL` repo secret. Respect source ToS/rate limits.

---

## 5. Analytics Dashboard (MVP feature)

Default view: **Champions · Regulation Set M-B · Doubles** (regulation + format are switchable filters; default to newest, keep prior queryable).

- Live feed of most-used Pokémon with usage %, and per-Pokémon detail: usage trend over time, top moves / items / abilities / natures / Tera types, common EV spreads, and common partners.
- Each data point labeled by source (Limitless tournament vs Smogon ladder) with last-updated.
- Charts map to real values only (see §8.2). Mobile-flawless; dense but legible.

---

## 6. Team Builder & Workflow (MVP HERO feature — go deep here)

This is Bet 1. Make it the most pleasant team-builder in the scene.

- **Draft a team of 6** from scratch or seeded from a top meta team pulled from the analytics.
- **Type-matchup analysis**, live as the team changes: offensive coverage and defensive weakness/resistance grid across all 6, with clear visual flags for shared weaknesses and coverage gaps.
- **Build-from-meta flow:** from any analytics view, "send to builder" with the meta set pre-filled (moves/item/ability/nature/EVs), editable.
- **Save teams** (requires a Clerk account; everything else works logged-out). List, rename, duplicate, delete own teams.
- **Replica code** attach + copy (see §7).
- Workflow polish is the differentiator: keyboard-friendly, no full-page reloads on edits, instant matchup recompute, flawless on mobile, and fully localized (set names, type names, ability/item names in TH too).

---

## 7. Replica Team codes (opaque handle — no codec)

Verified facts: *Pokémon Champions* is released and is the official VGC platform; legality is governed by rotating Regulation Sets; teams are shared via **Replica Teams** — a player pastes a **10-digit Team ID** in-game (Training → Replica Teams → Build Teams using Team IDs), which configures a slot to match another player's sets.

**Design (do not deviate):**
- The 10-digit code is an **opaque, user-supplied handle**, not an encodable payload. 10 digits cannot encode a 6-Pokémon build; the team data lives on TPC servers. **Do not** build a codec, do not auto-mint codes, do not call any private game API.
- Store `replica_code?` as optional free text attached to a saved team. Validate format only: **exactly 10 digits**; reject malformed input with clear UX.
- Provide polished **copy-to-clipboard** and an "how to use this in-game" helper. Label codes clearly as in-game references.
- Any "resolve a code → team" feature stays disabled/experimental and may only be fed by public, attributed community catalogs. Revisit only if TPC ships an official team API.

---

## 7b. Internationalization (MVP HERO feature — go deep here)

This is Bet 2. EN + TH are equal first-class locales from commit one; architecture is **design-for-N, ship-2** (JA/KO are the planned next adds — don't build them, don't block them).

- ICU MessageFormat via next-intl. **Zero hardcoded UI strings** — all from catalogs.
- Domain-data localization comes from the **`data/th-pokedex/` dataset** (§3), which is the source of truth for the per-locale name tables, keyed by canonical ID.
  - **Species TH names:** sourced (with attribution, non-commercial) from the official Thai portal `th.portal-pokemon.com`. PokéAPI has no Thai, so this is the only species-name source.
  - **Moves / items / abilities / natures:** no bulk TH source exists; these are translated **incrementally** by the owner/community over time.
- **Partial localization is a first-class behavior, not an error state.** Any term without a TH entry falls back to its EN name cleanly, and the **missing-translation report** is a real, surfaced workflow (a page/endpoint listing untranslated terms by category and frequency) so gaps can be filled steadily. This fallback-and-report loop is core to Bet 2 — build it well.
- **Dataset scope v1 = species legal in Regulation Set M-B only** (bounds the manual work). Entry shape: canonical ID, EN name, TH name, optional phonetic romanization, `status` (`verified` | `missing`). Structure it so it could be open-sourced as a standalone "Thai Pokédex" later.
- Locale-prefixed routing (`/en`, `/th`), persisted preference; switching locale must not lose page state or cause layout shift, and must update domain names, not just chrome.
- Pick a UI font with strong **Thai-script coverage** (e.g., a Noto Sans Thai pairing). Thai has no inter-word spaces and different line-breaking — verify wrapping, truncation, and chart/axis labels in TH at mobile widths, not just EN.
- Locale-aware number/percent/date formatting.

---

## 8. Design system

Target: a **Bloomberg Terminal for competitive Pokémon** — information-dense, fast, confident, data-first, mobile-flawless. The data is the product; chrome stays out of the way.

### 8.1 Positive direction
- **Ground:** dark, near-neutral ink/charcoal (terminal feel). Not pure black.
- **Surfaces:** flat, tight containers separated by spacing and hairline rules — not stacked/nested cards. Modest, consistent radius.
- **Accent:** a single high-signal accent (a confident saturated green or amber) for live/active/positive states, used sparingly.
- **Type:** clean grotesk/sans for UI; **monospace with tabular numerals** for stats, percentages, and codes (terminal cue + aligned numeric columns). Strong Thai coverage required.
- **Data viz:** restrained and honest; axes/ticks/gridlines map to real values.
- **Motion:** subtle, functional, fast. No decorative glow.

### 8.2 Hard "Do Not" constraints (literal)
- No editorial magenta as a brand accent.
- No italic serif display typography.
- No purple gradients, neon cyan fields, glassmorphism, or generic AI-tool glow.
- No gold texture under long text.
- No beige, paper, or cream as the page ground.
- No decorative calibration marks that don't align with real content.
- No wide rounded cards or nested cards.
- No pure black or pure white.
- Do not let the visual system hide the product proof (don't let decoration obscure real data).
- Do not theme-adapt live-mode picker chrome to match arbitrary host pages — keep it consistent and self-owned.

A strict **CSP** (no `unsafe-inline`) both hardens the app and reinforces this clean aesthetic.

### 8.3 Required footer / attribution (verbatim)
Render this disclaimer in the site footer (localize the labels, keep the links and ownership statement intact):

> I don't own any sprites, audio, or data — © Nintendo / Game Freak / TPC. Sprites & cries: [Showdown](https://play.pokemonshowdown.com/) · Meta: [Limitless](https://play.limitlesstcg.com/) / [Pikalytics](https://www.pikalytics.com/) · Dex: [PokéAPI](https://pokeapi.co/). Fan-made, non-commercial.

Include a dynamic "Meta: {date}" reflecting the latest usage snapshot. Do not use official logos, the Pokémon wordmark, or game screenshots in branding; reference Pokémon by name only (nominative use).

---

## 9. DevSecOps gates (MVP-scaled, all free, all blocking)

Run in GitHub Actions on every PR; a failing gate blocks merge.

1. **Lint + format** — ESLint/Prettier (web), Ruff/Black (api).
2. **Type check** — `tsc --noEmit` (web), `mypy` (api).
3. **Tests** — unit + integration pass; coverage floor 70% (documented).
4. **Build** — both apps + Docker image build.
5. **Secret scanning** — `gitleaks`; any finding fails.
6. **SAST** — Semgrep (or CodeQL); no new high/critical.
7. **SCA** — `pip-audit` (api) + `osv-scanner`/`npm audit` (web); block on high/critical CVEs (tracked allowlist for justified exceptions).
8. **Container scan** — Trivy on the image.
9. **SBOM** — CycloneDX/SPDX as a build artifact.
10. **Dockerfile lint** — hadolint.

Also: pre-commit hooks (format/lint/gitleaks); 12-factor env config; least-privilege Neon DB user; Pydantic + zod input validation; parameterized queries (ORM); rate-limit auth/write endpoints; security headers (CSP/HSTS/`X-Content-Type-Options`/`Referrer-Policy`/frame protections); locked-down CORS; structured logs with no secrets/PII; `/health` + `/ready`. **DAST = manual OWASP ZAP baseline against a Vercel/Render preview** (no standing staging env in the MVP). Document the threat model in `docs/SECURITY.md`.

---

## 9b. Non-functional

- **Performance:** precompute aggregates in ingestion so the request path is indexed point-reads (critical on Neon's scale-to-zero). Use ISR/streaming; lazy-load charts. Show a clear loading state for the first backend call (free backend may be cold-starting) — never let a cold start look like a crash.
- **Accessibility:** WCAG 2.1 AA — contrast (the non-pure-black ground must still pass), keyboard nav, focus states, ARIA on charts, screen-reader-sane data tables behind visualizations.
- **Reliability:** graceful degradation when a source is stale or missing (e.g., M-B before the Smogon file lands) — show last-updated, don't crash.
- **Privacy:** minimal user data; never in URLs or logs.

---

## 10. Build order

1. **Foundation** — monorepo, Docker, `.env.example`, GitHub Actions CI with all §9 gates wired, pre-commit hooks, health checks. Provider-agnostic config.
2. **Data + contract** — expansion-ready schema + Alembic, canonical catalog, source adapters + labeled seed dataset, FastAPI read endpoints, generated TS client, GH Actions ingestion crons.
3. **i18n core** — EN/TH catalogs, per-locale name tables, locale routing + toggle, Thai typography verified at mobile widths.
4. **Analytics dashboard** (§5) on seed data, then live adapters.
5. **Team builder & workflow** (§6) + replica-code attach/copy (§7) + Clerk save.
6. **Polish** — performance, accessibility pass, mobile + Thai-string pass, manual ZAP.

Each milestone ends green, tested, with a short progress note.

---

## 11. Definition of done (per feature)

- Tests written and passing; coverage floor held.
- All §9 gates green (none disabled).
- EN **and** TH both render correctly; no missing translation keys.
- Mobile layout verified at narrow widths in both locales.
- No §8.2 violations.
- Secrets clean; `.env.example` and any ADR updated.

---

## 12. Pre-flight TODOs for the human (ask me, don't guess)

1. ✅ **VGCDesk** confirmed clear.
2. **Compile the Regulation Set M-B legal species list** from a reliable source (official regulation announcement / Victory Road / Limitless) — this is the scope spine for both the analytics and the `data/th-pokedex/` v1 dataset.
3. **Provision** Neon (DB), Vercel (web), Render (api), Clerk (auth) per the provisioning runbook; set GitHub Actions secrets and app env vars (names in §2). The agent can build locally against docker-compose Postgres + Clerk dev keys before these exist.
4. **Limitless `/decks` key:** deferred — ingestion runs keyless for the MVP; apply post-launch if needed.
5. Confirm acceptable use of `th.portal-pokemon.com` species names (reference-and-compile with attribution, non-commercial).
