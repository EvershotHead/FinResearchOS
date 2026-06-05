# FinResearchOS

Financial Research Operating System - A comprehensive platform for asset analysis, risk metrics, and investment research.

## Features

- **Asset Terminal**: Single asset analysis with comprehensive metrics
- **FactorLab**: Multi-factor research laboratory with IC analysis, group backtest, and factor evaluation
- **EventLab**: Event study platform for analyzing abnormal returns around events
- **MacroLab**: Macro strategy research platform with macro scoring, regime identification, and rotation signals
- **PortfolioLab**: Portfolio risk management with optimization, stress testing, and macro regime analysis
- **BacktestLab**: Strategy backtesting with 5+ strategies, transaction costs, sensitivity analysis
- **AICopilot**: AI-powered research assistant with tool calling, RAG knowledge base, cross-module diagnosis
- **Research Workspace**: Research project management with notes, tasks, hypotheses, datasets, timeline, templates, and export
- **Automation Center**: Automated task scheduling, workflow pipelines, notifications, and Workspace integration
- **Operations Center**: System health monitoring, API metrics, logging, audit trails, backups, and diagnostics
- **Unified Portal**: Central dashboard with global search, run center, report center, notifications, and demo mode
- **Data Sources**: CSV upload, Tushare API, AKShare integration
- **Risk Metrics**: Sharpe, Sortino, Calmar, VaR, CVaR, Max Drawdown
- **Report Generation**: Markdown and HTML reports
- **DuckDB Storage**: High-performance analytical database

## Quick Start

### Using Docker Compose (Recommended)

```bash
# Copy environment configuration
cp .env.example .env

# Edit .env with your Tushare token (optional)
# TUSHARE_TOKEN=your_token_here

# Start services
docker compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Manual Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Run development server
npm run dev
```

## Usage

### Asset Analysis

1. Navigate to the Asset Terminal page
2. Enter a symbol (e.g., `sample_ohlcv` for sample data)
3. Select date range and data source
4. Click "Analyze" to see results
5. Click "Generate Report" for a detailed report

### FactorLab - Multi-Factor Research

1. Navigate to the FactorLab page
2. Configure parameters:
   - Data source (sample, CSV, AKShare, Tushare)
   - Stock universe
   - Select factors (momentum, reversal, volatility, etc.)
   - Set horizons and cleaning options
3. Click "Run Factor Analysis"
4. View results:
   - IC Analysis: Factor-return correlation
   - Group Backtest: Factor quintile returns
   - Factor Distribution: Statistical properties

#### Available Factors

| Factor | Category | Description |
|--------|----------|-------------|
| momentum_20 | Momentum | 20-day price momentum |
| momentum_60 | Momentum | 60-day price momentum |
| reversal_5 | Reversal | 5-day reversal |
| volatility_20 | Volatility | 20-day volatility |
| turnover_proxy | Liquidity | Turnover proxy |
| amihud_illiquidity | Liquidity | Amihud illiquidity |
| ma_gap_20 | Technical | 20-day MA deviation |

### EventLab - Event Study Analysis

1. Navigate to the EventLab page
2. Configure parameters:
   - Event source (sample, upload CSV)
   - Data source (sample, CSV)
   - Model: Mean Adjusted, Market Adjusted, or Market Model
   - Estimation window and event window
   - Event date adjustment method
3. Click "Run Event Study"
4. View results:
   - AAR/CAAR: Average abnormal returns time series
   - CAR Summary: Cumulative abnormal returns by window
   - Group Analysis: Heterogeneity by event type, industry, etc.
   - Event Details: Individual event results

#### Supported Event Types

| Event Type | Description |
|------------|-------------|
| earnings | Earnings announcements |
| buyback | Share buyback announcements |
| penalty | Regulatory penalties |
| policy | Policy announcements |
| dividend | Dividend announcements |
| restructuring | M&A restructuring |

#### Event Study Models

