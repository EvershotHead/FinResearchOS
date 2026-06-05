# FinResearchOS Final Overview

## 系统定位

FinResearchOS 是一个 AI 驱动的金融研究操作系统，面向金融研究、策略分析、组合风险管理、自动化研究工作流和 AI 辅助解释。

**它不是交易软件，不是荐股工具，不是实盘投顾系统。**

**本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。**

## 核心模块

| 模块 | 功能 | 状态 |
|------|------|------|
| DataHub | 数据中台 | ✅ |
| Asset Terminal | 单资产研究 | ✅ |
| FactorLab | 因子研究 | ✅ |
| EventLab | 事件研究 | ✅ |
| MacroLab | 宏观研究 | ✅ |
| PortfolioLab | 组合风险 | ✅ |
| BacktestLab | 策略回测 | ✅ |
| ReportLab | 报告生成 | ✅ |
| AICopilot | 智能助手 | ✅ |
| Research Workspace | 研究工作台 | ✅ |
| Automation Center | 自动化调度 | ✅ |
| Operations Center | 运维监控 | ✅ |
| Unified Portal | 统一门户 | ✅ |

## 研究闭环

```
数据获取 → 资产/因子/事件/宏观分析 → 组合/策略回测 → 报告生成 → AI 解释 → Workspace 归档 → 自动化调度 → 运维监控
```

## 技术架构

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS
- **Backend**: FastAPI, Python, Pandas, NumPy, DuckDB
- **AI**: MockProvider, OpenAI-compatible, Claude-compatible, Local-compatible, RAG, Tool Calling
- **Deployment**: Docker Compose

## 使用对象

- 金融专业学生
- 量化研究员
- 策略开发者
- 风险管理从业者
- 金融科技开发者
