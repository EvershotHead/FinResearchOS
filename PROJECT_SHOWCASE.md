# FinResearchOS Project Showcase

## One-line Summary

AI-powered Financial Research Operating System built with FastAPI, Next.js, and Python — integrating data management, factor research, event study, macro strategy, portfolio risk, strategy backtesting, AI Copilot, and research workflow automation.

## Why I Built This

Financial research involves multiple disconnected tools: data terminals, factor models, backtesting platforms, reporting systems, and AI assistants. I wanted to build a unified platform that connects the entire research workflow — from data acquisition to strategy evaluation to AI-assisted interpretation.

## What It Can Do

- **Data Management**: AKShare, Tushare, CSV upload, local cache
- **Asset Analysis**: Single asset risk/return analysis
- **Factor Research**: IC/Rank IC, group backtest, factor evaluation
- **Event Study**: AR/CAR/CAAR, statistical tests, group analysis
- **Macro Strategy**: Regime identification, rotation signals
- **Portfolio Risk**: Risk contribution, stress testing, optimization
- **Strategy Backtesting**: 5+ strategies, transaction costs, sensitivity
- **AI Copilot**: Tool calling, RAG, cross-module diagnosis
- **Research Workspace**: Project management, notes, tasks, hypotheses
- **Automation**: Scheduled jobs, workflows, notifications
- **Operations**: Health monitoring, metrics, audit logs, backups

## System Modules

| Module | Purpose | Path |
|--------|---------|------|
| DataHub | Data management | /data-sources |
| Asset Terminal | Single asset analysis | /asset-terminal |
| FactorLab | Factor research | /factorlab |
| EventLab | Event study | /eventlab |
| MacroLab | Macro strategy | /macrolab |
| PortfolioLab | Portfolio risk | /portfoliolab |
| BacktestLab | Strategy backtesting | /backtestlab |
| AICopilot | AI assistant | /copilot |
| Workspace | Research management | /workspace |
| Automation | Task scheduling | /automation |
| Operations | System monitoring | /operations |
| Portal | Unified dashboard | /portal |

## End-to-End Research Workflow

1. **Data**: Load data from DataHub
2. **Research**: Run FactorLab, EventLab, MacroLab analysis
3. **Strategy**: Run PortfolioLab, BacktestLab
4. **Report**: Generate reports, ask AICopilot
5. **Workspace**: Organize in Research Workspace
6. **Automation**: Schedule recurring tasks
7. **Operations**: Monitor system health

## Technical Architecture

```
Frontend (Next.js 14)
    ↓
API Layer (FastAPI)
    ↓
Service Layer
    ├── Analytics (FactorLab, EventLab, MacroLab, PortfolioLab, BacktestLab)
    ├── AI (AICopilot, Tool Calling, RAG)
    ├── Workspace (Projects, Notes, Tasks)
    ├── Automation (Scheduler, Workflows)
    └── Operations (Health, Metrics, Audit)
    ↓
Data Layer (DuckDB, CSV, JSON)
```

## Financial Models Included

- **Factor Models**: IC, Rank IC, ICIR, group backtest, long-short
- **Event Study**: AR, CAR, AAR, CAAR, t-test, sign test, Wilcoxon
- **Macro Strategy**: Growth-Inflation quadrant, regime identification
- **Risk Metrics**: VaR, CVaR, Sharpe, Sortino, Calmar, max drawdown
- **Portfolio**: Risk contribution, stress testing, min variance, risk parity
- **Backtesting**: Moving average, momentum rotation, factor long-only

## AI Copilot Capabilities

- **Tool Calling**: 10 system tools for reading analysis results
- **RAG**: Knowledge base from project documentation
- **Cross-module Diagnosis**: Compare macro state with portfolio risk
- **MockProvider**: Works without API keys

## Automation and Operations

- **Scheduled Tasks**: Cron expressions, interval, manual triggers
- **Workflows**: Multi-step research pipelines
- **Notifications**: In-app, webhook support
- **Health Checks**: Liveness, readiness, service status
- **Metrics**: API latency, error rates, task success rates
- **Audit Logs**: Track all critical operations

## Demo Scenario

1. Open Portal Dashboard
2. Run sample research pipeline
3. View BacktestLab results
4. Ask AICopilot to explain
5. Check Workspace for project summary
6. Export research report

## What I Learned

- Full-stack architecture design
- Financial model implementation
- AI tool calling patterns
- Workflow automation
- Production monitoring
- Research workflow management

## Future Improvements

- Distributed task scheduling
- More AI providers
- Real-time data streaming
- Advanced permissions
- Mobile optimization
- More financial models

---

**Disclaimer**: This system is for financial research, education, and data analysis only. It does not constitute investment advice.