- **Mean Adjusted Model**: Normal return = mean return in estimation window
- **Market Adjusted Model**: Normal return = benchmark return
- **Market Model**: Normal return = alpha + beta * benchmark return (OLS regression)

### MacroLab - Macro Strategy Research

1. Navigate to the MacroLab page
2. Configure parameters:
   - Macro data source (sample, upload CSV)
   - Asset data source (sample, upload CSV)
   - Select indicators (PMI, CPI, PPI, M2, etc.)
   - Set transforms (zscore, percentile_rank, diff)
   - Set regime method (growth_inflation, credit_liquidity)
3. Click "Run Macro Analysis"
4. View results:
   - Macro Scores: Category and composite scores
   - Regime Timeline: Growth-Inflation four quadrant
   - Asset Linkage: Macro-asset correlations
   - Rotation Signals: Equity, bond, commodity, gold, cash

#### Macro Indicator Categories

| Category | Description | Example Indicators |
|----------|-------------|-------------------|
| growth | Economic growth | PMI, Industrial Production, Retail Sales |
| inflation | Price levels | CPI_YOY, PPI_YOY |
| liquidity | Money supply | M2_YOY |
| credit | Credit conditions | TSF_YOY, Credit Growth |
| interest_rate | Interest rates | CGB_10Y, Credit Spread |
| exchange_rate | FX rates | USD_CNY |
| external | External environment | Export_YOY, Import_YOY |

#### Macro Regimes

- **Recovery**: Growth momentum positive, inflation momentum negative
- **Overheat**: Both growth and inflation momentum positive
- **Stagflation**: Growth momentum negative, inflation momentum positive
- **Recession**: Both growth and inflation momentum negative

#### Rotation Signals

| Asset | Positive Signal | Negative Signal |
|-------|----------------|-----------------|
| Equity | High growth + High liquidity | Low growth + Low liquidity |
| Bond | Low inflation + High liquidity | High inflation + Low liquidity |
| Commodity | Rising growth + Rising inflation | Falling growth + Falling inflation |
| Gold | High uncertainty / High inflation | Stable macro environment |
| Cash | Low macro score / Recession | High macro score / Recovery |

### BacktestLab - Strategy Backtesting

1. Navigate to the BacktestLab page
2. Configure strategy parameters:
   - Strategy type (buy_and_hold, moving_average_timing, momentum_rotation, factor_long_only, macro_rotation)
   - Price source (sample, CSV upload)
   - Date range and rebalance frequency
   - Initial capital and transaction costs
3. Click "Run Backtest"
4. View results:
   - Performance Summary: Total return, annual return, Sharpe ratio
   - NAV Chart: Portfolio value over time
   - Drawdown Chart: Underwater equity curve
   - Risk Metrics: VaR, CVaR, Sortino, Calmar
   - Trade History: All executed trades with costs
   - Sensitivity Analysis: Parameter grid search results

#### Supported Strategies

| Strategy | Description | Key Parameters |
|----------|-------------|----------------|
| buy_and_hold | Equal-weight rebalanced portfolio | - |
| moving_average_timing | Risk-on/off based on MA | ma_window (default: 200) |
| momentum_rotation | Top-K by N-period momentum | lookback (default: 12), top_k (default: 3) |
| factor_long_only | Select by factor score | factor_name, threshold |
| macro_rotation | Regime-based allocation | regime_method |

#### Transaction Costs

- Commission: 0.03% (configurable)
- Slippage: 0.05% (configurable)
- Stamp Tax: 0.1% on sells (China A-shares, configurable)
- Minimum Commission: 5 CNY (configurable)

#### Sample Data

- `backtestlab_sample_prices.csv` - 5 asset classes (12 years monthly)
- `backtestlab_sample_benchmark.csv` - 60/40 benchmark
- `backtestlab_sample_signals.csv` - Momentum rotation signals
- `backtestlab_sample_factor_signals.csv` - Factor signals
- `backtestlab_sample_macro_signals.csv` - Macro regime signals

