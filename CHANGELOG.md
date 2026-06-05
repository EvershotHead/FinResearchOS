# Changelog

## v1.0.0 - Final Capstone Release

### Added

#### Phase 1: Core Infrastructure
- FastAPI backend with 4-layer architecture
- Next.js 14 frontend with App Router
- DataHub data management (CSV, Tushare, AKShare)
- Asset Terminal single asset analysis
- ReportLab report generation
- DuckDB storage

#### Phase 4: FactorLab
- Multi-factor research laboratory
- IC / Rank IC analysis
- Group backtest
- Long-short portfolio
- Factor evaluation

#### Phase 5: EventLab
- Event study platform
- AR / CAR / AAR / CAAR
- Statistical significance tests
- Group heterogeneity analysis

#### Phase 6: MacroLab
- Macro strategy research
- Macro scoring
- Regime identification
- Asset linkage
- Rotation signals

#### Phase 7: PortfolioLab
- Portfolio risk management
- Risk contribution
- Stress testing
- Portfolio optimization
- Macro regime analysis

#### Phase 8: BacktestLab
- Strategy backtesting
- 5+ strategy types
- Transaction costs
- Signal lag
- Parameter sensitivity

#### Phase 9: AICopilot
- AI-powered research assistant
- MockProvider (no API key required)
- OpenAI-compatible provider
- Claude-compatible provider
- Local-compatible provider
- Tool calling (10 tools)
- RAG knowledge base
- Cross-module diagnosis

#### Phase 10: Research Workspace
- Research project management
- Notes, tasks, hypotheses
- Dataset references
- Project timeline
- Templates
- Export (Markdown, HTML)

#### Phase 11: Automation & Scheduler
- Automated task scheduling
- 12 job types
- Cron expressions
- Workflow pipelines
- Notifications

#### Phase 12: Observability & Governance
- Health checks
- Structured logging
- API metrics
- Audit logs
- Backup system
- Diagnostics
- Security headers

#### Phase 13: Unified Portal
- Portal dashboard
- Global search
- Run center
- Report center
- Settings center
- Demo center
- Help center

#### Phase 14: Final QA & Packaging
- Final system check scripts
- Demo pipeline
- Sample data verification
- Secret scanning
- Complete documentation
- Portfolio packaging

### Improved
- Documentation
- Test coverage (376+ tests)
- Error handling
- Security hardening
- Production readiness

### Security
- Secret masking
- Audit logs
- Security headers
- SQL read-only AI tool
- Prompt injection defense

### Known Limitations
- Not for investment advice
- Sample data is synthetic
- External data source availability depends on AKShare/Tushare
- In-process scheduler is not distributed
- AI output requires human review
