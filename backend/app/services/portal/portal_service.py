"""Portal Service - manages unified portal, search, runs, reports, notifications, settings, demo, and help."""
import json
import os
import uuid
from datetime import datetime
from typing import Any, Optional


class PortalService:
    """Main service for Portal & System Integration functionality."""

    def __init__(self):
        self.store_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data", "portal"
        )
        os.makedirs(self.store_dir, exist_ok=True)
        self._settings_file = os.path.join(self.store_dir, "settings.json")

    # ── Persistence helpers ─────────────────────────────────────────────

    def _load_json(self, filepath: str) -> list | dict:
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_json(self, filepath: str, data):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def _gen_id(self, prefix: str) -> str:
        return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

    # ── Module Registry ─────────────────────────────────────────────────

    def list_modules(self) -> list:
        """List all available modules."""
        return [
            {
                "module_id": "datahub",
                "name": "DataHub",
                "display_name": "数据中台",
                "description": "管理数据源、数据集和数据质量",
                "path": "/data-sources",
                "category": "Data",
                "status": "available",
                "icon": "database",
                "tags": ["data", "upload", "quality"],
            },
            {
                "module_id": "asset_terminal",
                "name": "Asset Terminal",
                "display_name": "单资产研究",
                "description": "单资产分析，包含收益、风险、波动率和走势特征",
                "path": "/asset-terminal",
                "category": "Research",
                "status": "available",
                "icon": "chart",
                "tags": ["asset", "analysis", "risk"],
            },
            {
                "module_id": "factorlab",
                "name": "FactorLab",
                "display_name": "因子研究",
                "description": "多因子研究，包含 IC 分析、分组回测和因子评估",
                "path": "/factorlab",
                "category": "Research",
                "status": "available",
                "icon": "layers",
                "tags": ["factor", "ic", "backtest"],
            },
            {
                "module_id": "eventlab",
                "name": "EventLab",
                "display_name": "事件研究",
                "description": "事件冲击分析，包含 AR/CAR/AAR/CAAR 和显著性检验",
                "path": "/eventlab",
                "category": "Research",
                "status": "available",
                "icon": "zap",
                "tags": ["event", "abnormal", "return"],
            },
            {
                "module_id": "macrolab",
                "name": "MacroLab",
                "display_name": "宏观研究",
                "description": "宏观策略分析，包含宏观评分、周期识别和轮动信号",
                "path": "/macrolab",
                "category": "Research",
                "status": "available",
                "icon": "globe",
                "tags": ["macro", "regime", "rotation"],
            },
            {
                "module_id": "portfoliolab",
                "name": "PortfolioLab",
                "display_name": "组合风险",
                "description": "组合风险管理，包含风险贡献、压力测试和优化",
                "path": "/portfoliolab",
                "category": "Strategy & Portfolio",
                "status": "available",
                "icon": "pie-chart",
                "tags": ["portfolio", "risk", "optimization"],
            },
            {
                "module_id": "backtestlab",
                "name": "BacktestLab",
                "display_name": "策略回测",
                "description": "策略回测，包含 5+ 策略、交易成本、敏感性分析",
                "path": "/backtestlab",
                "category": "Strategy & Portfolio",
                "status": "available",
                "icon": "activity",
                "tags": ["backtest", "strategy", "performance"],
            },
            {
                "module_id": "reportlab",
                "name": "ReportLab",
                "display_name": "报告中心",
                "description": "报告生成和管理",
                "path": "/reports",
                "category": "Productivity",
                "status": "available",
                "icon": "file-text",
                "tags": ["report", "export"],
            },
            {
                "module_id": "aicopilot",
                "name": "AICopilot",
                "display_name": "智能助手",
                "description": "AI 驱动的研究助手，支持工具调用、RAG 和跨模块诊断",
                "path": "/copilot",
                "category": "Productivity",
                "status": "available",
                "icon": "bot",
                "tags": ["ai", "copilot", "assistant"],
            },
            {
                "module_id": "workspace",
                "name": "Research Workspace",
                "display_name": "研究工作台",
                "description": "研究项目管理，包含笔记、任务、假设和数据集",
                "path": "/workspace",
                "category": "Productivity",
                "status": "available",
                "icon": "folder",
                "tags": ["workspace", "project", "notes"],
            },
            {
                "module_id": "automation",
                "name": "Automation Center",
                "display_name": "自动化中心",
                "description": "自动化任务调度、工作流和通知",
                "path": "/automation",
                "category": "Automation & Operations",
                "status": "available",
                "icon": "clock",
                "tags": ["automation", "scheduler", "workflow"],
            },
            {
                "module_id": "operations",
                "name": "Operations Center",
                "display_name": "运维中心",
                "description": "系统监控、日志、审计、备份和诊断",
                "path": "/operations",
                "category": "Automation & Operations",
                "status": "available",
                "icon": "settings",
                "tags": ["operations", "monitoring", "backup"],
            },
        ]

    def get_module(self, module_id: str) -> Optional[dict]:
        """Get module by ID."""
        modules = self.list_modules()
        for m in modules:
            if m["module_id"] == module_id:
                return m
        return None

    def get_navigation_tree(self) -> list:
        """Get navigation tree grouped by category."""
        modules = self.list_modules()
        groups = {}

        category_order = ["Data", "Research", "Strategy & Portfolio", "Productivity", "Automation & Operations"]

        for mod in modules:
            cat = mod.get("category", "Other")
            if cat not in groups:
                groups[cat] = {"name": cat, "modules": []}
            groups[cat]["modules"].append({
                "module_id": mod["module_id"],
                "name": mod["name"],
                "display_name": mod["display_name"],
                "path": mod["path"],
                "icon": mod.get("icon"),
            })

        return [groups[cat] for cat in category_order if cat in groups]

    def get_quick_actions(self) -> list:
        """Get all quick actions."""
        return [
            {"action_id": "open_asset_terminal", "label": "Open Asset Terminal", "module": "asset_terminal", "action_type": "navigate", "path": "/asset-terminal", "risk_level": "low"},
            {"action_id": "open_factorlab", "label": "Open FactorLab", "module": "factorlab", "action_type": "navigate", "path": "/factorlab", "risk_level": "low"},
            {"action_id": "open_eventlab", "label": "Open EventLab", "module": "eventlab", "action_type": "navigate", "path": "/eventlab", "risk_level": "low"},
            {"action_id": "open_macrolab", "label": "Open MacroLab", "module": "macrolab", "action_type": "navigate", "path": "/macrolab", "risk_level": "low"},
            {"action_id": "open_portfoliolab", "label": "Open PortfolioLab", "module": "portfoliolab", "action_type": "navigate", "path": "/portfoliolab", "risk_level": "low"},
            {"action_id": "open_backtestlab", "label": "Open BacktestLab", "module": "backtestlab", "action_type": "navigate", "path": "/backtestlab", "risk_level": "low"},
            {"action_id": "open_copilot", "label": "Open AICopilot", "module": "aicopilot", "action_type": "navigate", "path": "/copilot", "risk_level": "low"},
            {"action_id": "open_workspace", "label": "Open Workspace", "module": "workspace", "action_type": "navigate", "path": "/workspace", "risk_level": "low"},
            {"action_id": "open_automation", "label": "Open Automation", "module": "automation", "action_type": "navigate", "path": "/automation", "risk_level": "low"},
            {"action_id": "open_operations", "label": "Open Operations", "module": "operations", "action_type": "navigate", "path": "/operations", "risk_level": "low"},
            {"action_id": "create_workspace_project", "label": "Create Workspace Project", "module": "workspace", "action_type": "api", "api_endpoint": "/api/v1/workspace/projects", "risk_level": "low"},
            {"action_id": "run_sample_backtest", "label": "Run Sample Backtest", "module": "backtestlab", "action_type": "api", "api_endpoint": "/api/v1/backtest/run", "requires_confirmation": True, "risk_level": "medium"},
            {"action_id": "create_backup", "label": "Create Backup", "module": "operations", "action_type": "api", "api_endpoint": "/api/v1/ops/backups", "requires_confirmation": True, "risk_level": "medium"},
            {"action_id": "rebuild_rag_index", "label": "Rebuild AI Knowledge Index", "module": "aicopilot", "action_type": "api", "api_endpoint": "/api/v1/ai/rag/reindex", "risk_level": "low"},
            {"action_id": "open_settings", "label": "Open Settings", "module": "settings", "action_type": "navigate", "path": "/settings", "risk_level": "low"},
            {"action_id": "open_help", "label": "Open Help", "module": "help", "action_type": "navigate", "path": "/help", "risk_level": "low"},
        ]

    # ── Dashboard ───────────────────────────────────────────────────────

    def get_dashboard(self) -> dict:
        """Get portal dashboard data."""
        warnings = []

        # System status
        system_status = {"status": "unknown", "environment": "development"}
        try:
            from ..ops.ops_service import ops_service
            health = ops_service.check_health()
            system_status = {"status": health["status"], "environment": health.get("environment", "development"), "uptime_seconds": health.get("uptime_seconds"), "version": health.get("version")}
        except Exception as e:
            warnings.append(f"Failed to get system health: {e}")

        # Modules
        modules = self.list_modules()

        # Recent runs
        recent_runs = self._get_recent_runs()

        # Recent reports
        recent_reports = self._get_recent_reports()

        # Recent projects
        recent_projects = self._get_recent_projects()

        # Recent activity
        recent_activity = self._get_recent_activity()

        # Notifications
        notifications = self._get_notifications()

        # Quick actions
        quick_actions = self.get_quick_actions()

        # Metrics summary
        metrics_summary = {}
        try:
            from ..ops.ops_service import ops_service
            metrics_summary = ops_service.get_metrics_summary()
        except Exception:
            pass

        return {
            "system_status": system_status,
            "modules": modules,
            "recent_runs": recent_runs,
            "recent_reports": recent_reports,
            "recent_projects": recent_projects,
            "recent_activity": recent_activity,
            "notifications": notifications,
            "quick_actions": quick_actions,
            "metrics_summary": metrics_summary,
            "warnings": warnings,
        }

    def _get_recent_runs(self) -> list:
        """Get recent runs from all modules."""
        runs = []

        # BacktestLab runs
        try:
            from ...api.backtest import backtest_runs
            for run_id, run in list(backtest_runs.items())[-5:]:
                runs.append({
                    "run_id": run_id,
                    "module": "backtestlab",
                    "run_type": "backtest",
                    "title": f"Backtest: {run.get('summary', {}).get('strategy_type', 'unknown')}",
                    "status": run.get("status", "unknown"),
                    "created_at": run.get("created_at", datetime.now().isoformat()),
                    "summary": run.get("summary", {}),
                    "path": "/backtestlab",
                })
        except Exception:
            pass

        # MacroLab runs
        try:
            from ...api.macro import macro_runs
            for run_id, run in list(macro_runs.items())[-3:]:
                runs.append({
                    "run_id": run_id,
                    "module": "macrolab",
                    "run_type": "macro",
                    "title": f"Macro: {run.get('summary', {}).get('current_regime', 'analysis')}",
                    "status": run.get("status", "success"),
                    "created_at": run.get("created_at", datetime.now().isoformat()),
                    "summary": run.get("summary", {}),
                    "path": "/macrolab",
                })
        except Exception:
            pass

        # FactorLab runs
        try:
            from ...api.factors import factor_runs
            for run_id, run in list(factor_runs.items())[-3:]:
                runs.append({
                    "run_id": run_id,
                    "module": "factorlab",
                    "run_type": "factor",
                    "title": f"Factor Analysis",
                    "status": run.get("status", "success"),
                    "created_at": run.get("created_at", datetime.now().isoformat()),
                    "summary": run.get("summary", {}),
                    "path": "/factorlab",
                })
        except Exception:
            pass

        # Sort by created_at
        runs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return runs[:10]

    def _get_recent_reports(self) -> list:
        """Get recent reports."""
        reports = []
        # Reports are typically generated in-memory, so we collect from various sources
        # For MVP, return empty or collect from workspace exports
        try:
            from ..workspace.workspace_service import workspace_service
            # Check workspace exports
            exports = workspace_service._load_json(workspace_service._exports_file)
            for exp in exports[-5:]:
                reports.append({
                    "report_id": exp.get("export_id", ""),
                    "report_type": exp.get("format", "markdown"),
                    "title": f"Workspace Export",
                    "module": "workspace",
                    "created_at": exp.get("created_at", datetime.now().isoformat()),
                    "format": exp.get("format", "markdown"),
                    "path": "/workspace",
                })
        except Exception:
            pass
        return reports[:10]

    def _get_recent_projects(self) -> list:
        """Get recent workspace projects."""
        try:
            from ..workspace.workspace_service import workspace_service
            projects = workspace_service.list_projects()
            return projects[:5]
        except Exception:
            return []

    def _get_recent_activity(self) -> list:
        """Get recent activity from all sources."""
        activities = []

        # Workspace timeline events
        try:
            from ..workspace.workspace_service import workspace_service
            projects = workspace_service.list_projects()
            for project in projects[:3]:
                timeline = workspace_service.get_timeline(project["project_id"], limit=5)
                for evt in timeline:
                    activities.append({
                        "activity_id": evt.get("event_id", ""),
                        "activity_type": evt.get("event_type", ""),
                        "title": evt.get("title", ""),
                        "module": "workspace",
                        "related_id": project.get("project_id"),
                        "path": f"/workspace/{project['project_id']}",
                        "created_at": evt.get("created_at", datetime.now().isoformat()),
                    })
        except Exception:
            pass

        # Automation runs
        try:
            from ..automation.automation_service import automation_service
            runs = automation_service.list_runs()
            for run in runs[:5]:
                status = run.get("status", "")
                activities.append({
                    "activity_id": run.get("run_id", ""),
                    "activity_type": "automation_failed" if status == "failed" else "automation_succeeded",
                    "title": f"Automation: {run.get('task_type', 'task')}",
                    "module": "automation",
                    "related_id": run.get("run_id"),
                    "path": "/automation",
                    "created_at": run.get("created_at", datetime.now().isoformat()),
                })
        except Exception:
            pass

        # Sort by created_at
        activities.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return activities[:20]

    def _get_notifications(self) -> list:
        """Get notifications from all sources."""
        notifications = []

        # Automation notifications
        try:
            from ..automation.automation_service import automation_service
            auto_notifs = automation_service.get_notifications()
            for n in auto_notifs[:5]:
                notifications.append({
                    "notification_id": n.get("notification_id", ""),
                    "level": n.get("level", "info"),
                    "title": n.get("title", ""),
                    "message": n.get("message", ""),
                    "source_module": "automation",
                    "related_id": n.get("task_id"),
                    "path": "/automation",
                    "read": n.get("status") == "read",
                    "created_at": n.get("created_at", datetime.now().isoformat()),
                })
        except Exception:
            pass

        # Sort unread first, then by date
        notifications.sort(key=lambda x: (x.get("read", False), x.get("created_at", "")))
        return notifications[:10]

    # ── Global Search ───────────────────────────────────────────────────

    def search(self, query: str, result_type: str = None, module: str = None, limit: int = 20) -> list:
        """Global search across modules."""
        if not query:
            return []

        results = []
        query_lower = query.lower()

        # Search modules
        if not result_type or result_type == "module":
            for mod in self.list_modules():
                score = 0
                if query_lower in mod["display_name"].lower():
                    score = 1.0
                elif query_lower in mod["name"].lower():
                    score = 0.9
                elif query_lower in mod["description"].lower():
                    score = 0.5
                elif any(query_lower in t for t in mod.get("tags", [])):
                    score = 0.6

                if score > 0:
                    results.append({
                        "result_id": mod["module_id"],
                        "result_type": "module",
                        "title": mod["display_name"],
                        "description": mod["description"],
                        "module": mod["module_id"],
                        "path": mod["path"],
                        "score": score,
                    })

        # Search runs
        if not result_type or result_type == "run":
            runs = self._get_recent_runs()
            for run in runs:
                score = 0
                if query_lower in run.get("title", "").lower():
                    score = 0.8
                elif query_lower in run.get("run_id", "").lower():
                    score = 0.9
                elif query_lower in str(run.get("summary", {})).lower():
                    score = 0.4

                if score > 0 and (not module or run.get("module") == module):
                    results.append({
                        "result_id": run["run_id"],
                        "result_type": "run",
                        "title": run["title"],
                        "description": f"Module: {run['module']} | Status: {run['status']}",
                        "module": run["module"],
                        "path": run.get("path"),
                        "score": score,
                        "created_at": run.get("created_at"),
                    })

        # Search workspace projects
        if not result_type or result_type == "workspace_project":
            try:
                from ..workspace.workspace_service import workspace_service
                projects = workspace_service.list_projects()
                for proj in projects:
                    score = 0
                    if query_lower in proj.get("title", "").lower():
                        score = 0.8
                    elif query_lower in (proj.get("description") or "").lower():
                        score = 0.5
                    elif any(query_lower in t for t in proj.get("tags", [])):
                        score = 0.6

                    if score > 0:
                        results.append({
                            "result_id": proj["project_id"],
                            "result_type": "workspace_project",
                            "title": proj["title"],
                            "description": proj.get("description", ""),
                            "module": "workspace",
                            "path": f"/workspace/{proj['project_id']}",
                            "score": score,
                            "created_at": proj.get("created_at"),
                        })
            except Exception:
                pass

        # Search automation tasks
        if not result_type or result_type == "automation_task":
            try:
                from ..automation.automation_service import automation_service
                tasks = automation_service.list_tasks()
                for task in tasks:
                    score = 0
                    if query_lower in task.get("name", "").lower():
                        score = 0.8
                    elif query_lower in (task.get("description") or "").lower():
                        score = 0.5
                    elif any(query_lower in t for t in task.get("tags", [])):
                        score = 0.6

                    if score > 0:
                        results.append({
                            "result_id": task["task_id"],
                            "result_type": "automation_task",
                            "title": task["name"],
                            "description": task.get("description", ""),
                            "module": "automation",
                            "path": f"/automation/{task['task_id']}",
                            "score": score,
                            "created_at": task.get("created_at"),
                        })
            except Exception:
                pass

        # Search docs
        if not result_type or result_type == "doc":
            docs_dir = os.path.join(os.path.dirname(self.store_dir), "..", "docs")
            if os.path.exists(docs_dir):
                for fname in os.listdir(docs_dir):
                    if fname.endswith(".md"):
                        title = fname.replace(".md", "").replace("_", " ").title()
                        score = 0
                        if query_lower in title.lower():
                            score = 0.7
                        elif query_lower in fname.lower():
                            score = 0.6

                        if score > 0:
                            results.append({
                                "result_id": fname,
                                "result_type": "doc",
                                "title": title,
                                "description": f"Documentation: {fname}",
                                "module": "docs",
                                "path": f"/help",
                                "score": score,
                            })

        # Sort by score
        results.sort(key=lambda x: x.get("score", 0), reverse=True)
        return results[:limit]

    # ── Global Runs ─────────────────────────────────────────────────────

    def list_runs(self, filters: dict = None) -> list:
        """List runs from all modules."""
        runs = self._get_recent_runs()

        if not filters:
            return runs

        result = []
        for run in runs:
            if filters.get("module") and run.get("module") != filters["module"]:
                continue
            if filters.get("status") and run.get("status") != filters["status"]:
                continue
            if filters.get("query"):
                q = filters["query"].lower()
                if q not in run.get("title", "").lower() and q not in str(run.get("summary", {})).lower():
                    continue
            result.append(run)
        return result

    def get_run_detail(self, run_id: str) -> Optional[dict]:
        """Get run detail by ID."""
        # Search across all modules
        try:
            from ...api.backtest import backtest_runs
            if run_id in backtest_runs:
                run = backtest_runs[run_id]
                return {"run_id": run_id, "module": "backtestlab", "run_type": "backtest", "title": f"Backtest: {run.get('summary', {}).get('strategy_type', '')}", "status": run.get("status", ""), "created_at": run.get("created_at", ""), "summary": run.get("summary", {}), "risk_metrics": run.get("risk_metrics", {}), "path": "/backtestlab"}
        except Exception:
            pass

        try:
            from ...api.macro import macro_runs
            if run_id in macro_runs:
                run = macro_runs[run_id]
                return {"run_id": run_id, "module": "macrolab", "run_type": "macro", "title": f"Macro Analysis", "status": run.get("status", "success"), "created_at": run.get("created_at", ""), "summary": run.get("summary", {}), "path": "/macrolab"}
        except Exception:
            pass

        try:
            from ...api.factors import factor_runs
            if run_id in factor_runs:
                run = factor_runs[run_id]
                return {"run_id": run_id, "module": "factorlab", "run_type": "factor", "title": f"Factor Analysis", "status": run.get("status", "success"), "created_at": run.get("created_at", ""), "summary": run.get("summary", {}), "path": "/factorlab"}
        except Exception:
            pass

        return None

    # ── Global Reports ──────────────────────────────────────────────────

    def list_reports(self, filters: dict = None) -> list:
        """List reports from all modules."""
        reports = self._get_recent_reports()

        if not filters:
            return reports

        result = []
        for report in reports:
            if filters.get("report_type") and report.get("report_type") != filters["report_type"]:
                continue
            if filters.get("module") and report.get("module") != filters["module"]:
                continue
            result.append(report)
        return result

    def get_report_detail(self, report_id: str) -> Optional[dict]:
        """Get report detail by ID."""
        reports = self._get_recent_reports()
        for r in reports:
            if r.get("report_id") == report_id:
                return r
        return None

    # ── Settings ────────────────────────────────────────────────────────

    def get_settings(self) -> dict:
        """Get portal settings."""
        defaults = {
            "theme": "system",
            "density": "comfortable",
            "default_landing_page": "portal",
            "show_status_bar": True,
            "demo_mode_enabled": True,
            "default_ai_provider": "mock",
            "default_timezone": "Asia/Shanghai",
        }

        saved = self._load_json(self._settings_file)
        if isinstance(saved, dict):
            defaults.update(saved)

        return defaults

    def update_settings(self, updates: dict) -> dict:
        """Update portal settings."""
        current = self.get_settings()
        for key, value in updates.items():
            if value is not None and key in current:
                current[key] = value
        self._save_json(self._settings_file, current)
        return current

    # ── Demo ────────────────────────────────────────────────────────────

    def get_demo_status(self) -> dict:
        """Get demo status."""
        sample_data_dir = os.path.join(os.path.dirname(self.store_dir), "data", "samples")
        sample_data_exists = os.path.exists(sample_data_dir) and len(os.listdir(sample_data_dir)) > 0

        workspace_project_exists = False
        try:
            from ..workspace.workspace_service import workspace_service
            projects = workspace_service.list_projects()
            workspace_project_exists = len(projects) > 0
        except Exception:
            pass

        recent_runs = self._get_recent_runs()
        recent_reports = self._get_recent_reports()

        return {
            "demo_ready": sample_data_exists,
            "sample_data_exists": sample_data_exists,
            "workspace_project_exists": workspace_project_exists,
            "recent_runs_count": len(recent_runs),
            "recent_reports_count": len(recent_reports),
            "warnings": [] if sample_data_exists else ["Sample data not found. Run generate_*_sample_data.py scripts."],
        }

    def setup_demo(self) -> dict:
        """Setup demo data."""
        sample_data_dir = os.path.join(os.path.dirname(self.store_dir), "data", "samples")

        if os.path.exists(sample_data_dir) and len(os.listdir(sample_data_dir)) > 0:
            return {"status": "already_setup", "message": "Sample data already exists"}

        # Generate sample data
        scripts_dir = os.path.join(os.path.dirname(self.store_dir), "..", "scripts")
        generated = []

        for script in ["generate_backtestlab_simple.py", "generate_workspace_sample_data.py", "generate_automation_sample_data.py"]:
            script_path = os.path.join(scripts_dir, script)
            if os.path.exists(script_path):
                try:
                    import subprocess
                    result = subprocess.run(["python3", script_path], capture_output=True, text=True, timeout=30)
                    if result.returncode == 0:
                        generated.append(script)
                except Exception:
                    pass

        return {"status": "success", "generated": generated}

    def run_sample_pipeline(self) -> dict:
        """Run sample pipeline."""
        try:
            from ..automation.automation_service import automation_service

            # Create and run a sample task
            task = automation_service.create_task({
                "name": "Demo Pipeline",
                "task_type": "research_pipeline",
                "config": {"workspace_project_id": "sample_project_macro_rotation"},
            })

            result = automation_service.run_task(task["task_id"])
            return {"status": result.get("status", "unknown"), "run_id": result.get("run_id"), "task_id": task["task_id"]}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    # ── Help ────────────────────────────────────────────────────────────

    def list_help_docs(self) -> list:
        """List help documentation."""
        docs = [
            {"doc_id": "getting_started", "title": "Getting Started", "description": "快速开始指南", "path": "/help/getting_started", "category": "General"},
            {"doc_id": "datahub", "title": "DataHub", "description": "数据中台使用说明", "path": "/help/datahub", "category": "Data"},
            {"doc_id": "asset_terminal", "title": "Asset Terminal", "description": "单资产研究指南", "path": "/help/asset_terminal", "category": "Research"},
            {"doc_id": "factorlab", "title": "FactorLab", "description": "因子研究指南", "path": "/help/factorlab", "category": "Research"},
            {"doc_id": "eventlab", "title": "EventLab", "description": "事件研究指南", "path": "/help/eventlab", "category": "Research"},
            {"doc_id": "macrolab", "title": "MacroLab", "description": "宏观研究指南", "path": "/help/macrolab", "category": "Research"},
            {"doc_id": "portfoliolab", "title": "PortfolioLab", "description": "组合风险指南", "path": "/help/portfoliolab", "category": "Strategy"},
            {"doc_id": "backtestlab", "title": "BacktestLab", "description": "策略回测指南", "path": "/help/backtestlab", "category": "Strategy"},
            {"doc_id": "aicopilot", "title": "AICopilot", "description": "智能助手使用说明", "path": "/help/aicopilot", "category": "Productivity"},
            {"doc_id": "workspace", "title": "Research Workspace", "description": "研究工作台指南", "path": "/help/workspace", "category": "Productivity"},
            {"doc_id": "automation", "title": "Automation Center", "description": "自动化任务指南", "path": "/help/automation", "category": "Automation"},
            {"doc_id": "operations", "title": "Operations Center", "description": "运维中心指南", "path": "/help/operations", "category": "Operations"},
            {"doc_id": "deployment", "title": "Deployment", "description": "部署指南", "path": "/help/deployment", "category": "General"},
            {"doc_id": "troubleshooting", "title": "Troubleshooting", "description": "常见问题排查", "path": "/help/troubleshooting", "category": "General"},
        ]
        return docs

    def get_help_doc(self, doc_id: str) -> Optional[dict]:
        """Get help document content."""
        docs = self.list_help_docs()
        doc = None
        for d in docs:
            if d["doc_id"] == doc_id:
                doc = d
                break

        if not doc:
            return None

        # Try to read from docs directory
        docs_dir = os.path.join(os.path.dirname(self.store_dir), "..", "docs")
        filename = f"{doc_id}.md"
        filepath = os.path.join(docs_dir, filename)

        content = ""
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
            except Exception:
                pass

        if not content:
            # Try alternative filenames
            alt_names = [f"{doc_id}_scheduler.md", f"{doc_id}_guide.md", f"model_methodology.md"]
            for alt in alt_names:
                alt_path = os.path.join(docs_dir, alt)
                if os.path.exists(alt_path):
                    try:
                        with open(alt_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        break
                    except Exception:
                        pass

        doc["content"] = content
        return doc

    # ── System Overview ─────────────────────────────────────────────────

    def get_system_overview(self) -> dict:
        """Get system overview."""
        modules = self.list_modules()
        module_count = len(modules)
        categories = list(set(m["category"] for m in modules))

        # Get run counts
        runs = self._get_recent_runs()
        reports = self._get_recent_reports()

        # Get workspace stats
        workspace_stats = {"n_projects": 0, "n_notes": 0, "n_tasks": 0}
        try:
            from ..workspace.workspace_service import workspace_service
            projects = workspace_service.list_projects()
            workspace_stats["n_projects"] = len(projects)
        except Exception:
            pass

        # Get automation stats
        automation_stats = {"n_tasks": 0, "n_runs": 0}
        try:
            from ..automation.automation_service import automation_service
            tasks = automation_service.list_tasks()
            runs_list = automation_service.list_runs()
            automation_stats = {"n_tasks": len(tasks), "n_runs": len(runs_list)}
        except Exception:
            pass

        return {
            "modules": {"total": module_count, "categories": categories},
            "runs": {"recent_count": len(runs)},
            "reports": {"recent_count": len(reports)},
            "workspace": workspace_stats,
            "automation": automation_stats,
        }

    def get_research_flow(self) -> dict:
        """Get research flow map."""
        return {
            "flow": [
                {"stage": "data", "name": "DataHub", "description": "数据获取与管理", "modules": ["datahub"]},
                {"stage": "research", "name": "Research", "description": "单资产、因子、事件、宏观分析", "modules": ["asset_terminal", "factorlab", "eventlab", "macrolab"]},
                {"stage": "strategy", "name": "Strategy", "description": "组合风险与策略回测", "modules": ["portfoliolab", "backtestlab"]},
                {"stage": "productivity", "name": "Productivity", "description": "报告、AI 解释、项目管理", "modules": ["reportlab", "aicopilot", "workspace"]},
                {"stage": "automation", "name": "Automation", "description": "自动化任务与流水线", "modules": ["automation"]},
                {"stage": "operations", "name": "Operations", "description": "监控、审计、备份", "modules": ["operations"]},
            ],
            "connections": [
                {"from": "datahub", "to": "research"},
                {"from": "research", "to": "strategy"},
                {"from": "strategy", "to": "productivity"},
                {"from": "productivity", "to": "automation"},
                {"from": "automation", "to": "operations"},
            ],
        }


# Global portal service instance
portal_service = PortalService()
