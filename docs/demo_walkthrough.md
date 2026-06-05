# Demo Walkthrough

## Demo Story：从宏观研究到策略回测再到 AI 总结

### 准备工作

1. 启动系统：`docker compose up --build` 或本地启动
2. 生成样本数据：`python scripts/generate_all_sample_data.py`

### Step 1: 打开 Portal Dashboard

访问 http://localhost:3000/portal

查看：
- 系统状态
- 模块卡片
- 研究流程图
- 最近运行

### Step 2: 运行 Demo Pipeline

访问 http://localhost:3000/demo

点击"运行 Sample Pipeline"或运行：
```bash
python scripts/run_demo_pipeline.py
```

### Step 3: 查看 BacktestLab 结果

访问 http://localhost:3000/backtestlab

查看：
- 策略类型：动量轮动
- 总收益、年化收益、夏普比率
- 最大回撤
- 交易记录

### Step 4: 让 AICopilot 解释结果

访问 http://localhost:3000/copilot

输入："解释最近一次回测结果"

AICopilot 会：
- 调用 BacktestResultTool
- 读取回测摘要
- 生成结构化解释

### Step 5: 查看 Workspace 项目

访问 http://localhost:3000/workspace

查看：
- 研究项目
- 绑定的运行
- 研究笔记
- 任务清单

### Step 6: 查看 Operations 状态

访问 http://localhost:3000/operations

查看：
- 系统健康
- API 指标
- 日志
- 审计记录

### Step 7: 导出研究报告

在 Workspace 项目中点击"导出 Markdown"

## 重要声明

**所有 demo 数据均为 synthetic sample data，不代表真实市场结论。**

本系统仅用于金融研究、学习和模型实验，不构成任何投资建议。
