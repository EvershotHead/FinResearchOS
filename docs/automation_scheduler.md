# Automation & Scheduler 自动化任务与研究流水线

## 概述

Automation & Scheduler 是 FinResearchOS 的自动化引擎，用于定时运行数据更新、分析任务、报告生成和 AI 总结，并将结果自动沉淀到 Research Workspace。

## 核心功能

### 1. 任务管理

- 创建、编辑、启用、禁用、删除自动化任务
- 支持 12 种任务类型
- 任务状态：启用、禁用、暂停、归档

### 2. 调度系统

支持 4 种调度类型：

| 类型 | 说明 |
|------|------|
| manual | 手动触发 |
| once | 一次性定时任务 |
| interval | 周期任务（秒/分/时/天） |
| cron | Cron 表达式 |

#### Cron 示例

```
0 9 * * 1       每周一 09:00
30 18 * * 1-5   工作日 18:30
0 8 1 * *       每月 1 日 08:00
0 18 * * 5      每周五 18:00
```

### 3. 任务类型

| 类型 | 说明 |
|------|------|
| data_update | 数据更新 |
| data_quality_check | 数据质量检查 |
| asset_analysis | Asset Terminal 分析 |
| factor_analysis | FactorLab 分析 |
| event_study | EventLab 事件研究 |
| macro_analysis | MacroLab 宏观分析 |
| portfolio_analysis | PortfolioLab 组合分析 |
| backtest_run | BacktestLab 策略回测 |
| report_generation | 报告生成 |
| ai_summary | AI 摘要 |
| workspace_export | Workspace 导出 |
| research_pipeline | 研究流水线 |

### 4. 执行引擎

- 手动立即运行（Run Now）
- 失败重试（可配置重试次数和延迟）
- 任务超时控制
- 并发控制（同一任务不允许并发运行）
- 执行日志记录

### 5. 工作流 Pipeline

支持多步骤研究流水线：

- 步骤依赖关系
- 上一步输出传给下一步
- 失败停止或继续策略
- 自动绑定到 Workspace

### 6. 通知系统

- in-app 通知（已实现）
- webhook 通知（基础实现）
- email 通知（预留）

### 7. Workspace 集成

- 自动绑定运行结果到项目
- 自动生成 timeline event
- 自动写入 project item

### 8. 内置模板

| 模板 | 说明 | 默认调度 |
|------|------|----------|
| daily_data_update | 每日数据更新 | 工作日 08:00 |
| weekly_macro_report | 每周宏观报告 | 每周一 09:00 |
| monthly_portfolio_review | 每月组合复盘 | 每月 28 日 18:00 |
| weekly_backtest_refresh | 每周回测刷新 | 每周五 18:00 |
| project_research_pipeline | 项目研究流水线 | 手动 |

## 使用方法

### 创建自动化任务

1. 访问 `/automation` 页面
2. 点击"新建任务"或"从模板创建"
3. 配置任务名称、类型、调度、参数
4. 创建任务

### 手动运行任务

1. 在任务列表中点击"Run Now"
2. 或在任务详情页点击"Run Now"
3. 查看运行状态和日志

### 创建研究流水线

1. 点击"新建任务"
2. 选择"研究流水线"类型
3. 配置 workflow 步骤
4. 运行流水线

### 查看运行历史

1. 进入任务详情页
2. 切换到"运行历史"标签
3. 查看每次运行的状态、耗时、日志

## API 端点

### Dashboard

- `GET /api/v1/automation/dashboard` - 获取概览

### 任务管理

- `POST /api/v1/automation/tasks` - 创建任务
- `GET /api/v1/automation/tasks` - 列出任务
- `GET /api/v1/automation/tasks/{id}` - 获取任务详情
- `PATCH /api/v1/automation/tasks/{id}` - 更新任务
- `POST /api/v1/automation/tasks/{id}/enable` - 启用任务
- `POST /api/v1/automation/tasks/{id}/disable` - 禁用任务
- `DELETE /api/v1/automation/tasks/{id}` - 删除任务
- `POST /api/v1/automation/tasks/{id}/run` - 手动运行

### 运行记录

- `GET /api/v1/automation/runs` - 列出运行
- `GET /api/v1/automation/runs/{id}` - 获取运行详情
- `GET /api/v1/automation/runs/{id}/logs` - 获取运行日志
- `POST /api/v1/automation/runs/{id}/cancel` - 取消运行

### 模板

- `GET /api/v1/automation/templates` - 列出模板
- `POST /api/v1/automation/templates/{id}/create` - 从模板创建

### 工作流

- `POST /api/v1/automation/workflows` - 创建工作流
- `GET /api/v1/automation/workflows` - 列出工作流
- `POST /api/v1/automation/workflows/{id}/run` - 运行工作流

### 通知

- `GET /api/v1/automation/notifications` - 列出通知
- `POST /api/v1/automation/notifications/{id}/read` - 标记已读
- `POST /api/v1/automation/notifications/read-all` - 全部已读

## 典型使用场景

### 场景 1：每日市场数据更新

```
每天 08:00 自动运行：
1. 更新市场行情数据
2. 执行数据质量检查
3. 如果失败，重试 2 次
4. 如果仍失败，发送通知
```

### 场景 2：每周宏观策略报告

```
每周一 09:00 自动运行：
1. 运行 MacroLab 宏观分析
2. 生成宏观研究报告
3. 调用 AICopilot 生成摘要
4. 绑定到 Research Workspace project
```

### 场景 3：策略回测刷新

```
每周五 18:00 自动运行：
1. 运行 BacktestLab 动量轮动回测
2. 生成回测报告
3. 记录结果摘要
```

## 已知限制

1. MVP 使用单进程调度器，适合个人服务器和本地研究环境
2. 生产级多 worker 部署需要分布式锁或 Celery/Redis
3. 不支持复杂的 DAG 可视化编辑
4. webhook 通知为基础实现
5. 不支持真正的任务取消（只能标记状态）
