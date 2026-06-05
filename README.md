# FinResearchOS

<p align="center">
  <strong>Financial Research Operating System</strong><br>
  A comprehensive platform for asset analysis, risk metrics, and investment research.
</p>

<p align="center">
  <a href="README_zh.md">中文文档</a> | <strong>English</strong>
</p>

---

## Features

| Module | Description |
|--------|-------------|
| **Asset Terminal** | Single asset analysis with returns, volatility, Sharpe, VaR, CVaR |
| **FactorLab** | Multi-factor research — IC analysis, group backtest, long-short evaluation |
| **EventLab** | Event study — AAR/CAAR, significance tests, group heterogeneity |
| **MacroLab** | Macro analysis — scoring, regime identification, rotation signals |
| **PortfolioLab** | Portfolio optimization, risk analysis, stress testing, attribution |
| **BacktestLab** | Strategy backtesting with 5+ strategies, transaction costs, sensitivity |
| **AICopilot** | AI assistant with tool calling, RAG knowledge base, cross-module diagnosis |
| **Workspace** | Research project management with notes, tasks, hypotheses, templates |
| **Automation** | Scheduled tasks, workflow pipelines, notifications |
| **Operations** | Health monitoring, metrics, logs, audit, backups, diagnostics |
| **Portal** | Unified dashboard with global search, run/report center, demo mode |
| **Data Sources** | CSV upload, Tushare API, AKShare integration |

## Quick Start

### Docker Compose (Recommended)

```bash
cp .env.example .env
# Edit .env with your Tushare token (optional)
docker compose up --build
# Frontend: http://localhost:3000
# API Docs: http://localhost:3000/api/docs
```

### Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Usage

### Asset Analysis
Navigate to **Asset Terminal** → Enter symbol (e.g. `sample_ohlcv`) → Select date range → Click **Analyze**

### Factor Research
Navigate to **FactorLab** → Select data source, factors, horizons → Click **Run Factor Analysis** → View IC analysis, group backtest, factor distribution

### Event Study
Navigate to **EventLab** → Configure event source, model, windows → Click **Run Event Study** → View AAR/CAAR, CAR summary, group analysis

### Macro Analysis
Navigate to **MacroLab** → Select indicators, regime method → Click **Run Macro Analysis** → View scores, regime timeline, rotation signals

### Portfolio Analysis
Navigate to **PortfolioLab** → Select assets, optimization method → Click **Run Portfolio Analysis** → View optimization, risk, stress test, attribution

### Strategy Backtest
Navigate to **BacktestLab** → Select strategy, parameters → Click **Run Backtest** → View performance, risk metrics, trade history, sensitivity

### AI Assistant
Navigate to **AICopilot** → Ask questions about analysis results, factors, risk metrics → AI uses tools to fetch data and provide explanations

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Unified Portal                        │
├─────────────────────────────────────────────────────────┤
│ Asset Terminal │ FactorLab │ EventLab │ MacroLab         │
├─────────────────────────────────────────────────────────┤
│ PortfolioLab │ BacktestLab │ AICopilot │ ReportLab       │
├─────────────────────────────────────────────────────────┤
│ Research Workspace │ Automation Center │ Operations      │
├─────────────────────────────────────────────────────────┤
│            FastAPI Backend + DuckDB Storage              │
└─────────────────────────────────────────────────────────┘
```

**Stack:** FastAPI + Next.js 14 + Tailwind CSS + DuckDB

**Backend layers:** API → Service → Provider → Data

## Project Structure

```
FinResearchOS/
├── backend/
│   ├── app/
│   │   ├── api/           # 14 API routers
│   │   ├── services/      # Business logic (analytics, ai, automation, workspace, ops, governance, portal)
│   │   ├── providers/     # Data providers (CSV, Tushare, AKShare)
│   │   ├── schemas/       # Pydantic models
│   │   ├── core/          # Config, database
│   │   ├── middleware/     # Security, logging, request context
│   │   └── main.py
│   ├── data/samples/      # Sample CSV/JSON data
│   ├── tests/             # 574 tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/           # 21 Next.js pages
│   │   ├── components/    # Navigation
│   │   └── lib/           # API client, i18n
│   ├── package.json
│   └── Dockerfile
├── scripts/               # Utility scripts
├── docs/                  # Documentation
├── docker-compose.yml
└── .env.example
```

## Development

```bash
# Backend tests
cd backend && python -m pytest tests/ -v

# Frontend build
cd frontend && npm run build

# Generate sample data
python scripts/generate_all_sample_data.py

# Run demo pipeline
python scripts/run_demo_pipeline.py
```

## AI Provider Configuration

The AICopilot works out of the box with MockProvider (no API key needed). To use a real LLM:

```bash
# OpenAI Compatible (OpenAI, DeepSeek, Moonshot, etc.)
export OPENAI_COMPATIBLE_API_KEY=your_key
export OPENAI_COMPATIBLE_BASE_URL=https://api.openai.com/v1
export OPENAI_COMPATIBLE_MODEL=gpt-4

# Claude Compatible (Anthropic)
export CLAUDE_API_KEY=your_key
export CLAUDE_BASE_URL=https://api.anthropic.com
export CLAUDE_MODEL=claude-3-sonnet-20240229

# Local LLM (Ollama, vLLM, etc.)
export LOCAL_LLM_BASE_URL=http://localhost:11434/v1
export LOCAL_LLM_MODEL=llama2
```

## Tech Highlights

- **574 automated tests** — pytest backend, TypeScript type checking frontend
- **Chinese/English i18n** — language switcher in Settings page
- **Docker deployment** — Next.js API proxy, single-port access
- **Production ready** — security headers, request logging, audit trails, secret masking
- **Financial models** — IC/Rank IC, AR/CAR/AAR/CAAR, VaR/CVaR, regime identification

## Documentation

- [Getting Started](docs/getting_started.md)
- [User Manual](docs/user_manual.md)
- [Developer Guide](docs/developer_guide.md)
- [API Reference](docs/api_reference.md)

## License

MIT — See [LICENSE](LICENSE)

## Disclaimer

**This system is for financial research, education, and data analysis only. It does not constitute investment advice. All analysis results depend on historical data, model assumptions, and parameter settings.**

**本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。**