### Sample Data

The project includes sample data:
- `backend/data/samples/sample_ohlcv.csv` - Single asset data (300 trading days)
- `backend/data/samples/factorlab_sample_ohlcv.csv` - Multi-stock data (20 stocks × 300 days)
- `backend/data/samples/factorlab_sample_universe.csv` - Stock universe
- `backend/data/samples/eventlab_sample_events.csv` - Sample events (94 events)
- `backend/data/samples/eventlab_sample_prices.csv` - Sample prices (20 stocks)
- `backend/data/samples/eventlab_sample_benchmark.csv` - Sample benchmark index
- `backend/data/samples/macrolab_sample_indicators.csv` - 15 macro indicators (12 years monthly)
- `backend/data/samples/macrolab_sample_assets.csv` - 5 asset classes (12 years monthly)
- `backend/data/samples/macrolab_sample_indicator_metadata.csv` - Indicator metadata
- `backend/data/samples/backtestlab_sample_prices.csv` - 5 asset classes (12 years monthly)
- `backend/data/samples/backtestlab_sample_benchmark.csv` - 60/40 benchmark
- `backend/data/samples/backtestlab_sample_signals.csv` - Momentum rotation signals
- `backend/data/samples/backtestlab_sample_factor_signals.csv` - Factor signals
- `backend/data/samples/backtestlab_sample_macro_signals.csv` - Macro regime signals

### AICopilot - 智能研究助手

1. Navigate to the AICopilot page (`/copilot`)
2. 默认使用 MockProvider（无需 API Key）
3. 输入问题开始对话

#### 示例问题

- "解释最近一次回测结果"
- "分析当前组合的主要风险"
- "解释 momentum_20 因子的 ICIR"
- "根据 MacroLab 结果生成宏观摘要"
- "生成一份组合风险备忘录"

#### 跨模块诊断

- "结合宏观状态，分析当前组合有什么风险"
- "这个策略回测结果和组合风险有什么关系？"

#### 配置外部 LLM Provider

```bash
# OpenAI Compatible
export OPENAI_COMPATIBLE_API_KEY=your_key
export OPENAI_COMPATIBLE_BASE_URL=https://api.openai.com/v1
export OPENAI_COMPATIBLE_MODEL=gpt-4

# Claude Compatible
export CLAUDE_API_KEY=your_key
export CLAUDE_BASE_URL=https://api.anthropic.com
export CLAUDE_MODEL=claude-3-sonnet-20240229

# Local LLM (Ollama, vLLM, etc.)
export LOCAL_LLM_BASE_URL=http://localhost:11434/v1
export LOCAL_LLM_MODEL=llama2
```

**安全声明：** AICopilot 不会给出投资建议，所有分析仅供研究参考。

### Research Workspace - 研究工作流中心

1. Navigate to the Workspace page (`/workspace`)
2. 创建研究项目或从模板创建
3. 绑定分析运行、写笔记、创建任务和假设
4. 生成项目报告和导出

#### 功能

- 研究项目管理（创建、编辑、归档、删除）
- 分析运行绑定（Asset、Factor、Event、Macro、Portfolio、Backtest）
- 研究笔记（Markdown 编辑）
- 任务清单（待办、进行中、已完成、阻塞）
- 研究假设管理（未测试、支持、拒绝、不确定）
- 数据集引用
- 项目时间线
- 研究模板（7 种内置模板）
- 项目导出（Markdown、HTML）
- AICopilot 集成（项目级问答、研究备忘录）

#### 研究模板

- 单资产研究、因子研究、事件研究
- 宏观研究、组合风险研究、策略回测研究
- 多模块研究

### Automation Center - 自动化任务中心

1. Navigate to the Automation page (`/automation`)
2. 创建自动化任务或从模板创建
3. 配置调度（Cron、Interval、手动）
4. 手动运行或等待定时触发
5. 查看运行历史和日志

