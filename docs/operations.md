# Operations Center 系统运维中心

## 概述

Operations Center 用于监控 FinResearchOS 的运行状态、API 指标、后台任务、日志、审计记录、备份和安全配置，帮助系统长期稳定运行。

## 核心功能

### 1. 健康检查

- 系统整体状态（healthy/degraded/unhealthy）
- 各服务状态检查（backend、database、duckdb、scheduler、datahub、ai_provider、workspace、automation）
- 响应延迟监控
- 运行时间统计

### 2. API 指标

- 请求总数
- 错误总数和错误率
- 延迟百分位（P50、P95、P99）
- 慢请求统计
- Prometheus 格式导出

### 3. 日志系统

- 结构化 JSON 日志
- 按级别、模块、request_id 筛选
- 关键词搜索
- 敏感信息自动脱敏

### 4. 审计日志

- 关键操作记录
- 按模块、操作、结果筛选
- 支持 user/system/automation/ai 操作者类型

### 5. 配置检查

- 必需/可选环境变量检查
- Secret 脱敏显示
- 生产环境安全警告

### 6. 备份系统

- 创建配置备份
- 验证备份完整性
- 备份记录管理

### 7. 系统诊断

- 生成诊断报告
- 包含健康、配置、指标、错误、任务状态
- 自动脱敏敏感信息

## API 端点

### 健康检查

- `GET /api/v1/ops/health` - 综合健康检查
- `GET /api/v1/ops/liveness` - 存活检查
- `GET /api/v1/ops/readiness` - 就绪检查

### 指标

- `GET /api/v1/ops/metrics/summary` - 指标摘要
- `GET /api/v1/ops/metrics/prometheus` - Prometheus 格式

### 日志

- `GET /api/v1/ops/logs` - 查询日志
- `GET /api/v1/ops/errors` - 查询错误
- `GET /api/v1/ops/errors/{id}` - 获取错误详情

### 审计

- `GET /api/v1/ops/audit` - 查询审计事件

### 配置

- `GET /api/v1/ops/config/status` - 配置状态
- `GET /api/v1/ops/config/snapshot` - 配置快照

### 备份

- `POST /api/v1/ops/backups` - 创建备份
- `GET /api/v1/ops/backups` - 列出备份
- `GET /api/v1/ops/backups/{id}` - 获取备份详情
- `POST /api/v1/ops/backups/{id}/verify` - 验证备份

### 诊断

- `POST /api/v1/ops/diagnostics` - 生成诊断报告

### 系统

- `GET /api/v1/ops/system/info` - 系统信息

## 使用方法

### 查看系统健康

访问 `/operations` 页面，查看系统状态概览。

### 查询日志

在 Operations 页面"日志"标签中筛选和搜索日志。

### 生成诊断报告

1. 切换到"诊断"标签
2. 点击"生成诊断报告"
3. 查看报告内容

### 创建备份

1. 切换到"备份"标签
2. 点击"创建备份"
3. 验证备份完整性

## 安全说明

- Secret 在所有输出中自动脱敏
- 日志不记录 API Key 明文
- 诊断报告不包含敏感配置
- 审计日志记录关键操作
