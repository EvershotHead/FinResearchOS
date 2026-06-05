# FinResearchOS

<p align="center">
  <strong>金融研究操作系统</strong><br>
  资产分析、风险指标与投资研究的一站式平台
</p>

<p align="center">
  <strong>中文</strong> | <a href="README.md">English</a>
</p>

---

## 功能模块

| 模块 | 说明 |
|------|------|
| **资产终端** | 单资产分析 — 收益、波动率、夏普比率、VaR、CVaR |
| **因子实验室** | 多因子研究 — IC 分析、分组回测、多空组合评估 |
| **事件研究** | 事件研究 — AAR/CAAR、显著性检验、分组异质性分析 |
| **宏观研究** | 宏观分析 — 宏观评分、经济周期识别、资产轮动信号 |
| **组合管理** | 组合优化、风险分析、压力测试、业绩归因 |
| **策略回测** | 策略回测 — 5+ 策略、交易成本、敏感性分析 |
| **AI 助手** | 智能研究助手 — 工具调用、RAG 知识库、跨模块诊断 |
| **研究工作台** | 研究项目管理 — 笔记、任务、假设、模板、导出 |
| **自动化中心** | 定时任务、工作流流水线、通知系统 |
| **运维中心** | 健康监控、API 指标、日志、审计、备份、诊断 |
| **统一门户** | 统一仪表盘 — 全局搜索、运行/报告中心、Demo 模式 |
| **数据源** | CSV 上传、Tushare API、AKShare 集成 |

## 快速开始

### Docker Compose（推荐）

```bash
cp .env.example .env
# 编辑 .env 填入你的 Tushare Token（可选）
docker compose up --build
# 前端: http://localhost:3000
# API 文档: http://localhost:3000/api/docs
```

### 手动部署

**后端：**
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**前端：**
```bash
cd frontend
npm install
npm run dev
```

## 使用说明

### 资产分析
进入 **资产终端** → 输入代码（如 `sample_ohlcv`）→ 选择日期范围 → 点击 **分析**

### 因子研究
进入 **因子实验室** → 选择数据源、因子、Horizon → 点击 **运行因子分析** → 查看 IC 分析、分组回测、因子分布

### 事件研究
进入 **事件研究** → 配置事件来源、模型、窗口 → 点击 **运行事件研究** → 查看 AAR/CAAR、CAR 汇总、分组分析

### 宏观分析
进入 **宏观研究** → 选择指标、周期模型 → 点击 **运行宏观分析** → 查看评分、周期时间线、轮动信号

### 组合分析
进入 **组合管理** → 选择资产、优化方法 → 点击 **运行组合分析** → 查看优化结果、风险分析、压力测试、业绩归因

### 策略回测
进入 **策略回测** → 选择策略、参数 → 点击 **运行回测** → 查看绩效、风险指标、交易记录、敏感性分析

### AI 助手
进入 **AI 助手** → 输入问题（如"解释最近一次回测结果"）→ AI 调用工具获取数据并解释

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                      统一门户                            │
├─────────────────────────────────────────────────────────┤
│ 资产终端 │ 因子实验室 │ 事件研究 │ 宏观研究              │
├─────────────────────────────────────────────────────────┤
│ 组合管理 │ 策略回测   │ AI 助手  │ 报告中心              │
├─────────────────────────────────────────────────────────┤
│ 研究工作台 │ 自动化中心 │ 运维中心                       │
├─────────────────────────────────────────────────────────┤
│              FastAPI 后端 + DuckDB 存储                  │
└─────────────────────────────────────────────────────────┘
```

**技术栈：** FastAPI + Next.js 14 + Tailwind CSS + DuckDB

**后端分层：** API → Service → Provider → Data

## 项目结构

```
FinResearchOS/
├── backend/
│   ├── app/
│   │   ├── api/           # 14 个 API 路由
│   │   ├── services/      # 业务逻辑（分析、AI、自动化、工作台、运维、治理、门户）
│   │   ├── providers/     # 数据源（CSV、Tushare、AKShare）
│   │   ├── schemas/       # Pydantic 模型
│   │   ├── core/          # 配置、数据库
│   │   ├── middleware/     # 安全、日志、请求上下文
│   │   └── main.py
│   ├── data/samples/      # 样本数据（CSV/JSON）
│   ├── tests/             # 574 个测试
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── app/           # 21 个 Next.js 页面
│   │   ├── components/    # 导航栏
│   │   └── lib/           # API 客户端、i18n
│   ├── package.json
│   └── Dockerfile
├── scripts/               # 工具脚本
├── docs/                  # 文档
├── docker-compose.yml
└── .env.example
```

## 开发

```bash
# 运行后端测试
cd backend && python -m pytest tests/ -v

# 前端构建检查
cd frontend && npm run build

# 生成样本数据
python scripts/generate_all_sample_data.py

# 运行 Demo 流水线
python scripts/run_demo_pipeline.py
```

## AI Provider 配置

AICopilot 开箱即用（MockProvider，无需 API Key）。如需使用真实 LLM：

```bash
# OpenAI 兼容（OpenAI、DeepSeek、Moonshot 等）
export OPENAI_COMPATIBLE_API_KEY=your_key
export OPENAI_COMPATIBLE_BASE_URL=https://api.openai.com/v1
export OPENAI_COMPATIBLE_MODEL=gpt-4

# Claude 兼容（Anthropic）
export CLAUDE_API_KEY=your_key
export CLAUDE_BASE_URL=https://api.anthropic.com
export CLAUDE_MODEL=claude-3-sonnet-20240229

# 本地模型（Ollama、vLLM 等）
export LOCAL_LLM_BASE_URL=http://localhost:11434/v1
export LOCAL_LLM_MODEL=llama2
```

## 技术亮点

- **574 个自动化测试** — pytest 后端测试，TypeScript 类型检查
- **中英文 i18n** — 设置页面可切换语言
- **Docker 部署** — Next.js API 代理，单端口访问
- **生产就绪** — 安全头、请求日志、审计追踪、Secret 脱敏
- **金融模型** — IC/Rank IC、AR/CAR/AAR/CAAR、VaR/CVaR、周期识别

## 文档

- [快速入门](docs/getting_started.md)
- [用户手册](docs/user_manual.md)
- [开发者指南](docs/developer_guide.md)
- [API 参考](docs/api_reference.md)

## 许可证

MIT — 详见 [LICENSE](LICENSE)

## 免责声明

**本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。所有分析结果依赖历史数据、模型假设和参数设定，不能保证未来表现。**

This system is for financial research, education, and data analysis only. It does not constitute investment advice.
