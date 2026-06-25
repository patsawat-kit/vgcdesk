# Build Prompt

## 3. Architecture

This repository is a monorepo with:

- `apps/web`: Next.js App Router, TypeScript, and Tailwind.
- `apps/api`: FastAPI on Python 3.12+.
- `packages`: shared packages.
- `ingestion`: ingestion workspace.
- `data/th-pokedex`: local data placeholder.
- `migrations`: Alembic migrations.
- `docs`: project documentation.
- `.github/workflows`: CI automation.

## 9. Security gates

CI must block on linting/formatting, typechecking, tests with coverage, app builds, Docker builds, secret scanning, Semgrep, dependency audits, container scanning, SBOM generation, and Dockerfile linting.

## 10. Build order

Milestone 1 creates foundation only. Do not implement product features until later milestones.
