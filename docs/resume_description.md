# Resume Description

## 中文简历版

**FinResearchOS：AI 驱动的金融研究操作系统**

- 使用 FastAPI + Next.js + Python 构建全栈金融研究平台，集成数据中台、因子研究、事件研究、宏观分析、组合风险、策略回测、自动报告和 AI Copilot
- 设计 DataHub 数据层，支持 AKShare、Tushare、CSV 上传和本地缓存，构建可复用数据接口
- 实现 FactorLab、EventLab、MacroLab、PortfolioLab、BacktestLab 等研究模块，覆盖 IC/Rank IC、AR/CAR/CAAR、宏观周期、风险贡献、VaR/CVaR、策略回测等模型
- 构建 Research Workspace、Automation Scheduler 和 Operations Center，实现研究项目沉淀、自动化流水线、系统监控和生产级加固
- 设计 AICopilot 系统，支持 MockProvider、OpenAI/Claude/Local-compatible Provider、Tool Calling、RAG 知识库和跨模块诊断

## 英文简历版

**FinResearchOS: AI-Powered Financial Research Operating System**

- Built a full-stack financial research platform with FastAPI, Next.js, and Python, integrating data management, factor research, event study, macro strategy, portfolio risk, strategy backtesting, automated reporting, and AI Copilot
- Designed DataHub data layer supporting AKShare, Tushare, CSV upload, and local cache with reusable data interfaces
- Implemented FactorLab, EventLab, MacroLab, PortfolioLab, BacktestLab research modules covering IC/Rank IC, AR/CAR/CAAR, macro regime identification, risk contribution, VaR/CVaR, and strategy backtesting models
- Built Research Workspace, Automation Scheduler, and Operations Center for research project persistence, automated pipelines, system monitoring, and production hardening
- Designed AICopilot system supporting MockProvider, OpenAI/Claude/Local-compatible Providers, Tool Calling, RAG knowledge base, and cross-module diagnosis

## 面试讲述版

### 项目背景

金融研究涉及多个分析模块：数据获取、因子研究、事件研究、宏观分析、组合风险、策略回测等。这些模块通常分散在不同工具中，缺乏统一管理。

### 系统架构

采用 FastAPI + Next.js 全栈架构：
- 后端 4 层：API → Service → Provider → Data
- 前端：Next.js App Router + Tailwind CSS
- 数据库：DuckDB + JSON 文件持久化
- AI：Provider 抽象层 + Tool Calling + RAG

### 技术难点

1. **多模块数据流**：如何让 13 个模块协同工作
2. **AI Tool Calling**：如何让 AI 调用系统工具获取真实数据
3. **自动化调度**：如何实现可靠的定时任务和工作流
4. **研究沉淀**：如何将分析结果、报告、AI 解释统一管理

### 解决方案

1. 统一 Portal + 全局搜索 + Run Center
2. BaseAITool + AIToolRegistry + 10 个内置工具
3. AutomationService + Scheduler + Workflow Engine
4. Research Workspace + 项目绑定 + 时间线 + 导出

### 项目成果

- 13 个核心模块完整实现
- 376+ 自动化测试
- 完整 Docker 部署方案
- 一键 Demo Pipeline
- 生产级监控和运维

### 未来扩展

- 分布式任务调度
- 更多 AI Provider
- 实时数据流
- 权限系统完善
