# Research Workspace 研究工作流与项目管理中心

## 概述

Research Workspace 是 FinResearchOS 的研究项目管理中心，用于统一管理研究项目、分析运行、报告、AI 对话、笔记、任务、假设和数据集，让金融研究过程可追踪、可复盘、可导出。

## 核心功能

### 1. 研究项目管理

- 创建、编辑、删除、归档研究项目
- 支持 9 种项目类型（单资产、因子、事件、宏观、组合、回测、多模块、学术、自定义）
- 项目状态：活跃、暂停、已完成、已归档
- 优先级：低、中、高、紧急
- 标签管理

### 2. 分析运行绑定

- 将各模块的分析 run 绑定到研究项目
- 支持：Asset Terminal、FactorLab、EventLab、MacroLab、PortfolioLab、BacktestLab
- 自动解析 run 摘要

### 3. 研究笔记

- Markdown 格式笔记编辑
- 支持标签和关联 item
- 用于记录研究观察和结论

### 4. 任务清单

- 任务状态：待办、进行中、已完成、阻塞
- 优先级管理
- 完成任务自动记录时间线

### 5. 研究假设

- 假设状态：未测试、支持、拒绝、不确定
- 置信度评估
- 关联证据 item

### 6. 数据集引用

- 登记项目使用的数据集
- 记录数据源、类型、区间、资产范围

### 7. 项目时间线

- 自动记录所有项目活动
- 支持查看项目历史

### 8. 研究模板

内置 7 种研究模板：
- 单资产研究
- 因子研究
- 事件研究
- 宏观研究
- 组合风险研究
- 策略回测研究
- 多模块研究

### 9. 项目导出

- Markdown 导出
- HTML 导出
- 包含假设、数据集、运行、笔记、任务、时间线

### 10. AICopilot 集成

- 构建项目级 AI 上下文
- 生成项目研究备忘录
- 支持项目级问答

## 使用方法

### 创建研究项目

1. 访问 `/workspace` 页面
2. 点击"新建项目"或"从模板创建"
3. 填写项目信息
4. 创建项目

### 绑定分析运行

1. 进入项目详情页
2. 切换到"分析运行"标签
3. 点击"添加运行"
4. 输入 run_id 和相关信息

### 写研究笔记

1. 切换到"笔记"标签
2. 点击"新建笔记"
3. 使用 Markdown 编写内容
4. 保存笔记

### 创建研究假设

1. 切换到"假设"标签
2. 点击"新建假设"
3. 填写假设陈述和依据
4. 后续可更新状态和绑定证据

### 生成项目报告

1. 切换到"AI 上下文"标签
2. 点击"生成研究备忘录"
3. 或切换到"导出"标签导出 Markdown/HTML

## API 端点

### Dashboard

- `GET /api/v1/workspace/dashboard` - 获取工作台概览

### 项目管理

- `POST /api/v1/workspace/projects` - 创建项目
- `GET /api/v1/workspace/projects` - 列出项目
- `GET /api/v1/workspace/projects/{id}` - 获取项目详情
- `PATCH /api/v1/workspace/projects/{id}` - 更新项目
- `POST /api/v1/workspace/projects/{id}/archive` - 归档项目
- `DELETE /api/v1/workspace/projects/{id}` - 删除项目

### 项目 Items

- `POST /api/v1/workspace/projects/{id}/items` - 添加 item
- `GET /api/v1/workspace/projects/{id}/items` - 列出 items
- `DELETE /api/v1/workspace/projects/{id}/items/{item_id}` - 删除 item
- `POST /api/v1/workspace/projects/{id}/items/{item_id}/pin` - Pin/Unpin

### 笔记

- `POST /api/v1/workspace/projects/{id}/notes` - 创建笔记
- `GET /api/v1/workspace/projects/{id}/notes` - 列出笔记
- `PATCH /api/v1/workspace/notes/{id}` - 更新笔记
- `DELETE /api/v1/workspace/notes/{id}` - 删除笔记

### 任务

- `POST /api/v1/workspace/projects/{id}/tasks` - 创建任务
- `GET /api/v1/workspace/projects/{id}/tasks` - 列出任务
- `PATCH /api/v1/workspace/tasks/{id}` - 更新任务
- `POST /api/v1/workspace/tasks/{id}/complete` - 完成任务

### 假设

- `POST /api/v1/workspace/projects/{id}/hypotheses` - 创建假设
- `GET /api/v1/workspace/projects/{id}/hypotheses` - 列出假设
- `PATCH /api/v1/workspace/hypotheses/{id}` - 更新假设
- `POST /api/v1/workspace/hypotheses/{id}/evidence` - 绑定证据

### 数据集

- `POST /api/v1/workspace/projects/{id}/datasets` - 添加数据集
- `GET /api/v1/workspace/projects/{id}/datasets` - 列出数据集

### 时间线

- `GET /api/v1/workspace/projects/{id}/timeline` - 获取时间线

### 模板

- `GET /api/v1/workspace/templates` - 列出模板
- `POST /api/v1/workspace/templates/{id}/create` - 从模板创建

### AI 上下文

- `GET /api/v1/workspace/projects/{id}/ai-context` - 获取 AI 上下文
- `POST /api/v1/workspace/projects/{id}/research-memo` - 生成研究备忘录

### 导出

- `POST /api/v1/workspace/projects/{id}/export` - 导出项目

## 与 AICopilot 集成

AICopilot 可以读取项目上下文回答项目级问题：

```
总结这个项目目前的研究进展
这个项目还有哪些待验证问题？
根据项目已有结果生成一份研究备忘录
```

## 已知限制

1. 数据存储使用 JSON 文件，不适合大规模并发
2. 不支持实时协作
3. 导出功能不支持 ZIP 打包
4. 不支持版本控制
5. 笔记编辑器为基础 textarea
