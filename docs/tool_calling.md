# AICopilot 工具调用文档

## 概述

AICopilot 通过工具调用访问系统内数据和分析结果。本文档说明每个工具的用途、输入输出和使用示例。

## 工具列表

### 1. data_summary

**用途：** 查询系统中可用的数据源、样本数据集和资产覆盖情况。

**输入：**
```json
{
  "query_type": "data_sources | sample_data | uploaded_files | asset_coverage",
  "symbol": "CSI300"
}
```

**输出：**
```json
{
  "tool_name": "data_summary",
  "status": "success",
  "data": {
    "available_sources": [...],
    "sample_datasets": [...]
  }
}
```

**示例问题：**
- "系统有哪些可用的数据源？"
- "查看样本数据集"

---

### 2. asset_analysis

**用途：** 读取并解释 Asset Terminal 单资产分析结果。

**输入：**
```json
{
  "symbol": "000001.SZ",
  "run_id": null
}
```

**输出：**
```json
{
  "tool_name": "asset_analysis",
  "status": "success",
  "summary": {
    "annual_return": 0.15,
    "sharpe_ratio": 1.2,
    "max_drawdown": -0.1
  }
}
```

**示例问题：**
- "分析一下资产表现"
- "查看最近的资产分析结果"

---

### 3. factor_result

**用途：** 读取并解释 FactorLab 多因子分析结果。

**输入：**
```json
{
  "run_id": null,
  "factor_name": "momentum_20",
  "include_series": false
}
```

**输出：**
```json
{
  "tool_name": "factor_result",
  "status": "success",
  "data": {
    "ic_summary": [...],
    "group_backtest": [...],
    "quality_warnings": [...]
  }
}
```

**示例问题：**
- "解释因子分析结果"
- "momentum_20 因子的 ICIR 是多少？"

---

### 4. event_study_result

**用途：** 读取并解释 EventLab 事件研究结果。

**输入：**
```json
{
  "run_id": null,
  "event_type": "earnings",
  "car_window": [-3, 3]
}
```

**输出：**
```json
{
  "tool_name": "event_study_result",
  "status": "success",
  "data": {
    "car_summary": [...],
    "group_results": [...]
  }
}
```

**示例问题：**
- "解释事件研究结果"
- "事件对股价有什么影响？"

---

### 5. macro_result

**用途：** 读取并解释 MacroLab 宏观分析结果。

**输入：**
```json
{
  "run_id": null,
  "include_rotation_signals": true
}
```

**输出：**
```json
{
  "tool_name": "macro_result",
  "status": "success",
  "data": {
    "current_regime": "recovery",
    "category_scores": {...},
    "rotation_signals": [...]
  }
}
```

**示例问题：**
- "当前宏观周期是什么？"
- "宏观轮动信号是什么？"

---

### 6. portfolio_result

**用途：** 读取并解释 PortfolioLab 组合分析结果。

**输入：**
```json
{
  "run_id": null,
  "include_stress": true,
  "include_optimization": true
}
```

**输出：**
```json
{
  "tool_name": "portfolio_result",
  "status": "success",
  "data": {
    "risk_metrics": {...},
    "risk_contributions": [...],
    "stress_results": [...]
  }
}
```

**示例问题：**
- "分析组合风险"
- "查看风险贡献"

---

### 7. backtest_result

**用途：** 读取并解释 BacktestLab 回测结果。

**输入：**
```json
{
  "run_id": null,
  "include_trades": false,
  "include_positions": false,
  "include_sensitivity": true
}
```

**输出：**
```json
{
  "tool_name": "backtest_result",
  "status": "success",
  "summary": {
    "total_return": 0.25,
    "sharpe_ratio": 1.5,
    "max_drawdown": -0.15
  }
}
```

**示例问题：**
- "解释最近的回测结果"
- "回测的最大回撤是多少？"

---

### 8. report_generation

**用途：** 生成研究报告段落。

**输入：**
```json
{
  "report_type": "backtest | factor | event | macro | portfolio | memo",
  "run_id": null,
  "section_type": "summary | methodology | risk_analysis | conclusion"
}
```

**输出：**
```json
{
  "tool_name": "report_generation",
  "status": "success",
  "data": {
    "content": "## 摘要\n\n...",
    "format": "markdown"
  }
}
```

**示例问题：**
- "生成回测报告摘要"
- "写一段风险分析"

---

### 9. methodology_lookup

**用途：** 查询项目文档中的方法论说明。

**输入：**
```json
{
  "query": "ICIR 是什么？",
  "top_k": 5
}
```

**输出：**
```json
{
  "tool_name": "methodology_lookup",
  "status": "success",
  "data": {
    "matches": [
      {
        "source": "model_methodology.md",
        "section": "因子分析",
        "content": "...",
        "score": 0.85
      }
    ]
  }
}
```

**示例问题：**
- "什么是 Sharpe Ratio？"
- "解释最大回撤的计算方法"

---

### 10. sql_readonly

**用途：** 对系统数据库执行只读查询。

**输入：**
```json
{
  "query": "SELECT * FROM ohlcv LIMIT 10",
  "limit": 100
}
```

**输出：**
```json
{
  "tool_name": "sql_readonly",
  "status": "success",
  "data": {
    "columns": ["symbol", "date", "close"],
    "rows": [...],
    "total_rows": 10
  }
}
```

**安全限制：**
- 只允许 SELECT
- 默认 LIMIT 100
- 禁止 INSERT/UPDATE/DELETE
- 禁止多条语句

---

## 工具调用流程

```
用户问题
→ IntentRouter 识别意图
→ 选择相关工具
→ 安全检查
→ 执行工具
→ 收集结果
→ LLM 生成回答
→ 安全过滤
→ 返回用户
```

## 工具调用记录

每次工具调用都会记录：

```json
{
  "tool_call_id": "tc_...",
  "tool_name": "backtest_result",
  "tool_input": {...},
  "tool_output_summary": {...},
  "status": "success",
  "latency_ms": 120,
  "created_at": "2026-06-01T12:00:00"
}
```

用户可在前端查看工具调用记录，便于审计和复现。

## 跨模块工具调用

AICopilot 支持同时调用多个工具进行跨模块分析：

- 宏观 + 组合诊断
- 回测 + 组合诊断
- 因子 + 回测诊断
- 事件 + 资产诊断

## 故障处理

工具调用失败时：
- 返回错误信息
- 继续生成部分回答
- 说明哪个工具失败
- 不让整个对话崩溃
