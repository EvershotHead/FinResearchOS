#!/usr/bin/env python3
"""Generate sample data for Automation & Scheduler."""
import json
import os

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", "data", "samples")
os.makedirs(SAMPLE_DIR, exist_ok=True)


def generate_sample_tasks():
    """Generate sample automation tasks."""
    return [
        {
            "task_id": "automation_task_daily_data_update",
            "name": "每日数据更新",
            "description": "每日自动更新市场数据并执行质量检查。",
            "task_type": "data_update",
            "status": "enabled",
            "schedule": {"schedule_type": "cron", "cron_expression": "0 8 * * 1-5", "timezone": "Asia/Shanghai"},
            "config": {"data_source": "sample", "fallback_to_sample": True},
            "tags": ["daily", "data"],
        },
        {
            "task_id": "automation_task_weekly_macro_report",
            "name": "每周宏观研究报告",
            "description": "每周一运行宏观分析并生成报告。",
            "task_type": "macro_analysis",
            "status": "enabled",
            "schedule": {"schedule_type": "cron", "cron_expression": "0 9 * * 1", "timezone": "Asia/Shanghai"},
            "config": {"macro_source": "sample", "generate_report": True, "generate_ai_summary": True},
            "tags": ["weekly", "macro"],
        },
        {
            "task_id": "automation_task_monthly_portfolio_review",
            "name": "每月组合风险复盘",
            "description": "每月运行组合风险分析和压力测试。",
            "task_type": "portfolio_analysis",
            "status": "enabled",
            "schedule": {"schedule_type": "cron", "cron_expression": "0 18 28 * *", "timezone": "Asia/Shanghai"},
            "config": {"portfolio_source": "sample", "run_stress_test": True, "generate_report": True},
            "tags": ["monthly", "portfolio"],
        },
        {
            "task_id": "automation_task_weekly_backtest_refresh",
            "name": "每周策略回测刷新",
            "description": "每周五刷新策略回测结果。",
            "task_type": "backtest_run",
            "status": "enabled",
            "schedule": {"schedule_type": "cron", "cron_expression": "0 18 * * 5", "timezone": "Asia/Shanghai"},
            "config": {"strategy_type": "momentum_rotation", "price_source": "sample", "generate_report": True},
            "tags": ["weekly", "backtest"],
        },
        {
            "task_id": "automation_task_project_pipeline",
            "name": "项目级研究流水线",
            "description": "执行宏观、回测、AI 总结和项目导出的完整流水线。",
            "task_type": "research_pipeline",
            "status": "enabled",
            "schedule": {"schedule_type": "manual"},
            "config": {"workspace_project_id": "sample_project_macro_rotation", "stop_on_failure": True},
            "tags": ["pipeline", "project"],
        },
    ]


def generate_sample_workflows():
    """Generate sample workflows."""
    return [
        {
            "workflow_id": "sample_workflow_macro_backtest",
            "name": "样例：宏观 + 回测 + AI 总结流水线",
            "description": "运行宏观分析、回测、AI 总结和项目导出。",
            "workspace_project_id": "sample_project_macro_rotation",
            "steps": [
                {
                    "step_id": "macro",
                    "name": "运行 MacroLab 宏观分析",
                    "task_type": "macro_analysis",
                    "config": {"macro_source": "sample", "generate_report": True},
                    "depends_on": [],
                    "output_key": "macro_result",
                },
                {
                    "step_id": "backtest",
                    "name": "运行 BacktestLab 动量轮动回测",
                    "task_type": "backtest_run",
                    "config": {"strategy_type": "momentum_rotation", "price_source": "sample", "generate_report": True},
                    "depends_on": ["macro"],
                    "output_key": "backtest_result",
                },
                {
                    "step_id": "summary",
                    "name": "生成 AI 项目摘要",
                    "task_type": "ai_summary",
                    "config": {"provider": "mock", "summary_type": "workspace_project", "save_as_note": True},
                    "depends_on": ["backtest"],
                    "output_key": "ai_summary",
                },
                {
                    "step_id": "export",
                    "name": "导出 Workspace Markdown",
                    "task_type": "workspace_export",
                    "config": {"format": "markdown"},
                    "depends_on": ["summary"],
                    "output_key": "export_result",
                },
            ],
        },
    ]


def generate_sample_notifications():
    """Generate sample notifications."""
    return [
        {
            "notification_id": "notification_sample_001",
            "task_id": "automation_task_weekly_backtest_refresh",
            "run_id": None,
            "level": "info",
            "title": "每周策略回测刷新已启用",
            "message": "每周五 18:00 自动运行动量轮动策略回测。",
            "channel": "in_app",
            "status": "read",
            "created_at": "2024-06-01T10:00:00",
        },
        {
            "notification_id": "notification_sample_002",
            "task_id": "automation_task_daily_data_update",
            "run_id": None,
            "level": "warning",
            "title": "数据更新任务配置提醒",
            "message": "当前使用 sample 数据源，生产环境请配置真实数据源。",
            "channel": "in_app",
            "status": "unread",
            "created_at": "2024-06-15T08:00:00",
        },
    ]


if __name__ == "__main__":
    print("Generating Automation sample data...")

    # Tasks
    tasks = generate_sample_tasks()
    path = os.path.join(SAMPLE_DIR, "automation_sample_tasks.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    # Workflows
    workflows = generate_sample_workflows()
    path = os.path.join(SAMPLE_DIR, "automation_sample_workflows.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(workflows, f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    # Notifications
    notifications = generate_sample_notifications()
    path = os.path.join(SAMPLE_DIR, "automation_sample_notifications.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(notifications, f, ensure_ascii=False, indent=2)
    print(f"Generated {path}")

    print("All Automation sample data generated.")