#### 功能

- 定时数据更新、分析任务、报告生成、AI 总结
- 支持 Cron 表达式和周期调度
- 失败重试、超时控制、并发控制
- 多步骤研究流水线（Workflow）
- 通知系统（in-app、webhook）
- 自动绑定结果到 Research Workspace
- 5 种内置模板

#### Cron 示例

```
0 9 * * 1       每周一 09:00
0 18 * * 5      每周五 18:00
0 8 1 * *       每月 1 日 08:00
```

**限制说明：** 当前 MVP 使用单进程调度器，适合个人服务器和本地研究环境。

### Operations Center - 系统运维中心

1. Navigate to the Operations page (`/operations`)
2. 查看系统健康状态、API 指标、日志、审计记录
3. 创建备份、生成诊断报告

#### 功能

- 系统健康检查（backend、database、scheduler、AI provider 等）
- API 请求指标（延迟、错误率、慢请求）
- 结构化日志查询
- 审计日志追踪
- 配置检查与 Secret 脱敏
- 备份管理
- 系统诊断报告

#### 安全特性

- Secret 自动脱敏显示
- Security headers（X-Content-Type-Options、X-Frame-Options）
- Request ID 追踪
- 敏感信息不写入日志

### Unified Portal - 统一门户

1. Navigate to the Portal page (`/portal`)
2. 查看系统概览、模块卡片、最近运行、最近报告
3. 使用全局搜索搜索模块、运行、报告、项目
4. 查看最近活动和通知

#### 功能

- 统一首页 Dashboard
- 全局搜索
- 最近分析运行和报告
- 快捷操作
- 研究流程图
- Demo Center (`/demo`)
- Help Center (`/help`)

### Data Sources

- **CSV**: Upload your own CSV files via the Data Sources page
- **Tushare**: Requires API token from https://tushare.pro/
- **AKShare**: Free, no token required

## API Documentation

### Health Check

```
GET /api/health
GET /api/health/ready
```

### Data Sources

```
GET /api/data/sources
GET /api/data/search?query=xxx
GET /api/data/ohlcv/{symbol}?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&source=csv
POST /api/data/upload
GET /api/data/quality/{symbol}
GET /api/data/samples
```

### Analysis

```
POST /api/analysis/asset?symbol=xxx&start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&source=csv
POST /api/analysis/report?symbol=xxx&start_date=YYYY-MM-DD&end_date=YYYY-MM-DD&format=markdown
GET /api/analysis/metrics
```

### FactorLab API

```
GET  /api/v1/factors/list                          # List available factors
GET  /api/v1/factors/definitions/{factor_name}      # Get factor definition
POST /api/v1/factors/analyze                        # Run factor analysis
GET  /api/v1/factors/runs/{run_id}                  # Get analysis result
POST /api/v1/factors/sample/universe                # Get sample universe
```

### EventLab API

```
GET  /api/v1/events/types                          # List event types
POST /api/v1/events/upload                         # Upload events CSV
POST /api/v1/events/run-study                      # Run event study
GET  /api/v1/events/runs/{run_id}                  # Get run result
GET  /api/v1/events/runs                           # List all runs
POST /api/v1/events/runs/{run_id}/report           # Generate report
GET  /api/v1/events/sample/events                  # Get sample events
```

### MacroLab API

```
GET  /api/v1/macro/indicators                      # List macro indicators
POST /api/v1/macro/upload-indicators               # Upload macro indicators CSV
POST /api/v1/macro/upload-assets                   # Upload asset prices CSV
POST /api/v1/macro/analyze                         # Run macro analysis
GET  /api/v1/macro/runs/{run_id}                   # Get run result
GET  /api/v1/macro/runs                            # List all runs
POST /api/v1/macro/runs/{run_id}/report            # Generate report
```

### BacktestLab API

