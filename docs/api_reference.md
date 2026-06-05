# API Reference

## 概述

FinResearchOS 提供 RESTful API，所有端点以 `/api/v1/` 为前缀。

**Base URL**: `http://localhost:8000`

---

## Portal API

### Dashboard

```
GET /api/v1/portal/dashboard
```

获取 Portal 仪表盘数据，包括系统状态、模块列表、最近运行、最近报告等。

### Modules

```
GET /api/v1/portal/modules          # 列出所有模块
GET /api/v1/portal/modules/{id}     # 获取模块详情
```

### Search

```
GET /api/v1/portal/search?q={query}&type={type}&module={module}
```

全局搜索，支持搜索模块、运行、报告、项目、文档。

### Runs

```
GET /api/v1/portal/runs             # 列出所有运行
GET /api/v1/portal/runs/{run_id}    # 获取运行详情
```

### Reports

```
GET /api/v1/portal/reports          # 列出所有报告
GET /api/v1/portal/reports/{id}     # 获取报告详情
```

### Settings

```
GET /api/v1/portal/settings         # 获取设置
PATCH /api/v1/portal/settings       # 更新设置
```

---

## BacktestLab API

### Strategies

```
GET /api/v1/backtest/strategies     # 列出可用策略
```

### Run Backtest

```
POST /api/v1/backtest/run
```

请求体：
```json
{
  "strategy_type": "momentum_rotation",
  "price_source": "sample",
  "start_date": "2020-01-01",
  "end_date": "2025-12-31",
  "frequency": "monthly",
  "initial_capital": 1000000,
  "strategy_params": {
    "lookback": 12,
    "top_n": 2
  }
}
```

### Get Result

```
GET /api/v1/backtest/runs/{run_id}
```

---

## MacroLab API

### Analyze

```
POST /api/v1/macro/analyze
```

### Get Result

```
GET /api/v1/macro/runs/{run_id}
```

---

## PortfolioLab API

### Analyze

```
POST /api/v1/portfolio/analyze
```

### Get Result

```
GET /api/v1/portfolio/runs/{run_id}
```

---

## FactorLab API

### Analyze

```
POST /api/v1/factors/analyze
```

### List Factors

```
GET /api/v1/factors/list
```

---

## EventLab API

### Run Study

```
POST /api/v1/events/run-study
```

### Get Result

```
GET /api/v1/events/runs/{run_id}
```

---

## AICopilot API

### Chat

```
POST /api/v1/ai/chat
```

请求体：
```json
{
  "message": "解释 Sharpe Ratio",
  "provider": "mock",
  "use_tools": true,
  "use_rag": true
}
```

### Providers

```
GET /api/v1/ai/providers           # 列出 Provider
POST /api/v1/ai/providers/test     # 测试 Provider
```

### Tools

```
GET /api/v1/ai/tools               # 列出工具
POST /api/v1/ai/tools/run          # 运行工具
```

---

## Workspace API

### Projects

```
POST /api/v1/workspace/projects    # 创建项目
GET /api/v1/workspace/projects     # 列出项目
GET /api/v1/workspace/projects/{id} # 获取项目详情
```

### Notes

```
POST /api/v1/workspace/projects/{id}/notes
GET /api/v1/workspace/projects/{id}/notes
```

### Tasks

```
POST /api/v1/workspace/projects/{id}/tasks
GET /api/v1/workspace/projects/{id}/tasks
POST /api/v1/workspace/tasks/{id}/complete
```

### Export

```
POST /api/v1/workspace/projects/{id}/export
```

---

## Automation API

### Tasks

```
POST /api/v1/automation/tasks      # 创建任务
GET /api/v1/automation/tasks       # 列出任务
POST /api/v1/automation/tasks/{id}/run  # 运行任务
```

### Runs

```
GET /api/v1/automation/runs        # 列出运行
GET /api/v1/automation/runs/{id}   # 获取运行详情
```

### Workflows

```
POST /api/v1/automation/workflows  # 创建工作流
POST /api/v1/automation/workflows/{id}/run  # 运行工作流
```

---

## Operations API

### Health

```
GET /api/v1/ops/health             # 综合健康检查
GET /api/v1/ops/liveness           # 存活检查
GET /api/v1/ops/readiness          # 就绪检查
```

### Metrics

```
GET /api/v1/ops/metrics/summary    # 指标摘要
GET /api/v1/ops/metrics/prometheus # Prometheus 格式
```

### Logs

```
GET /api/v1/ops/logs               # 查询日志
GET /api/v1/ops/errors             # 查询错误
```

### Audit

```
GET /api/v1/ops/audit              # 查询审计事件
```

### Backup

```
POST /api/v1/ops/backups           # 创建备份
GET /api/v1/ops/backups            # 列出备份
```

### Diagnostics

```
POST /api/v1/ops/diagnostics       # 生成诊断报告
```

---

## 错误响应

所有错误响应格式：

```json
{
  "detail": "Error message"
}
```

常见状态码：
- `200`: 成功
- `400`: 请求错误
- `404`: 资源未找到
- `500`: 服务器错误

---

## 认证

当前版本使用单用户模式，无需认证。未来版本将支持 API Key 认证。
