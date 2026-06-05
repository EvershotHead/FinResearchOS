# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build & Test Commands

```bash
# Backend tests (all)
cd backend && python3 -m pytest tests/ -v

# Run single test file
cd backend && python3 -m pytest tests/test_backtest_engine.py -v

# Run single test
cd backend && python3 -m pytest tests/test_backtest_engine.py::TestBacktestEngine::test_run_basic -v

# Frontend build
cd frontend && npm run build

# Frontend dev server
cd frontend && npm run dev

# Backend dev server
cd backend && uvicorn app.main:app --reload

# Docker compose (full stack)
docker compose up --build

# Generate all sample data
python3 scripts/generate_all_sample_data.py

# Final system check
python3 scripts/final_system_check.py --quick

# Verify sample data
python3 scripts/verify_sample_data.py

# Run demo pipeline
python3 scripts/run_demo_pipeline.py
```

## Architecture

**Monorepo**: FastAPI backend (`backend/`) + Next.js 14 frontend (`frontend/`)

### Backend Layers (4-layer architecture)

```
API Layer (app/api/) — 15 routers
  → Service Layer (app/services/)
    → Provider Layer (app/providers/)
      → Data Layer (DuckDB, CSV, JSON files)
```

**API routers** in `app/api/`: health, data_sources, analysis, factors, events, macro, portfolio, backtest, ai, workspace, automation, ops, governance, portal

**Service directories** in `app/services/`:
- `analytics/` — 30+ modules organized by lab (factor, event, macro, portfolio, backtest)
- `ai/` — providers, tools, RAG, prompts, copilot engine
- `automation/` — scheduler, task runner, jobs, workflow engine
- `workspace/` — project, notes, tasks, hypotheses, timeline, export
- `ops/` — health, metrics, logging, audit, backup, diagnostics
- `governance/` — users, permissions, API keys
- `portal/` — dashboard, search, runs, reports, settings, demo, help

**Each lab has its own**: schemas (`app/schemas/`), API router, service class, and test files.

### Frontend Structure

Next.js App Router with 19 pages in `src/app/`:
- Labs: `asset-terminal/`, `factorlab/`, `eventlab/`, `macrolab/`, `portfoliolab/`, `backtestlab/`
- AI: `copilot/`
- Productivity: `workspace/`, `workspace/[projectId]/`, `reports/`, `runs/`
- Automation: `automation/`, `automation/[taskId]/`
- System: `operations/`, `portal/`, `settings/`, `data-sources/`, `demo/`, `help/`, `search/`

Navigation in `src/components/Navigation.tsx`. Most pages call `fetch()` directly rather than using `src/lib/api.ts`.

### i18n (Internationalization)

Custom lightweight i18n using React Context (no external library):
- `src/lib/i18n.tsx` — `LocaleProvider`, `useTranslation()` hook returning `{ t, locale, setLocale }`
- `src/lib/locales/zh.ts` — Chinese translation dictionary
- `src/lib/locales/en.ts` — English translation dictionary
- Locale persisted to `localStorage` key `finresearch_locale` (default: `zh`)
- Language switcher on the Settings page

To add translated strings: add key to both `zh.ts` and `en.ts`, then use `t('section.key')` in components. All pages are `'use client'` components using `useTranslation()`.

## Key Patterns

### Adding a New Lab Module

1. Create schemas in `app/schemas/<lab>.py` (Pydantic models for request/response)
2. Create services in `app/services/<lab>/` or `app/services/analytics/<lab>_*.py`
3. Create API router in `app/api/<lab>.py`
4. Register router in `app/main.py` (import + `app.include_router()`)
5. Create tests in `tests/test_<lab>_*.py`
6. Generate sample data in `scripts/generate_<lab>_sample_data.py`

### Run Results Storage

All labs store run results **in-memory** (Python dicts), not in DuckDB. Pattern:
```python
lab_runs: dict[str, dict] = {}

@router.post("/run")
async def run_analysis(request: Request):
    result = engine.run(request.model_dump())
    lab_runs[result["run_id"]] = result
    return result
```

### NaN Handling for JSON

All engines use `clean_nan_values()` before returning results (numpy NaN/inf → None for JSON serialization). Define locally in each engine module.

### Testing Conventions

- Class-based test grouping: `class TestFeatureName`
- Synthetic data with `np.random.seed(42)` for reproducibility
- Floating-point comparisons: `abs(actual - expected) < 1e-10`
- API tests use `fastapi.testclient.TestClient` at module level

### Sample Data

CSV/JSON files in `backend/data/samples/`. Naming: `<lab>_sample_<type>.csv`. Generate with scripts in `scripts/`.

## Environment Variables

Configured in `backend/app/core/config.py` via pydantic-settings:
- `TUSHARE_TOKEN` — Optional, for Tushare API
- `DATABASE_URL` — DuckDB path (default: `duckdb:///./data/finresearch.db`)
- `CORS_ORIGINS` — JSON array (default: `["http://localhost:3000"]`)
- `DATA_DIR`, `SAMPLE_DATA_DIR`, `UPLOAD_DIR`, `REPORT_OUTPUT_DIR` — File paths

Frontend uses `NEXT_PUBLIC_API_URL` (default: `http://localhost:8000`).

## Dependencies

Backend: FastAPI, pandas, numpy, scipy, duckdb, pydantic-settings, tushare, akshare
Frontend: Next.js 14, React 18, Tailwind CSS, TypeScript

## Current Status

**v1.0.0 Final Capstone Release** — 13 modules, 574 tests.

Completed: DataHub, Asset Terminal, FactorLab, EventLab, MacroLab, PortfolioLab, BacktestLab, AICopilot, Research Workspace, Automation Center, Operations Center, Unified Portal.