```
GET  /api/v1/backtest/strategies                   # List available strategies
GET  /api/v1/backtest/sample                       # Get sample data summary
POST /api/v1/backtest/upload-prices                # Upload prices CSV
POST /api/v1/backtest/upload-signals               # Upload signals CSV
POST /api/v1/backtest/run                          # Run backtest
GET  /api/v1/backtest/runs/{run_id}                # Get run result
GET  /api/v1/backtest/runs                         # List all runs
POST /api/v1/backtest/runs/{run_id}/report         # Generate report
```

### AICopilot API

```
GET  /api/v1/ai/providers                          # List AI providers
POST /api/v1/ai/providers/test                     # Test provider connection
GET  /api/v1/ai/settings                           # Get AI settings
POST /api/v1/ai/settings                           # Update AI settings
POST /api/v1/ai/conversations                      # Create conversation
GET  /api/v1/ai/conversations                      # List conversations
GET  /api/v1/ai/conversations/{id}/messages        # Get messages
DELETE /api/v1/ai/conversations/{id}               # Delete conversation
POST /api/v1/ai/chat                               # Send chat message
GET  /api/v1/ai/tools                              # List available tools
POST /api/v1/ai/tools/run                          # Run tool manually
POST /api/v1/ai/rag/reindex                        # Rebuild RAG index
POST /api/v1/ai/rag/search                         # Search RAG knowledge base
POST /api/v1/ai/documents/upload                   # Upload document
POST /api/v1/ai/research-memo                      # Generate research memo
```

### Research Workspace API

```
GET  /api/v1/workspace/dashboard                   # Get workspace dashboard
POST /api/v1/workspace/projects                    # Create project
GET  /api/v1/workspace/projects                    # List projects
GET  /api/v1/workspace/projects/{id}               # Get project detail
PATCH /api/v1/workspace/projects/{id}              # Update project
POST /api/v1/workspace/projects/{id}/archive       # Archive project
DELETE /api/v1/workspace/projects/{id}             # Delete project
POST /api/v1/workspace/projects/{id}/items         # Add item
GET  /api/v1/workspace/projects/{id}/items         # List items
POST /api/v1/workspace/projects/{id}/notes         # Create note
GET  /api/v1/workspace/projects/{id}/notes         # List notes
POST /api/v1/workspace/projects/{id}/tasks         # Create task
GET  /api/v1/workspace/projects/{id}/tasks         # List tasks
POST /api/v1/workspace/tasks/{id}/complete         # Complete task
POST /api/v1/workspace/projects/{id}/hypotheses    # Create hypothesis
GET  /api/v1/workspace/projects/{id}/hypotheses    # List hypotheses
POST /api/v1/workspace/projects/{id}/datasets      # Add dataset
GET  /api/v1/workspace/projects/{id}/timeline      # Get timeline
GET  /api/v1/workspace/templates                   # List templates
POST /api/v1/workspace/templates/{id}/create       # Create from template
GET  /api/v1/workspace/projects/{id}/ai-context    # Get AI context
POST /api/v1/workspace/projects/{id}/research-memo # Generate memo
POST /api/v1/workspace/projects/{id}/export        # Export project
```

### Automation Center API

```
GET  /api/v1/automation/dashboard                  # Get dashboard
GET  /api/v1/automation/task-types                 # List task types
POST /api/v1/automation/tasks                      # Create task
GET  /api/v1/automation/tasks                      # List tasks
GET  /api/v1/automation/tasks/{id}                 # Get task detail
PATCH /api/v1/automation/tasks/{id}                # Update task
POST /api/v1/automation/tasks/{id}/enable          # Enable task
POST /api/v1/automation/tasks/{id}/disable         # Disable task
DELETE /api/v1/automation/tasks/{id}               # Delete task
POST /api/v1/automation/tasks/{id}/run             # Run task
GET  /api/v1/automation/runs                       # List runs
GET  /api/v1/automation/runs/{id}                  # Get run detail
GET  /api/v1/automation/runs/{id}/logs             # Get run logs
POST /api/v1/automation/runs/{id}/cancel           # Cancel run
GET  /api/v1/automation/templates                  # List templates
POST /api/v1/automation/templates/{id}/create      # Create from template
POST /api/v1/automation/workflows                  # Create workflow
GET  /api/v1/automation/workflows                  # List workflows
POST /api/v1/automation/workflows/{id}/run         # Run workflow
GET  /api/v1/automation/notifications              # List notifications
POST /api/v1/automation/notifications/{id}/read    # Mark read
POST /api/v1/automation/notifications/read-all     # Mark all read
```

