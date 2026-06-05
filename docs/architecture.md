# FinResearchOS Architecture

## Overview

FinResearchOS is a monorepo-based financial research platform with a clear separation between frontend and backend services.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (Next.js)                    │
│  ┌─────────┐  ┌──────────────┐  ┌──────────────┐           │
│  │  Pages   │  │  Components  │  │   API Client │           │
│  └─────────┘  └──────────────┘  └──────┬───────┘           │
│                                         │                    │
└─────────────────────────────────────────┼───────────────────┘
                                          │ HTTP/REST
┌─────────────────────────────────────────┼───────────────────┐
│                        Backend (FastAPI) │                    │
│  ┌──────────────────────────────────────┼──────────────────┐│
│  │              API Layer               │                   ││
│  │  ┌──────────┐  ┌──────────┐  ┌──────┴─────┐            ││
│  │  │  Health   │  │   Data   │  │  Analysis  │            ││
│  │  │   API     │  │   API    │  │    API     │            ││
│  │  └──────────┘  └──────────┘  └────────────┘            ││
│  └─────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────┐│
│  │              Service Layer                              ││
│  │  ┌──────────────────┐  ┌────────────────────┐          ││
│  │  │  AssetAnalyzer   │  │  ReportGenerator   │          ││
│  │  └──────────────────┘  └────────────────────┘          ││
│  └─────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────┐│
│  │              Provider Layer                             ││
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐             ││
│  │  │   CSV    │  │ Tushare  │  │ AKShare  │             ││
│  │  └──────────┘  └──────────┘  └──────────┘             ││
│  └─────────────────────────────────────────────────────────┘│
│  ┌─────────────────────────────────────────────────────────┐│
│  │              Data Layer                                 ││
│  │  ┌──────────────────────────────────────────┐          ││
│  │  │              DuckDB                       │          ││
│  │  └──────────────────────────────────────────┘          ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

## Component Details

### Frontend (Next.js)

- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS
- **State Management**: React hooks
- **API Client**: Axios

#### Key Pages

1. **Home** (`/`): Dashboard with navigation cards
2. **Asset Terminal** (`/asset-terminal`): Single asset analysis interface
3. **Data Sources** (`/data-sources`): Data management and upload
4. **Settings** (`/settings`): System configuration and status

### Backend (FastAPI)

- **Framework**: FastAPI
- **Database**: DuckDB
- **Validation**: Pydantic

#### API Layer

| Endpoint | Description |
|----------|-------------|
| `/api/health` | Health and readiness checks |
| `/api/data/*` | Data source management |
| `/api/analysis/*` | Asset analysis operations |

#### Service Layer

- **AssetAnalyzer**: Core analysis logic
  - Returns calculation
  - Risk metrics computation
  - VaR/CVaR calculation

- **ReportGenerator**: Report formatting
  - Markdown generation
  - HTML generation

#### Provider Layer

- **CSVProvider**: Local CSV file access
- **TushareProvider**: Tushare API integration
- **AKShareProvider**: AKShare API integration

### Data Layer

- **DuckDB**: Embedded analytical database
- **Tables**:
  - `ohlcv`: OHLCV price data
  - `data_sources`: Source configuration
  - `analysis_cache`: Cached results

## Data Flow

```
User Request
    │
    ▼
Frontend (Next.js)
    │
    ▼ HTTP Request
    │
Backend API
    │
    ▼ Route Handler
    │
Service Layer
    │
    ▼ Business Logic
    │
Provider Layer
    │
    ▼ Data Fetch
    │
Data Source (CSV/API/DB)
    │
    ▼ Response
    │
User Response
```

## Security Considerations

1. **Environment Variables**: Sensitive data stored in `.env` files
2. **CORS**: Configured allowed origins
3. **Input Validation**: Pydantic models for all inputs
4. **No Hardcoded URLs**: All endpoints configurable via environment

## Scalability Considerations

1. **Horizontal Scaling**: Backend can be scaled independently
2. **Caching**: Analysis results can be cached in DuckDB
3. **Async Operations**: FastAPI supports async for I/O-bound operations
4. **Database**: DuckDB suitable for analytical workloads

## Future Extensions

1. **FactorLab**: Factor analysis and decomposition
2. **EventLab**: Event study analysis
3. **MacroLab**: Macroeconomic analysis
4. **PortfolioLab**: Portfolio optimization
5. **AICopilot**: AI-powered analysis assistant
