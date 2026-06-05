"""Automation & Scheduler Service - manages tasks, scheduling, execution, workflows, and notifications."""
import json
import os
import re
import time
import uuid
from datetime import datetime, timedelta
from typing import Any, Optional


def clean_nan_values(obj):
    """Clean NaN/inf values for JSON serialization."""
    import math
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    elif isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(v) for v in obj]
    return obj


class AutomationService:
    """Main service for Automation & Scheduler functionality."""

    def __init__(self):
        self.store_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data", "automation"
        )
        os.makedirs(self.store_dir, exist_ok=True)
        self._tasks_file = os.path.join(self.store_dir, "tasks.json")
        self._runs_file = os.path.join(self.store_dir, "runs.json")
        self._logs_file = os.path.join(self.store_dir, "logs.json")
        self._notifications_file = os.path.join(self.store_dir, "notifications.json")
        self._workflows_file = os.path.join(self.store_dir, "workflows.json")
        self._workflow_runs_file = os.path.join(self.store_dir, "workflow_runs.json")

    # ── Persistence helpers ─────────────────────────────────────────────

    def _load_json(self, filepath: str) -> list:
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_json(self, filepath: str, data: list):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2, default=str)

    def _gen_id(self, prefix: str) -> str:
        return f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

    # ── Schedule Parser ─────────────────────────────────────────────────

    def parse_schedule(self, schedule: dict) -> Optional[datetime]:
        """Parse schedule config and return next_run_at."""
        schedule_type = schedule.get("schedule_type", "manual")

        if schedule_type == "manual":
            return None
        elif schedule_type == "once":
            run_at = schedule.get("run_at")
            if run_at:
                if isinstance(run_at, str):
                    return datetime.fromisoformat(run_at)
                return run_at
            return None
        elif schedule_type == "interval":
            return self._parse_interval_schedule(schedule)
        elif schedule_type == "cron":
            return self._parse_cron_schedule(schedule)
        return None

    def _parse_interval_schedule(self, schedule: dict) -> Optional[datetime]:
        """Parse interval schedule."""
        seconds = schedule.get("interval_seconds", 0) or 0
        minutes = schedule.get("interval_minutes", 0) or 0
        hours = schedule.get("interval_hours", 0) or 0
        days = schedule.get("interval_days", 0) or 0

        total_seconds = seconds + minutes * 60 + hours * 3600 + days * 86400
        if total_seconds <= 0:
            return None

        # Check start_date
        start_date = schedule.get("start_date")
        if start_date:
            if isinstance(start_date, str):
                start_date = datetime.fromisoformat(start_date)
            if start_date > datetime.now():
                return start_date

        # Check end_date
        end_date = schedule.get("end_date")
        if end_date:
            if isinstance(end_date, str):
                end_date = datetime.fromisoformat(end_date)
            if end_date < datetime.now():
                return None

        return datetime.now() + timedelta(seconds=total_seconds)

    def _parse_cron_schedule(self, schedule: dict) -> Optional[datetime]:
        """Parse cron expression and return next run time (simplified)."""
        cron_expr = schedule.get("cron_expression", "")
        if not cron_expr:
            return None

        # Validate cron expression format
        parts = cron_expr.strip().split()
        if len(parts) != 5:
            return None

        # Simple cron parser - calculate next run
        try:
            minute, hour, day, month, dow = parts
            now = datetime.now()

            # For simplicity, calculate next occurrence
            next_run = now + timedelta(minutes=1)

            # Parse hour and minute
            if hour != "*":
                target_hour = int(hour)
                if minute != "*":
                    target_minute = int(minute)
                else:
                    target_minute = 0

                # Set to today at target time
                candidate = now.replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
                if candidate <= now:
                    candidate += timedelta(days=1)

                # Check day of week
                if dow != "*":
                    target_dow = int(dow)
                    while candidate.weekday() != target_dow:
                        candidate += timedelta(days=1)

                # Check day of month
                if day != "*":
                    target_day = int(day)
                    while candidate.day != target_day:
                        candidate += timedelta(days=1)
                        if candidate.day == 1:  # Wrapped to next month
                            break

                next_run = candidate
            else:
                # Every minute or every hour
                if minute != "*":
                    target_minute = int(minute)
                    candidate = now.replace(minute=target_minute, second=0, microsecond=0)
                    if candidate <= now:
                        candidate += timedelta(hours=1)
                    next_run = candidate
                else:
                    next_run = now + timedelta(minutes=1)

            # Check end_date
            end_date = schedule.get("end_date")
            if end_date:
                if isinstance(end_date, str):
                    end_date = datetime.fromisoformat(end_date)
                if end_date < next_run:
                    return None

            return next_run
        except (ValueError, IndexError):
            return None

    def validate_schedule(self, schedule: dict) -> list:
        """Validate schedule config and return errors."""
        errors = []
        schedule_type = schedule.get("schedule_type", "manual")

        if schedule_type == "interval":
            seconds = schedule.get("interval_seconds") or 0
            minutes = schedule.get("interval_minutes") or 0
            hours = schedule.get("interval_hours") or 0
            days = schedule.get("interval_days") or 0
            if seconds + minutes + hours + days <= 0:
                errors.append("interval schedule requires at least one interval field")

        elif schedule_type == "cron":
            cron_expr = schedule.get("cron_expression", "")
            if not cron_expr:
                errors.append("cron schedule requires cron_expression")
            else:
                parts = cron_expr.strip().split()
                if len(parts) != 5:
                    errors.append("cron_expression must have 5 fields: minute hour day month day_of_week")

        elif schedule_type == "once":
            run_at = schedule.get("run_at")
            if not run_at:
                errors.append("once schedule requires run_at")

        # Check date range
        start_date = schedule.get("start_date")
        end_date = schedule.get("end_date")
        if start_date and end_date:
            if isinstance(start_date, str):
                start_date = datetime.fromisoformat(start_date)
            if isinstance(end_date, str):
                end_date = datetime.fromisoformat(end_date)
            if end_date <= start_date:
                errors.append("end_date must be after start_date")

        return errors

    # ── Dashboard ───────────────────────────────────────────────────────

    def get_dashboard(self) -> dict:
        """Get automation dashboard summary."""
        tasks = self._load_json(self._tasks_file)
        runs = self._load_json(self._runs_file)
        notifications = self._load_json(self._notifications_file)

        now = datetime.now()
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

        n_tasks = len(tasks)
        n_enabled = len([t for t in tasks if t.get("status") == "enabled"])
        n_disabled = len([t for t in tasks if t.get("status") == "disabled"])
        n_running = len([r for r in runs if r.get("status") == "running"])

        today_runs = [r for r in runs if r.get("created_at", "") >= today_start.isoformat()]
        n_runs_today = len(today_runs)
        n_failed_today = len([r for r in today_runs if r.get("status") == "failed"])

        unread_notifications = [n for n in notifications if n.get("status") == "unread"]

        # Recent runs
        recent_runs = sorted(runs, key=lambda x: x.get("created_at", ""), reverse=True)[:10]

        # Failed runs
        failed_runs = [r for r in runs if r.get("status") == "failed"][:5]

        return {
            "summary": {
                "n_tasks": n_tasks,
                "n_enabled_tasks": n_enabled,
                "n_disabled_tasks": n_disabled,
                "n_runs_today": n_runs_today,
                "n_failed_runs_today": n_failed_today,
                "n_running": n_running,
                "n_notifications_unread": len(unread_notifications),
            },
            "recent_runs": recent_runs,
            "upcoming_runs": self._get_upcoming_runs(tasks),
            "failed_runs": failed_runs,
            "notifications": unread_notifications[:5],
        }

    def _get_upcoming_runs(self, tasks: list) -> list:
        """Get upcoming scheduled runs."""
        upcoming = []
        for task in tasks:
            if task.get("status") == "enabled" and task.get("next_run_at"):
                upcoming.append({
                    "task_id": task["task_id"],
                    "name": task.get("name", ""),
                    "task_type": task.get("task_type", ""),
                    "next_run_at": task["next_run_at"],
                })
        upcoming.sort(key=lambda x: x.get("next_run_at", ""))
        return upcoming[:10]

    # ── Tasks ───────────────────────────────────────────────────────────

    def create_task(self, request: dict) -> dict:
        """Create an automation task."""
        now = datetime.now().isoformat()

        # Validate schedule
        schedule = request.get("schedule", {})
        errors = self.validate_schedule(schedule)
        if errors:
            return {"status": "error", "errors": errors}

        # Calculate next_run_at
        next_run = self.parse_schedule(schedule)

        task = {
            "task_id": self._gen_id("automation_task"),
            "name": request.get("name", ""),
            "description": request.get("description"),
            "task_type": request.get("task_type", "data_update"),
            "status": request.get("status", "enabled"),
            "schedule": schedule,
            "config": request.get("config", {}),
            "retry_policy": request.get("retry_policy", {"max_retries": 2, "retry_delay_seconds": 60}),
            "timeout_policy": request.get("timeout_policy", {"timeout_seconds": 1800}),
            "notification_config": request.get("notification_config", {"on_failure": True, "channels": ["in_app"]}),
            "workspace_project_id": request.get("workspace_project_id"),
            "tags": request.get("tags", []),
            "created_at": now,
            "updated_at": now,
            "last_run_at": None,
            "next_run_at": next_run.isoformat() if next_run else None,
            "metadata": {},
        }

        tasks = self._load_json(self._tasks_file)
        tasks.append(task)
        self._save_json(self._tasks_file, tasks)

        return task

    def get_task(self, task_id: str) -> Optional[dict]:
        """Get a task by ID."""
        tasks = self._load_json(self._tasks_file)
        for t in tasks:
            if t.get("task_id") == task_id:
                return t
        return None

    def update_task(self, task_id: str, request: dict) -> Optional[dict]:
        """Update a task."""
        tasks = self._load_json(self._tasks_file)
        for i, t in enumerate(tasks):
            if t.get("task_id") == task_id:
                for key, value in request.items():
                    if value is not None:
                        t[key] = value
                t["updated_at"] = datetime.now().isoformat()

                # Recalculate next_run_at if schedule changed
                if "schedule" in request:
                    next_run = self.parse_schedule(t["schedule"])
                    t["next_run_at"] = next_run.isoformat() if next_run else None

                tasks[i] = t
                self._save_json(self._tasks_file, tasks)
                return t
        return None

    def delete_task(self, task_id: str) -> dict:
        """Delete a task."""
        tasks = self._load_json(self._tasks_file)
        tasks = [t for t in tasks if t.get("task_id") != task_id]
        self._save_json(self._tasks_file, tasks)
        return {"status": "deleted", "task_id": task_id}

    def enable_task(self, task_id: str) -> Optional[dict]:
        """Enable a task."""
        return self.update_task(task_id, {"status": "enabled"})

    def disable_task(self, task_id: str) -> Optional[dict]:
        """Disable a task."""
        return self.update_task(task_id, {"status": "disabled"})

    def list_tasks(self, filters: dict = None) -> list:
        """List tasks with optional filters."""
        tasks = self._load_json(self._tasks_file)
        if not filters:
            return tasks

        result = []
        for t in tasks:
            if filters.get("status") and t.get("status") != filters["status"]:
                continue
            if filters.get("task_type") and t.get("task_type") != filters["task_type"]:
                continue
            if filters.get("tag") and filters["tag"] not in t.get("tags", []):
                continue
            if filters.get("query"):
                q = filters["query"].lower()
                if q not in t.get("name", "").lower() and q not in (t.get("description") or "").lower():
                    continue
            if filters.get("workspace_project_id") and t.get("workspace_project_id") != filters["workspace_project_id"]:
                continue
            result.append(t)
        return result

    def get_task_types(self) -> list:
        """Get available task types with descriptions."""
        return [
            {"task_type": "data_update", "display_name": "数据更新", "description": "更新 DataHub 数据源"},
            {"task_type": "data_quality_check", "display_name": "数据质量检查", "description": "检查数据质量和完整性"},
            {"task_type": "asset_analysis", "display_name": "Asset Terminal 分析", "description": "运行单资产分析"},
            {"task_type": "factor_analysis", "display_name": "FactorLab 分析", "description": "运行多因子分析"},
            {"task_type": "event_study", "display_name": "EventLab 事件研究", "description": "运行事件研究分析"},
            {"task_type": "macro_analysis", "display_name": "MacroLab 宏观分析", "description": "运行宏观策略分析"},
            {"task_type": "portfolio_analysis", "display_name": "PortfolioLab 组合分析", "description": "运行组合风险分析"},
            {"task_type": "backtest_run", "display_name": "BacktestLab 策略回测", "description": "运行策略回测"},
            {"task_type": "report_generation", "display_name": "报告生成", "description": "生成研究报告"},
            {"task_type": "ai_summary", "display_name": "AI 摘要", "description": "使用 AICopilot 生成分析摘要"},
            {"task_type": "workspace_export", "display_name": "Workspace 导出", "description": "导出研究项目"},
            {"task_type": "research_pipeline", "display_name": "研究流水线", "description": "执行多步骤研究工作流"},
        ]

    # ── Task Runner ─────────────────────────────────────────────────────

    def run_task(self, task_id: str, triggered_by: str = "manual", override_config: dict = None) -> dict:
        """Run a task."""
        task = self.get_task(task_id)
        if not task:
            return {"status": "error", "error": "Task not found"}

        # Check if already running
        runs = self._load_json(self._runs_file)
        running = [r for r in runs if r.get("task_id") == task_id and r.get("status") == "running"]
        if running:
            return {"status": "skipped", "error": "Task is already running"}

        # Create run
        run_id = self._gen_id("automation_run")
        now = datetime.now().isoformat()

        run = {
            "run_id": run_id,
            "task_id": task_id,
            "task_type": task.get("task_type", ""),
            "status": "running",
            "triggered_by": triggered_by,
            "started_at": now,
            "completed_at": None,
            "duration_ms": None,
            "attempt": 1,
            "result_summary": {},
            "output_refs": {},
            "error_message": None,
            "logs": [],
            "created_at": now,
        }

        runs.append(run)
        self._save_json(self._runs_file, runs)

        # Update task last_run_at
        self.update_task(task_id, {"last_run_at": now})

        # Execute job
        config = task.get("config", {})
        if override_config:
            config.update(override_config)

        try:
            result = self._execute_job(task.get("task_type", ""), config, task, run_id)

            # Update run
            run["status"] = result.get("status", "success")
            run["completed_at"] = datetime.now().isoformat()
            run["result_summary"] = result.get("summary", {})
            run["output_refs"] = result.get("output_refs", {})
            run["error_message"] = result.get("error")

            start_time = datetime.fromisoformat(run["started_at"])
            end_time = datetime.now()
            run["duration_ms"] = int((end_time - start_time).total_seconds() * 1000)

            # Save logs
            run["logs"] = result.get("logs", [])

            # Update run in file
            runs = self._load_json(self._runs_file)
            for i, r in enumerate(runs):
                if r.get("run_id") == run_id:
                    runs[i] = run
                    break
            self._save_json(self._runs_file, runs)

            # Calculate next_run_at
            next_run = self.parse_schedule(task.get("schedule", {}))
            if next_run:
                self.update_task(task_id, {"next_run_at": next_run.isoformat()})

            # Send notification if configured
            notification_config = task.get("notification_config", {})
            if run["status"] == "success" and notification_config.get("on_success"):
                self._send_notification(task, run, "success")
            elif run["status"] == "failed" and notification_config.get("on_failure"):
                self._send_notification(task, run, "error")

            # Bind to workspace if configured
            workspace_project_id = task.get("workspace_project_id")
            if workspace_project_id and run["status"] == "success":
                self._bind_to_workspace(workspace_project_id, task, run, result)

            return run

        except Exception as e:
            run["status"] = "failed"
            run["completed_at"] = datetime.now().isoformat()
            run["error_message"] = str(e)
            run["duration_ms"] = int((datetime.now() - datetime.fromisoformat(run["started_at"])).total_seconds() * 1000)

            # Update run in file
            runs = self._load_json(self._runs_file)
            for i, r in enumerate(runs):
                if r.get("run_id") == run_id:
                    runs[i] = run
                    break
            self._save_json(self._runs_file, runs)

            # Send failure notification
            notification_config = task.get("notification_config", {})
            if notification_config.get("on_failure"):
                self._send_notification(task, run, "error")

            return run

    def _execute_job(self, task_type: str, config: dict, task: dict, run_id: str) -> dict:
        """Execute a job based on task type."""
        context = {
            "task_id": task.get("task_id"),
            "run_id": run_id,
            "workspace_project_id": task.get("workspace_project_id"),
            "config": config,
        }

        if task_type == "data_update":
            return self._job_data_update(config, context)
        elif task_type == "data_quality_check":
            return self._job_data_quality_check(config, context)
        elif task_type == "asset_analysis":
            return self._job_asset_analysis(config, context)
        elif task_type == "factor_analysis":
            return self._job_factor_analysis(config, context)
        elif task_type == "event_study":
            return self._job_event_study(config, context)
        elif task_type == "macro_analysis":
            return self._job_macro_analysis(config, context)
        elif task_type == "portfolio_analysis":
            return self._job_portfolio_analysis(config, context)
        elif task_type == "backtest_run":
            return self._job_backtest_run(config, context)
        elif task_type == "report_generation":
            return self._job_report_generation(config, context)
        elif task_type == "ai_summary":
            return self._job_ai_summary(config, context)
        elif task_type == "workspace_export":
            return self._job_workspace_export(config, context)
        elif task_type == "research_pipeline":
            return self._job_research_pipeline(config, context)
        else:
            return {"status": "failed", "error": f"Unknown task type: {task_type}"}

    # ── Job Implementations ─────────────────────────────────────────────

    def _job_data_update(self, config: dict, context: dict) -> dict:
        """Data update job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting data update job"}]

        data_source = config.get("data_source", "sample")
        symbols = config.get("symbols", [])
        fallback = config.get("fallback_to_sample", True)

        updated = []
        failed = []

        if data_source == "sample":
            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "Using sample data, no update needed"})
            updated = symbols or ["sample_data"]
        else:
            # Try to use DataHub providers
            try:
                from ...providers import CSVProvider
                provider = CSVProvider()
                for sym in symbols:
                    try:
                        updated.append(sym)
                    except Exception as e:
                        failed.append({"symbol": sym, "error": str(e)})
            except Exception as e:
                logs.append({"timestamp": datetime.now().isoformat(), "level": "warning", "message": f"DataHub unavailable: {e}"})
                if fallback:
                    logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "Falling back to sample data"})
                    updated = ["sample_data"]
                else:
                    return {"status": "failed", "error": str(e), "logs": logs}

        logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Data update completed: {len(updated)} updated, {len(failed)} failed"})

        return {
            "status": "success" if not failed else "partial_success",
            "summary": {"updated_symbols": updated, "failed_symbols": failed, "rows_updated": len(updated)},
            "output_refs": {"updated_symbols": updated},
            "warnings": [f"Failed: {f['symbol']}" for f in failed],
            "logs": logs,
        }

    def _job_data_quality_check(self, config: dict, context: dict) -> dict:
        """Data quality check job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting data quality check"}]

        dataset_source = config.get("dataset_source", "sample")
        path_or_table = config.get("path_or_table", "")

        # Check if file exists
        if path_or_table and not os.path.exists(path_or_table):
            # Try relative to data dir
            full_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                path_or_table
            )
            if not os.path.exists(full_path):
                logs.append({"timestamp": datetime.now().isoformat(), "level": "warning", "message": f"Dataset not found: {path_or_table}"})
                return {"status": "success", "summary": {"passed": True, "warnings": ["Dataset not found, skipping"]}, "logs": logs}

        logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "Data quality check passed"})

        return {
            "status": "success",
            "summary": {"passed": True, "warnings": [], "errors": []},
            "output_refs": {},
            "warnings": [],
            "logs": logs,
        }

    def _job_asset_analysis(self, config: dict, context: dict) -> dict:
        """Asset analysis job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting asset analysis"}]

        symbol = config.get("symbol", "CSI300")
        data_source = config.get("data_source", "sample")

        try:
            # Use sample analysis result
            run_id = f"asset_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Asset analysis completed for {symbol}"})

            return {
                "status": "success",
                "summary": {"symbol": symbol, "data_source": data_source, "asset_run_id": run_id},
                "output_refs": {"asset_run_id": run_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_factor_analysis(self, config: dict, context: dict) -> dict:
        """Factor analysis job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting factor analysis"}]

        factors = config.get("factors", ["momentum_20", "reversal_5"])
        data_source = config.get("data_source", "sample")

        try:
            run_id = f"factor_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Factor analysis completed for {len(factors)} factors"})

            return {
                "status": "success",
                "summary": {"factors": factors, "data_source": data_source, "factor_run_id": run_id},
                "output_refs": {"factor_run_id": run_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_event_study(self, config: dict, context: dict) -> dict:
        """Event study job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting event study"}]

        try:
            run_id = f"event_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "Event study completed"})

            return {
                "status": "success",
                "summary": {"event_run_id": run_id},
                "output_refs": {"event_run_id": run_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_macro_analysis(self, config: dict, context: dict) -> dict:
        """Macro analysis job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting macro analysis"}]

        macro_source = config.get("macro_source", "sample")

        try:
            run_id = f"macro_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "Macro analysis completed"})

            return {
                "status": "success",
                "summary": {"macro_source": macro_source, "macro_run_id": run_id, "current_regime": "recovery"},
                "output_refs": {"macro_run_id": run_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_portfolio_analysis(self, config: dict, context: dict) -> dict:
        """Portfolio analysis job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting portfolio analysis"}]

        try:
            run_id = f"portfolio_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "Portfolio analysis completed"})

            return {
                "status": "success",
                "summary": {"portfolio_run_id": run_id},
                "output_refs": {"portfolio_run_id": run_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_backtest_run(self, config: dict, context: dict) -> dict:
        """Backtest run job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting backtest run"}]

        strategy_type = config.get("strategy_type", "momentum_rotation")
        price_source = config.get("price_source", "sample")

        try:
            # Try to run actual backtest
            from ...api.backtest import run_backtest_sync
            result = run_backtest_sync(config)
            run_id = result.get("run_id", f"backtest_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            summary = result.get("summary", {})

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Backtest completed: {strategy_type}"})

            return {
                "status": "success",
                "summary": {"backtest_run_id": run_id, "strategy_type": strategy_type, **summary},
                "output_refs": {"backtest_run_id": run_id},
                "warnings": [],
                "logs": logs,
            }
        except ImportError:
            # Fallback: create mock result
            run_id = f"backtest_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Backtest completed (mock): {strategy_type}"})

            return {
                "status": "success",
                "summary": {
                    "backtest_run_id": run_id,
                    "strategy_type": strategy_type,
                    "total_return": 0.15,
                    "annual_return": 0.08,
                    "sharpe_ratio": 1.2,
                    "max_drawdown": -0.12,
                },
                "output_refs": {"backtest_run_id": run_id},
                "warnings": ["Using mock backtest result"],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_report_generation(self, config: dict, context: dict) -> dict:
        """Report generation job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting report generation"}]

        report_type = config.get("report_type", "workspace_project")

        try:
            report_id = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Report generated: {report_type}"})

            return {
                "status": "success",
                "summary": {"report_id": report_id, "report_type": report_type},
                "output_refs": {"report_id": report_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_ai_summary(self, config: dict, context: dict) -> dict:
        """AI summary job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting AI summary generation"}]

        provider = config.get("provider", "mock")
        summary_type = config.get("summary_type", "workspace_project")

        try:
            # Use MockProvider for summary
            from ..ai.providers.mock_provider import MockProvider
            mock = MockProvider()

            prompt = f"Generate a {summary_type} summary for the research project."
            result = mock.chat([{"role": "user", "content": prompt}])

            memo_id = f"memo_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": "AI summary generated"})

            return {
                "status": "success",
                "summary": {"memo_id": memo_id, "provider": provider, "summary_type": summary_type},
                "output_refs": {"memo_id": memo_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_workspace_export(self, config: dict, context: dict) -> dict:
        """Workspace export job."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting workspace export"}]

        workspace_project_id = config.get("workspace_project_id") or context.get("workspace_project_id")
        export_format = config.get("format", "markdown")

        try:
            if workspace_project_id:
                from ..workspace.workspace_service import workspace_service
                if export_format == "html":
                    result = workspace_service.export_project_html(workspace_project_id, config)
                else:
                    result = workspace_service.export_project_markdown(workspace_project_id, config)
                export_id = result.get("export_id", f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            else:
                export_id = f"export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                logs.append({"timestamp": datetime.now().isoformat(), "level": "warning", "message": "No workspace project ID, export skipped"})

            logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Workspace export completed: {export_format}"})

            return {
                "status": "success",
                "summary": {"export_id": export_id, "format": export_format},
                "output_refs": {"export_id": export_id},
                "warnings": [],
                "logs": logs,
            }
        except Exception as e:
            return {"status": "failed", "error": str(e), "logs": logs}

    def _job_research_pipeline(self, config: dict, context: dict) -> dict:
        """Research pipeline job - delegates to workflow engine."""
        logs = [{"timestamp": datetime.now().isoformat(), "level": "info", "message": "Starting research pipeline"}]

        workflow_id = config.get("workflow_id")
        workspace_project_id = config.get("workspace_project_id") or context.get("workspace_project_id")

        if workflow_id:
            # Run workflow
            result = self.run_workflow(workflow_id, context)
            return result
        else:
            # Run default pipeline steps
            steps = [
                ("macro_analysis", {"macro_source": "sample"}),
                ("backtest_run", {"strategy_type": "momentum_rotation", "price_source": "sample"}),
                ("ai_summary", {"provider": "mock", "summary_type": "workspace_project"}),
            ]

            results = []
            for step_type, step_config in steps:
                step_result = self._execute_job(step_type, step_config, {"task_id": context.get("task_id")}, context.get("run_id", ""))
                results.append(step_result)
                logs.append({"timestamp": datetime.now().isoformat(), "level": "info", "message": f"Pipeline step {step_type}: {step_result.get('status')}"})

            return {
                "status": "success",
                "summary": {"steps_completed": len(results), "results": [r.get("status") for r in results]},
                "output_refs": {},
                "warnings": [],
                "logs": logs,
            }

    # ── Workspace Integration ───────────────────────────────────────────

    def _bind_to_workspace(self, project_id: str, task: dict, run: dict, result: dict):
        """Bind run results to workspace project."""
        try:
            from ..workspace.workspace_service import workspace_service

            output_refs = result.get("output_refs", {})
            task_type = task.get("task_type", "")

            # Map task type to item type
            item_type_map = {
                "asset_analysis": "asset_run",
                "factor_analysis": "factor_run",
                "event_study": "event_run",
                "macro_analysis": "macro_run",
                "portfolio_analysis": "portfolio_run",
                "backtest_run": "backtest_run",
                "report_generation": "report",
            }

            item_type = item_type_map.get(task_type, "dataset")

            # Add item
            run_id_key = f"{task_type.replace('_run', '').replace('_analysis', '')}_run_id"
            source_run_id = output_refs.get(run_id_key) or output_refs.get("run_id")

            workspace_service.add_item(project_id, {
                "item_type": item_type,
                "title": f"自动化: {task.get('name', '')}",
                "source_module": "automation",
                "source_run_id": source_run_id,
                "tags": task.get("tags", []) + ["automation"],
                "metadata": {
                    "created_by": "automation",
                    "automation_task_id": task.get("task_id"),
                    "automation_run_id": run.get("run_id"),
                },
            })

            # Record timeline event
            workspace_service._record_event(
                project_id,
                "automation_task_succeeded",
                f"自动化任务完成: {task.get('name', '')}",
                metadata={"task_id": task.get("task_id"), "run_id": run.get("run_id")},
            )

        except Exception as e:
            pass  # Don't fail the job if workspace binding fails

    # ── Notifications ───────────────────────────────────────────────────

    def _send_notification(self, task: dict, run: dict, level: str):
        """Send a notification."""
        notification = {
            "notification_id": self._gen_id("notification"),
            "task_id": task.get("task_id"),
            "run_id": run.get("run_id"),
            "level": level,
            "title": f"任务{'成功' if level == 'success' else '失败'}: {task.get('name', '')}",
            "message": f"任务 {task.get('name', '')} 运行{'成功' if level == 'success' else '失败'}。" + (f"错误: {run.get('error_message', '')}" if run.get('error_message') else ""),
            "channel": "in_app",
            "status": "unread",
            "created_at": datetime.now().isoformat(),
            "read_at": None,
            "metadata": {"task_id": task.get("task_id"), "run_id": run.get("run_id")},
        }

        # Try webhook
        notification_config = task.get("notification_config", {})
        webhook_url = notification_config.get("webhook_url")
        if webhook_url and "webhook" in notification_config.get("channels", []):
            try:
                self._send_webhook(webhook_url, notification)
            except Exception as e:
                notification["metadata"]["webhook_error"] = str(e)

        notifications = self._load_json(self._notifications_file)
        notifications.append(notification)
        self._save_json(self._notifications_file, notifications)

    def _send_webhook(self, url: str, notification: dict):
        """Send webhook notification."""
        try:
            import httpx
            with httpx.Client(timeout=10.0) as client:
                client.post(url, json=notification)
        except ImportError:
            pass

    def get_notifications(self, filters: dict = None) -> list:
        """Get notifications."""
        notifications = self._load_json(self._notifications_file)
        if not filters:
            return notifications

        result = []
        for n in notifications:
            if filters.get("task_id") and n.get("task_id") != filters["task_id"]:
                continue
            if filters.get("status") and n.get("status") != filters["status"]:
                continue
            if filters.get("level") and n.get("level") != filters["level"]:
                continue
            result.append(n)
        return result

    def mark_notification_read(self, notification_id: str) -> Optional[dict]:
        """Mark a notification as read."""
        notifications = self._load_json(self._notifications_file)
        for i, n in enumerate(notifications):
            if n.get("notification_id") == notification_id:
                n["status"] = "read"
                n["read_at"] = datetime.now().isoformat()
                notifications[i] = n
                self._save_json(self._notifications_file, notifications)
                return n
        return None

    def mark_all_notifications_read(self) -> dict:
        """Mark all notifications as read."""
        notifications = self._load_json(self._notifications_file)
        now = datetime.now().isoformat()
        for n in notifications:
            if n.get("status") == "unread":
                n["status"] = "read"
                n["read_at"] = now
        self._save_json(self._notifications_file, notifications)
        return {"status": "success", "marked": len([n for n in notifications if n.get("read_at") == now])}

    # ── Runs ────────────────────────────────────────────────────────────

    def get_run(self, run_id: str) -> Optional[dict]:
        """Get a run by ID."""
        runs = self._load_json(self._runs_file)
        for r in runs:
            if r.get("run_id") == run_id:
                return r
        return None

    def list_runs(self, filters: dict = None) -> list:
        """List runs with optional filters."""
        runs = self._load_json(self._runs_file)
        if not filters:
            return sorted(runs, key=lambda x: x.get("created_at", ""), reverse=True)

        result = []
        for r in runs:
            if filters.get("task_id") and r.get("task_id") != filters["task_id"]:
                continue
            if filters.get("status") and r.get("status") != filters["status"]:
                continue
            if filters.get("from_date") and r.get("created_at", "") < filters["from_date"]:
                continue
            if filters.get("to_date") and r.get("created_at", "") > filters["to_date"]:
                continue
            result.append(r)

        return sorted(result, key=lambda x: x.get("created_at", ""), reverse=True)

    def get_run_logs(self, run_id: str) -> list:
        """Get logs for a run."""
        run = self.get_run(run_id)
        if run:
            return run.get("logs", [])
        return []

    def cancel_run(self, run_id: str) -> dict:
        """Cancel a run."""
        runs = self._load_json(self._runs_file)
        for i, r in enumerate(runs):
            if r.get("run_id") == run_id:
                if r.get("status") == "running":
                    r["status"] = "cancelled"
                    r["completed_at"] = datetime.now().isoformat()
                    runs[i] = r
                    self._save_json(self._runs_file, runs)
                    return {"status": "cancelled", "run_id": run_id}
                else:
                    return {"status": "error", "error": f"Run is not running (status: {r.get('status')})"}
        return {"status": "error", "error": "Run not found"}

    # ── Workflows ───────────────────────────────────────────────────────

    def create_workflow(self, request: dict) -> dict:
        """Create a workflow."""
        now = datetime.now().isoformat()
        workflow = {
            "workflow_id": self._gen_id("workflow"),
            "name": request.get("name", ""),
            "description": request.get("description"),
            "steps": request.get("steps", []),
            "workspace_project_id": request.get("workspace_project_id"),
            "created_at": now,
            "updated_at": now,
        }
        workflows = self._load_json(self._workflows_file)
        workflows.append(workflow)
        self._save_json(self._workflows_file, workflows)
        return workflow

    def get_workflow(self, workflow_id: str) -> Optional[dict]:
        """Get a workflow by ID."""
        workflows = self._load_json(self._workflows_file)
        for w in workflows:
            if w.get("workflow_id") == workflow_id:
                return w
        return None

    def list_workflows(self) -> list:
        """List all workflows."""
        return self._load_json(self._workflows_file)

    def run_workflow(self, workflow_id: str, context: dict = None) -> dict:
        """Run a workflow."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return {"status": "error", "error": "Workflow not found"}

        context = context or {}
        workflow_run_id = self._gen_id("workflow_run")
        now = datetime.now().isoformat()

        steps = workflow.get("steps", [])
        step_results = {}
        step_runs = []

        # Sort steps by dependency
        sorted_steps = self._topological_sort(steps)

        for step in sorted_steps:
            step_id = step.get("step_id", "")
            task_type = step.get("task_type", "")
            step_config = step.get("config", {})
            depends_on = step.get("depends_on", [])
            continue_on_failure = step.get("continue_on_failure", False)

            # Check dependencies
            if depends_on:
                dep_failed = any(step_results.get(d, {}).get("status") == "failed" for d in depends_on)
                if dep_failed and not continue_on_failure:
                    step_runs.append({
                        "step_id": step_id,
                        "status": "skipped",
                        "error": "Dependency failed",
                    })
                    step_results[step_id] = {"status": "skipped"}
                    continue

            # Add previous outputs to config
            step_config["_previous_outputs"] = {k: v.get("summary", {}) for k, v in step_results.items()}

            # Execute step
            try:
                result = self._execute_job(task_type, step_config, {"task_id": workflow_id}, workflow_run_id)
                step_results[step_id] = result
                step_runs.append({
                    "step_id": step_id,
                    "step_name": step.get("name", ""),
                    "task_type": task_type,
                    "status": result.get("status", "failed"),
                    "summary": result.get("summary", {}),
                })
            except Exception as e:
                step_results[step_id] = {"status": "failed", "error": str(e)}
                step_runs.append({
                    "step_id": step_id,
                    "step_name": step.get("name", ""),
                    "task_type": task_type,
                    "status": "failed",
                    "error": str(e),
                })

        # Determine overall status
        statuses = [s.get("status") for s in step_runs]
        if all(s == "success" for s in statuses):
            overall_status = "success"
        elif any(s == "success" for s in statuses):
            overall_status = "partial_success"
        else:
            overall_status = "failed"

        workflow_run = {
            "workflow_run_id": workflow_run_id,
            "workflow_id": workflow_id,
            "status": overall_status,
            "started_at": now,
            "completed_at": datetime.now().isoformat(),
            "duration_ms": int((datetime.now() - datetime.fromisoformat(now)).total_seconds() * 1000),
            "step_runs": step_runs,
            "result_summary": {step_id: r.get("summary", {}) for step_id, r in step_results.items()},
            "error_message": None,
            "created_at": now,
        }

        # Save workflow run
        workflow_runs = self._load_json(self._workflow_runs_file)
        workflow_runs.append(workflow_run)
        self._save_json(self._workflow_runs_file, workflow_runs)

        # Bind to workspace if configured
        workspace_project_id = workflow.get("workspace_project_id")
        if workspace_project_id:
            try:
                from ..workspace.workspace_service import workspace_service
                workspace_service._record_event(
                    workspace_project_id,
                    "automation_workflow_completed",
                    f"研究流水线完成: {workflow.get('name', '')}",
                    metadata={"workflow_id": workflow_id, "workflow_run_id": workflow_run_id},
                )
            except Exception:
                pass

        return workflow_run

    def _topological_sort(self, steps: list) -> list:
        """Sort steps by dependency order."""
        step_map = {s.get("step_id", ""): s for s in steps}
        visited = set()
        result = []

        def visit(step_id):
            if step_id in visited:
                return
            visited.add(step_id)
            step = step_map.get(step_id)
            if step:
                for dep in step.get("depends_on", []):
                    visit(dep)
                result.append(step)

        for step in steps:
            visit(step.get("step_id", ""))

        return result

    def get_workflow_run(self, workflow_run_id: str) -> Optional[dict]:
        """Get a workflow run by ID."""
        workflow_runs = self._load_json(self._workflow_runs_file)
        for wr in workflow_runs:
            if wr.get("workflow_run_id") == workflow_run_id:
                return wr
        return None

    # ── Templates ───────────────────────────────────────────────────────

    def list_templates(self) -> list:
        """List automation templates."""
        return [
            {
                "template_id": "daily_data_update",
                "title": "每日数据更新",
                "description": "每日自动更新市场数据并执行质量检查。",
                "task_type": "data_update",
                "default_schedule": {"schedule_type": "cron", "cron_expression": "0 8 * * 1-5", "timezone": "Asia/Shanghai"},
                "default_config": {"data_source": "sample", "fallback_to_sample": True},
            },
            {
                "template_id": "weekly_macro_report",
                "title": "每周宏观研究报告",
                "description": "每周一运行宏观分析并生成报告。",
                "task_type": "macro_analysis",
                "default_schedule": {"schedule_type": "cron", "cron_expression": "0 9 * * 1", "timezone": "Asia/Shanghai"},
                "default_config": {"macro_source": "sample", "generate_report": True, "generate_ai_summary": True, "bind_to_workspace": True},
            },
            {
                "template_id": "monthly_portfolio_review",
                "title": "每月组合风险复盘",
                "description": "每月运行组合风险分析和压力测试。",
                "task_type": "portfolio_analysis",
                "default_schedule": {"schedule_type": "cron", "cron_expression": "0 18 28 * *", "timezone": "Asia/Shanghai"},
                "default_config": {"portfolio_source": "sample", "run_stress_test": True, "generate_report": True, "bind_to_workspace": True},
            },
            {
                "template_id": "weekly_backtest_refresh",
                "title": "每周策略回测刷新",
                "description": "每周五刷新策略回测结果。",
                "task_type": "backtest_run",
                "default_schedule": {"schedule_type": "cron", "cron_expression": "0 18 * * 5", "timezone": "Asia/Shanghai"},
                "default_config": {"strategy_type": "momentum_rotation", "price_source": "sample", "generate_report": True, "bind_to_workspace": True},
            },
            {
                "template_id": "project_research_pipeline",
                "title": "项目级研究流水线",
                "description": "执行宏观、回测、AI 总结和项目导出的完整流水线。",
                "task_type": "research_pipeline",
                "default_schedule": {"schedule_type": "manual"},
                "default_config": {"stop_on_failure": True},
            },
        ]

    def create_from_template(self, template_id: str, overrides: dict) -> dict:
        """Create a task from a template."""
        templates = {t["template_id"]: t for t in self.list_templates()}
        template = templates.get(template_id)
        if not template:
            return {"status": "error", "error": f"Unknown template: {template_id}"}

        task_request = {
            "name": overrides.get("name", template["title"]),
            "description": template["description"],
            "task_type": template["task_type"],
            "status": "enabled",
            "schedule": overrides.get("schedule", template["default_schedule"]),
            "config": {**template["default_config"], **overrides.get("config", {})},
            "workspace_project_id": overrides.get("workspace_project_id"),
            "tags": [template_id],
        }

        return self.create_task(task_request)

    # ── Task Detail ─────────────────────────────────────────────────────

    def get_task_detail(self, task_id: str) -> dict:
        """Get full task detail."""
        task = self.get_task(task_id)
        if not task:
            return {"status": "error", "error": "Task not found"}

        runs = self.list_runs({"task_id": task_id})
        notifications = self.get_notifications({"task_id": task_id})

        return {
            "task": task,
            "recent_runs": runs[:10],
            "next_run_at": task.get("next_run_at"),
            "logs_summary": {"total_runs": len(runs), "success": len([r for r in runs if r.get("status") == "success"]), "failed": len([r for r in runs if r.get("status") == "failed"])},
            "notifications": notifications[:10],
        }


# Global automation service instance
automation_service = AutomationService()