### Operations Center API

```
GET  /api/v1/ops/health                          # Health check
GET  /api/v1/ops/liveness                        # Liveness check
GET  /api/v1/ops/readiness                       # Readiness check
GET  /api/v1/ops/metrics/summary                 # Metrics summary
GET  /api/v1/ops/metrics/prometheus              # Prometheus format
GET  /api/v1/ops/logs                            # Query logs
GET  /api/v1/ops/errors                          # Query errors
GET  /api/v1/ops/audit                           # Query audit events
GET  /api/v1/ops/config/status                   # Config status
POST /api/v1/ops/backups                         # Create backup
GET  /api/v1/ops/backups                         # List backups
POST /api/v1/ops/backups/{id}/verify             # Verify backup
POST /api/v1/ops/diagnostics                     # Generate diagnostics
GET  /api/v1/ops/system/info                     # System info
```

### Governance API

```
GET  /api/v1/governance/users                    # List users
POST /api/v1/governance/users                    # Create user
PATCH /api/v1/governance/users/{id}              # Update user
GET  /api/v1/governance/permissions/check        # Check permission
GET  /api/v1/governance/api-keys                 # List API keys
```

### Unified Portal API

```
GET  /api/v1/portal/dashboard                    # Get dashboard
GET  /api/v1/portal/modules                      # List modules
GET  /api/v1/portal/navigation                   # Get navigation tree
GET  /api/v1/portal/search?q=...                 # Global search
GET  /api/v1/portal/activity                     # Recent activity
GET  /api/v1/portal/quick-actions                # List quick actions
GET  /api/v1/portal/runs                         # List all runs
GET  /api/v1/portal/reports                      # List all reports
GET  /api/v1/portal/notifications                # List notifications
GET  /api/v1/portal/settings                     # Get settings
PATCH /api/v1/portal/settings                    # Update settings
GET  /api/v1/portal/demo/status                  # Demo status
POST /api/v1/portal/demo/setup                   # Setup demo
GET  /api/v1/portal/help                         # List help docs
GET  /api/v1/portal/help/{doc_id}                # Get help doc
GET  /api/v1/portal/system-overview              # System overview
GET  /api/v1/portal/research-flow                # Research flow map
```

## Project Structure

```
FinResearchOS/
├── backend/
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Configuration, database
│   │   ├── providers/      # Data providers
│   │   ├── services/       # Business logic
│   │   └── main.py         # FastAPI app
│   ├── data/
│   │   └── samples/        # Sample data
│   ├── tests/              # Backend tests
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/            # Next.js pages
│   │   ├── components/     # React components
│   │   └── lib/            # Utilities
│   ├── package.json
│   └── Dockerfile
├── docs/                   # Documentation
├── docker-compose.yml
├── .env.example
└── .gitignore
```

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend build check
cd frontend
npm run build
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TUSHARE_TOKEN` | Tushare API token | - |
| `DATABASE_URL` | DuckDB database path | `duckdb:///./data/finresearch.db` |
| `CORS_ORIGINS` | Allowed CORS origins | `["http://localhost:3000"]` |
| `NEXT_PUBLIC_API_URL` | Backend API URL (frontend) | `http://localhost:8000` |

## Roadmap

