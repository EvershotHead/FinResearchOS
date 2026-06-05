#!/usr/bin/env python3
"""Generate sample data for Research Workspace."""
import json
import os

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", "data", "samples")
os.makedirs(SAMPLE_DIR, exist_ok=True)


def generate_sample_project():
    """Generate a sample research project."""
    return {
        "project_id": "sample_project_macro_rotation",
        "title": "样例研究：宏观状态下的多资产轮动策略",
        "description": "使用 MacroLab、PortfolioLab 和 BacktestLab 的 sample 数据研究宏观状态与多资产轮动策略表现。",
        "project_type": "multi_module_research",
        "status": "active",
        "priority": "high",
        "tags": ["sample", "macro", "backtest", "portfolio", "rotation"],
        "owner": "researcher",
        "start_date": "2024-01-01",
        "due_date": None,
        "created_at": "2024-06-01T10:00:00",
        "updated_at": "2024-06-15T14:30:00",
        "archived_at": None,
        "metadata": {},
    }


def generate_sample_notes():
    """Generate sample research notes."""
    return """# 样例研究笔记

## 2024-06-01 初步观察

使用 sample 数据运行了 MacroLab 分析，识别出当前宏观周期为"复苏"状态。

增长评分为正，通胀评分为中性，流动性评分较高。

## 2024-06-10 回测结果

运行了动量轮动回测（lookback=12, top_n=2）：
- 样本内总收益约 25%
- 夏普比率约 1.5
- 最大回撤约 -15%

交易成本对策略有明显拖累。

## 2024-06-15 组合分析

PortfolioLab 分析显示：
- 权益资产风险贡献最大
- 压力测试中 2020 疫情情景损失最大
- 宏观状态下表现差异明显

## 待验证

1. 策略在不同参数下的敏感性
2. 宏观周期切换时的策略表现
3. 交易成本假设的合理性
"""


def generate_sample_tasks():
    """Generate sample tasks."""
    return [
        {"task_id": "task_001", "title": "运行 MacroLab sample 宏观分析", "status": "done", "priority": "high"},
        {"task_id": "task_002", "title": "运行 BacktestLab 动量轮动回测", "status": "done", "priority": "high"},
        {"task_id": "task_003", "title": "运行 PortfolioLab 组合风险分析", "status": "done", "priority": "high"},
        {"task_id": "task_004", "title": "补充交易成本敏感性分析", "status": "todo", "priority": "medium"},
        {"task_id": "task_005", "title": "分析宏观周期切换时的策略表现", "status": "todo", "priority": "medium"},
        {"task_id": "task_006", "title": "生成项目级研究报告", "status": "todo", "priority": "low"},
        {"task_id": "task_007", "title": "使用 AICopilot 做跨模块诊断", "status": "todo", "priority": "medium"},
    ]


def generate_sample_hypotheses():
    """Generate sample hypotheses."""
    return [
        {
            "hypothesis_id": "hyp_001",
            "statement": "在复苏状态下，权益资产样本内表现可能相对较强。",
            "rationale": "MacroLab 结果显示增长动量为正时，权益资产收益较高。",
            "status": "untested",
            "confidence": None,
            "evidence_item_ids": [],
        },
        {
            "hypothesis_id": "hyp_002",
            "statement": "动量轮动策略可能降低组合最大回撤。",
            "rationale": "通过轮动到动量最强的资产，避免持有表现最差的资产。",
            "status": "inconclusive",
            "confidence": 0.6,
            "evidence_item_ids": ["item_backtest_run"],
        },
        {
            "hypothesis_id": "hyp_003",
            "statement": "交易成本假设对策略表现影响显著。",
            "rationale": "高换手率策略对佣金和滑点敏感。",
            "status": "untested",
            "confidence": None,
            "evidence_item_ids": [],
        },
    ]


def generate_sample_datasets():
    """Generate sample dataset references."""
    return [
        {
            "dataset_id": "ds_001",
            "name": "BacktestLab sample multi-asset prices",
            "data_source": "sample",
            "data_type": "price",
            "path_or_table": "data/samples/backtestlab_sample_prices.csv",
            "start_date": "2014-01-31",
            "end_date": "2025-12-31",
            "symbols": ["CSI300", "CGB10Y", "COMMODITY", "GOLD", "CASH"],
            "description": "用于策略回测的 synthetic sample 多资产价格数据。",
        },
        {
            "dataset_id": "ds_002",
            "name": "MacroLab sample macro indicators",
            "data_source": "sample",
            "data_type": "macro",
            "path_or_table": "data/samples/macrolab_sample_indicators.csv",
            "start_date": "2013-01-31",
            "end_date": "2025-12-31",
            "symbols": [],
            "description": "用于宏观分析的 sample 宏观指标数据。",
        },
    ]


if __name__ == "__main__":
    print("Generating Workspace sample data...")

    # Project
    project = generate_sample_project()
    path = os.path.join(SAMPLE_DIR, "workspace_sample_projects.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump([project], f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    # Notes
    notes = generate_sample_notes()
    path = os.path.join(SAMPLE_DIR, "workspace_sample_notes.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(notes)
    print(f"Generated {path}")

    # Tasks
    tasks = generate_sample_tasks()
    path = os.path.join(SAMPLE_DIR, "workspace_sample_tasks.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    # Hypotheses
    hypotheses = generate_sample_hypotheses()
    path = os.path.join(SAMPLE_DIR, "workspace_sample_hypotheses.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(hypotheses, f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    # Datasets
    datasets = generate_sample_datasets()
    path = os.path.join(SAMPLE_DIR, "workspace_sample_datasets.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(datasets, f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    print("All Workspace sample data generated.")