### Phase 1 - MVP ✅
- [x] Project structure
- [x] FastAPI backend with health API
- [x] Data providers (CSV, Tushare, AKShare)
- [x] Single asset analysis
- [x] Report generation
- [x] Next.js frontend
- [x] Docker Compose setup

### Phase 4 - FactorLab ✅
- [x] Factor definitions (12 factors)
- [x] Factor computation engine
- [x] Factor cleaning (missing values, winsorization, standardization)
- [x] IC / Rank IC analysis
- [x] Group backtest
- [x] Long-short portfolio
- [x] FactorLab API
- [x] FactorLab frontend page
- [x] Sample data generation

### Phase 5 - EventLab ✅
- [x] Event study engine
- [x] Trading day alignment
- [x] Mean Adjusted Model
- [x] Market Adjusted Model
- [x] Market Model (OLS regression)
- [x] AR / CAR / AAR / CAAR calculation
- [x] Significance tests (t-test, sign test, Wilcoxon)
- [x] Group heterogeneity analysis
- [x] EventLab API
- [x] EventLab frontend page
- [x] Sample data generation (94 events)
- [x] Report generation

### Phase 6 - MacroLab ✅
- [x] Macro indicator service (15 indicators)
- [x] Macro transform service (zscore, percentile, diff, yoy, mom)
- [x] Macro score service (category scores, composite score)
- [x] Macro regime service (Growth-Inflation, Credit-Liquidity)
- [x] Macro asset linkage service (correlations, regime performance)
- [x] Macro rotation service (5 asset class signals)
- [x] MacroLab API
- [x] Sample data generation (12 years monthly)
- [x] Report generation

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Unified Portal                            │
├─────────────────────────────────────────────────────────────┤
│  DataHub  │  Asset   │ FactorLab │ EventLab │  MacroLab    │
│           │ Terminal │           │          │              │
├─────────────────────────────────────────────────────────────┤
│  PortfolioLab  │  BacktestLab  │  ReportLab │  AICopilot   │
├─────────────────────────────────────────────────────────────┤
│  Research Workspace  │  Automation Center  │  Operations   │
├─────────────────────────────────────────────────────────────┤
│              FastAPI Backend + DuckDB Storage                │
└─────────────────────────────────────────────────────────────┘
```

## Project Highlights

### Technical Highlights
- Full-stack architecture: FastAPI + Next.js 14
- 13 integrated modules
- 574 automated tests
- Docker Compose deployment with API proxy
- Production monitoring
- Chinese/English i18n support

### Financial Models
- IC / Rank IC factor analysis
- AR / CAR / CAAR event study
- Macro regime identification
- VaR / CVaR risk metrics
- Strategy backtesting with transaction costs

### AI Capabilities
- MockProvider (works without API keys)
- Tool calling with 10 system tools
- RAG knowledge base
- Cross-module diagnosis

## Known Limitations

1. This system is for research and education only, not investment advice
2. Sample data is synthetic, not real market data
3. External data sources depend on AKShare/Tushare availability
4. In-process scheduler, not distributed
5. AI output requires human review
6. Backtesting results depend on historical data and parameters

## Demo

```bash
# Generate sample data
python scripts/generate_all_sample_data.py

# Run demo pipeline
python scripts/run_demo_pipeline.py

# Or visit http://localhost:3000/demo
```

## Documentation

- [Getting Started](docs/getting_started.md)
- [User Manual](docs/user_manual.md)
- [Developer Guide](docs/developer_guide.md)
- [API Reference](docs/api_reference.md)
- [Demo Walkthrough](docs/demo_walkthrough.md)
- [Portfolio Packaging](docs/portfolio_packaging.md)

## License

MIT - See [LICENSE](LICENSE)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md)

## Disclaimer

**本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。所有分析结果依赖历史数据、模型假设和参数设定，不能保证未来表现。**

This system is for financial research, education, and data analysis only. It does not constitute investment advice.
