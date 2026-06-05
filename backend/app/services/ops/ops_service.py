"""Operations & Observability Service - manages health, metrics, logs, audit, backups, diagnostics, config, and security."""
import hashlib
import json
import os
import time
import uuid
import zipfile
from datetime import datetime, timedelta
from typing import Any, Optional

import secrets


def mask_secret(value: str | None) -> str:
    """Mask a secret value for safe display."""
    if not value:
        return "not configured"
    if len(value) <= 4:
        return "****"
    if len(value) <= 12:
        return value[:2] + "****" + value[-2:]
    return value[:4] + "****" + value[-4:]


def hash_ip(ip: str | None) -> str | None:
    """Hash an IP address for privacy."""
    if not ip:
        return None
    return hashlib.sha256(ip.encode()).hexdigest()[:16]


class OpsService:
    """Main service for Operations & Observability functionality."""

    def __init__(self):
        self.store_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data", "ops"
        )
        os.makedirs(self.store_dir, exist_ok=True)
        self._metrics_file = os.path.join(self.store_dir, "metrics.json")
        self._logs_file = os.path.join(self.store_dir, "logs.json")
        self._audit_file = os.path.join(self.store_dir, "audit.json")
        self._errors_file = os.path.join(self.store_dir, "errors.json")
        self._backups_file = os.path.join(self.store_dir, "backups.json")
        self._snapshots_file = os.path.join(self.store_dir, "snapshots.json")
        self._start_time = time.time()

        # In-memory metrics
        self._counters: dict[str, float] = {}
        self._gauges: dict[str, float] = {}
        self._histograms: dict[str, list[float]] = {}

        # Request metrics buffer
        self._request_metrics: list[dict] = []

        # Initialize default metrics
        self._init_default_metrics()

    def _init_default_metrics(self):
        """Initialize default metrics."""
        defaults = [
            "api_requests_total", "api_errors_total", "api_slow_requests_total",
            "automation_runs_total", "automation_runs_success_total", "automation_runs_failed_total",
            "data_quality_checks_total", "data_quality_failures_total",
            "ai_requests_total", "ai_provider_errors_total", "ai_tool_calls_total",
            "reports_generated_total", "report_generation_errors_total",
            "analysis_runs_total", "analysis_errors_total",
            "backtest_runs_total", "portfolio_runs_total", "macro_runs_total",
            "factor_runs_total", "event_runs_total",
        ]
        for name in defaults:
            self._counters[name] = 0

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

    # ── Health Check ────────────────────────────────────────────────────

    def check_health(self) -> dict:
        """Perform comprehensive health check."""
        services = []
        warnings = []

        # Backend
        services.append({
            "service_name": "backend",
            "status": "healthy",
            "latency_ms": 1,
            "checked_at": datetime.now().isoformat(),
        })

        # Database (DuckDB)
        try:
            from ...core.database import db_manager
            start = time.time()
            conn = db_manager.get_connection()
            latency = int((time.time() - start) * 1000)
            services.append({
                "service_name": "duckdb",
                "status": "healthy",
                "latency_ms": latency,
                "checked_at": datetime.now().isoformat(),
            })
        except Exception as e:
            services.append({
                "service_name": "duckdb",
                "status": "unhealthy",
                "message": str(e),
                "checked_at": datetime.now().isoformat(),
            })
            warnings.append(f"DuckDB unhealthy: {e}")

        # Data directories
        data_dir = os.path.join(os.path.dirname(self.store_dir), "..", "data")
        if os.path.exists(data_dir):
            services.append({
                "service_name": "data_directories",
                "status": "healthy",
                "checked_at": datetime.now().isoformat(),
            })
        else:
            services.append({
                "service_name": "data_directories",
                "status": "degraded",
                "message": "Data directory missing",
                "checked_at": datetime.now().isoformat(),
            })

        # Sample data
        samples_dir = os.path.join(data_dir, "samples")
        if os.path.exists(samples_dir) and os.listdir(samples_dir):
            services.append({
                "service_name": "sample_data",
                "status": "healthy",
                "checked_at": datetime.now().isoformat(),
            })
        else:
            services.append({
                "service_name": "sample_data",
                "status": "degraded",
                "message": "No sample data found",
                "checked_at": datetime.now().isoformat(),
            })

        # Scheduler
        try:
            from ...services.automation.automation_service import automation_service
            tasks = automation_service.list_tasks()
            services.append({
                "service_name": "scheduler",
                "status": "healthy",
                "details": {"n_tasks": len(tasks)},
                "checked_at": datetime.now().isoformat(),
            })
        except Exception as e:
            services.append({
                "service_name": "scheduler",
                "status": "degraded",
                "message": str(e),
                "checked_at": datetime.now().isoformat(),
            })

        # Workspace store
        workspace_dir = os.path.join(os.path.dirname(self.store_dir), "workspace")
        if os.path.exists(workspace_dir):
            services.append({
                "service_name": "workspace",
                "status": "healthy",
                "checked_at": datetime.now().isoformat(),
            })
        else:
            services.append({
                "service_name": "workspace",
                "status": "degraded",
                "message": "Workspace store not initialized",
                "checked_at": datetime.now().isoformat(),
            })

        # AI Mock Provider
        try:
            from ...services.ai.providers.mock_provider import MockProvider
            mock = MockProvider()
            if mock.is_available():
                services.append({
                    "service_name": "ai_provider_mock",
                    "status": "healthy",
                    "checked_at": datetime.now().isoformat(),
                })
            else:
                services.append({
                    "service_name": "ai_provider_mock",
                    "status": "degraded",
                    "checked_at": datetime.now().isoformat(),
                })
        except Exception as e:
            services.append({
                "service_name": "ai_provider_mock",
                "status": "unhealthy",
                "message": str(e),
                "checked_at": datetime.now().isoformat(),
            })

        # Determine overall status
        statuses = [s["status"] for s in services]
        if any(s == "unhealthy" for s in statuses):
            overall = "unhealthy"
        elif any(s == "degraded" for s in statuses):
            overall = "degraded"
        else:
            overall = "healthy"

        uptime = int(time.time() - self._start_time)

        return {
            "status": overall,
            "checked_at": datetime.now().isoformat(),
            "uptime_seconds": uptime,
            "version": "0.12.0",
            "environment": os.environ.get("APP_ENV", "development"),
            "services": services,
            "warnings": warnings,
        }

    def check_liveness(self) -> dict:
        """Simple liveness check."""
        return {"status": "ok", "timestamp": datetime.now().isoformat()}

    def check_readiness(self) -> dict:
        """Readiness check - are critical services available."""
        health = self.check_health()
        ready = health["status"] in ("healthy", "degraded")
        return {
            "ready": ready,
            "status": health["status"],
            "checked_at": health["checked_at"],
        }

    # ── Metrics ─────────────────────────────────────────────────────────

    def increment_counter(self, name: str, value: float = 1.0, labels: dict = None):
        """Increment a counter metric."""
        key = name
        if labels:
            key = f"{name}:{json.dumps(labels, sort_keys=True)}"
        self._counters[key] = self._counters.get(key, 0) + value

    def set_gauge(self, name: str, value: float, labels: dict = None):
        """Set a gauge metric."""
        key = name
        if labels:
            key = f"{name}:{json.dumps(labels, sort_keys=True)}"
        self._gauges[key] = value

    def record_histogram(self, name: str, value: float, labels: dict = None):
        """Record a histogram value."""
        key = name
        if labels:
            key = f"{name}:{json.dumps(labels, sort_keys=True)}"
        if key not in self._histograms:
            self._histograms[key] = []
        self._histograms[key].append(value)
        # Keep last 1000 values
        if len(self._histograms[key]) > 1000:
            self._histograms[key] = self._histograms[key][-1000:]

    def record_request_metric(self, metric: dict):
        """Record an API request metric."""
        self._request_metrics.append(metric)
        # Keep last 10000
        if len(self._request_metrics) > 10000:
            self._request_metrics = self._request_metrics[-10000:]

        # Update counters
        self.increment_counter("api_requests_total")
        if metric.get("status_code", 200) >= 400:
            self.increment_counter("api_errors_total")
        if metric.get("latency_ms", 0) > 1000:
            self.increment_counter("api_slow_requests_total")

        # Record latency
        self.record_histogram("api_request_latency_ms", metric.get("latency_ms", 0))

    def get_metrics_summary(self) -> dict:
        """Get metrics summary."""
        # API metrics
        api_requests = self._counters.get("api_requests_total", 0)
        api_errors = self._counters.get("api_errors_total", 0)
        api_slow = self._counters.get("api_slow_requests_total", 0)

        latencies = self._histograms.get("api_request_latency_ms", [])
        p50 = self._percentile(latencies, 50) if latencies else 0
        p95 = self._percentile(latencies, 95) if latencies else 0
        p99 = self._percentile(latencies, 99) if latencies else 0

        api = {
            "requests_total": int(api_requests),
            "errors_total": int(api_errors),
            "error_rate": round(api_errors / api_requests, 4) if api_requests > 0 else 0,
            "p50_latency_ms": round(p50, 1),
            "p95_latency_ms": round(p95, 1),
            "p99_latency_ms": round(p99, 1),
            "slow_requests_total": int(api_slow),
        }

        # Automation metrics
        auto_runs = self._counters.get("automation_runs_total", 0)
        auto_success = self._counters.get("automation_runs_success_total", 0)
        auto_failed = self._counters.get("automation_runs_failed_total", 0)
        automation = {
            "runs_total": int(auto_runs),
            "success_total": int(auto_success),
            "failed_total": int(auto_failed),
            "success_rate": round(auto_success / auto_runs, 4) if auto_runs > 0 else 0,
        }

        # Data quality
        dq_checks = self._counters.get("data_quality_checks_total", 0)
        dq_failures = self._counters.get("data_quality_failures_total", 0)
        data_quality = {
            "checks_total": int(dq_checks),
            "failures_total": int(dq_failures),
        }

        # AI
        ai_requests = self._counters.get("ai_requests_total", 0)
        ai_errors = self._counters.get("ai_provider_errors_total", 0)
        ai = {
            "requests_total": int(ai_requests),
            "errors_total": int(ai_errors),
        }

        # Reports
        reports_total = self._counters.get("reports_generated_total", 0)
        report_errors = self._counters.get("report_generation_errors_total", 0)
        reports = {
            "generated_total": int(reports_total),
            "errors_total": int(report_errors),
        }

        # Analysis
        analysis = {
            "runs_total": int(self._counters.get("analysis_runs_total", 0)),
            "errors_total": int(self._counters.get("analysis_errors_total", 0)),
            "backtest_runs_total": int(self._counters.get("backtest_runs_total", 0)),
            "portfolio_runs_total": int(self._counters.get("portfolio_runs_total", 0)),
            "macro_runs_total": int(self._counters.get("macro_runs_total", 0)),
            "factor_runs_total": int(self._counters.get("factor_runs_total", 0)),
            "event_runs_total": int(self._counters.get("event_runs_total", 0)),
        }

        return {
            "api": api,
            "automation": automation,
            "data_quality": data_quality,
            "ai": ai,
            "reports": reports,
            "analysis": analysis,
        }

    def _percentile(self, data: list, p: float) -> float:
        """Calculate percentile."""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        k = (len(sorted_data) - 1) * p / 100
        f = int(k)
        c = f + 1
        if c >= len(sorted_data):
            return sorted_data[-1]
        d = k - f
        return sorted_data[f] + d * (sorted_data[c] - sorted_data[f])

    # ── Logs ────────────────────────────────────────────────────────────

    def write_log(self, level: str, message: str, logger: str = "app",
                  request_id: str = None, module: str = None, context: dict = None):
        """Write a log entry."""
        log_entry = {
            "log_id": self._gen_id("log"),
            "timestamp": datetime.now().isoformat(),
            "level": level.upper(),
            "logger": logger,
            "message": message,
            "request_id": request_id,
            "module": module,
            "context": context or {},
        }

        logs = self._load_json(self._logs_file)
        logs.append(log_entry)
        # Keep last 10000
        if len(logs) > 10000:
            logs = logs[-10000:]
        self._save_json(self._logs_file, logs)

    def query_logs(self, level: str = None, module: str = None, request_id: str = None,
                   query: str = None, from_date: str = None, to_date: str = None,
                   limit: int = 100) -> dict:
        """Query log entries."""
        logs = self._load_json(self._logs_file)

        filtered = []
        for log in logs:
            if level and log.get("level") != level.upper():
                continue
            if module and log.get("module") != module:
                continue
            if request_id and log.get("request_id") != request_id:
                continue
            if query and query.lower() not in log.get("message", "").lower():
                continue
            if from_date and log.get("timestamp", "") < from_date:
                continue
            if to_date and log.get("timestamp", "") > to_date:
                continue
            filtered.append(log)

        filtered.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return {"logs": filtered[:limit], "total": len(filtered)}

    # ── Errors ──────────────────────────────────────────────────────────

    def record_error(self, error_type: str, message: str, request_id: str = None,
                     module: str = None, path: str = None, severity: str = "error",
                     metadata: dict = None):
        """Record an error event."""
        error = {
            "error_id": self._gen_id("err"),
            "request_id": request_id,
            "error_type": error_type,
            "message": message,
            "module": module,
            "path": path,
            "severity": severity,
            "stack_trace_available": False,
            "created_at": datetime.now().isoformat(),
            "metadata": metadata or {},
        }

        errors = self._load_json(self._errors_file)
        errors.append(error)
        # Keep last 1000
        if len(errors) > 1000:
            errors = errors[-1000:]
        self._save_json(self._errors_file, errors)

        # Also write to logs
        self.write_log("ERROR", message, module=module, request_id=request_id)

    def query_errors(self, error_type: str = None, module: str = None,
                     from_date: str = None, limit: int = 100) -> dict:
        """Query error events."""
        errors = self._load_json(self._errors_file)

        filtered = []
        for err in errors:
            if error_type and err.get("error_type") != error_type:
                continue
            if module and err.get("module") != module:
                continue
            if from_date and err.get("created_at", "") < from_date:
                continue
            filtered.append(err)

        filtered.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return {"errors": filtered[:limit], "total": len(filtered)}

    def get_error(self, error_id: str) -> Optional[dict]:
        """Get error by ID."""
        errors = self._load_json(self._errors_file)
        for err in errors:
            if err.get("error_id") == error_id:
                return err
        return None

    # ── Audit ───────────────────────────────────────────────────────────

    def record_audit(self, action: str, resource_type: str, actor_type: str = "system",
                     actor_user_id: str = None, resource_id: str = None, module: str = None,
                     outcome: str = "success", request_id: str = None, metadata: dict = None):
        """Record an audit event."""
        event = {
            "audit_id": self._gen_id("audit"),
            "actor_user_id": actor_user_id,
            "actor_type": actor_type,
            "action": action,
            "resource_type": resource_type,
            "resource_id": resource_id,
            "module": module,
            "outcome": outcome,
            "request_id": request_id,
            "metadata": self._mask_dict_secrets(metadata or {}),
            "created_at": datetime.now().isoformat(),
        }

        events = self._load_json(self._audit_file)
        events.append(event)
        # Keep last 10000
        if len(events) > 10000:
            events = events[-10000:]
        self._save_json(self._audit_file, events)

    def query_audit(self, action: str = None, module: str = None, actor_type: str = None,
                    outcome: str = None, from_date: str = None, limit: int = 100) -> dict:
        """Query audit events."""
        events = self._load_json(self._audit_file)

        filtered = []
        for evt in events:
            if action and evt.get("action") != action:
                continue
            if module and evt.get("module") != module:
                continue
            if actor_type and evt.get("actor_type") != actor_type:
                continue
            if outcome and evt.get("outcome") != outcome:
                continue
            if from_date and evt.get("created_at", "") < from_date:
                continue
            filtered.append(evt)

        filtered.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return {"events": filtered[:limit], "total": len(filtered)}

    # ── Config Inspector ────────────────────────────────────────────────

    def get_config_status(self) -> dict:
        """Get configuration status."""
        env = os.environ.get("APP_ENV", "development")
        debug = os.environ.get("DEBUG", "false").lower() == "true"
        single_user = os.environ.get("SINGLE_USER_MODE", "true").lower() == "true"

        required = [
            {"name": "DATABASE_URL", "configured": bool(os.environ.get("DATABASE_URL")), "masked_value": mask_secret(os.environ.get("DATABASE_URL")), "required": True},
        ]

        optional = [
            {"name": "TUSHARE_TOKEN", "configured": bool(os.environ.get("TUSHARE_TOKEN")), "masked_value": mask_secret(os.environ.get("TUSHARE_TOKEN"))},
            {"name": "OPENAI_COMPATIBLE_API_KEY", "configured": bool(os.environ.get("OPENAI_COMPATIBLE_API_KEY")), "masked_value": mask_secret(os.environ.get("OPENAI_COMPATIBLE_API_KEY"))},
            {"name": "CLAUDE_API_KEY", "configured": bool(os.environ.get("CLAUDE_API_KEY")), "masked_value": mask_secret(os.environ.get("CLAUDE_API_KEY"))},
            {"name": "LOCAL_LLM_BASE_URL", "configured": bool(os.environ.get("LOCAL_LLM_BASE_URL")), "masked_value": os.environ.get("LOCAL_LLM_BASE_URL", "")},
        ]

        warnings = []
        if debug and env == "production":
            warnings.append("DEBUG is enabled in production. This is a security risk.")
        if os.environ.get("CORS_ALLOWED_ORIGINS") == "*":
            warnings.append("CORS allows all origins. Restrict in production.")

        return {
            "environment": env,
            "debug": debug,
            "single_user_mode": single_user,
            "required": required,
            "optional": optional,
            "warnings": warnings,
        }

    def _mask_dict_secrets(self, d: dict) -> dict:
        """Mask secret values in a dictionary."""
        secret_keys = {"api_key", "token", "password", "secret", "authorization", "cookie",
                       "tushare_token", "openai_compatible_api_key", "claude_api_key",
                       "local_llm_api_key", "anthropic_auth_token"}
        result = {}
        for k, v in d.items():
            if any(sk in k.lower() for sk in secret_keys):
                result[k] = mask_secret(str(v)) if v else "not configured"
            elif isinstance(v, dict):
                result[k] = self._mask_dict_secrets(v)
            else:
                result[k] = v
        return result

    # ── Backups ─────────────────────────────────────────────────────────

    def create_backup(self, backup_type: str = "config", include_data: bool = False,
                      include_reports: bool = True, include_workspace: bool = True) -> dict:
        """Create a backup."""
        backup_id = self._gen_id("backup")
        backup_dir = os.path.join(os.path.dirname(self.store_dir), "backups")
        os.makedirs(backup_dir, exist_ok=True)

        file_path = os.path.join(backup_dir, f"{backup_id}.zip")

        record = {
            "backup_id": backup_id,
            "backup_type": backup_type,
            "status": "running",
            "file_path": file_path,
            "size_bytes": None,
            "checksum": None,
            "started_at": datetime.now().isoformat(),
            "completed_at": None,
            "error_message": None,
            "metadata": {"include_data": include_data, "include_reports": include_reports, "include_workspace": include_workspace},
        }

        try:
            # Create zip backup
            with zipfile.ZipFile(file_path, "w", zipfile.ZIP_DEFLATED) as zf:
                # Add config
                zf.writestr("config_summary.json", json.dumps(self.get_config_status(), indent=2, default=str))

                # Add ops data
                for fname in ["metrics.json", "logs.json", "audit.json", "errors.json"]:
                    fpath = os.path.join(self.store_dir, fname)
                    if os.path.exists(fpath):
                        zf.write(fpath, f"ops/{fname}")

                # Add workspace data
                if include_workspace:
                    workspace_dir = os.path.join(os.path.dirname(self.store_dir), "workspace")
                    if os.path.exists(workspace_dir):
                        for fname in os.listdir(workspace_dir):
                            fpath = os.path.join(workspace_dir, fname)
                            if os.path.isfile(fpath) and fname.endswith(".json"):
                                zf.write(fpath, f"workspace/{fname}")

                # Add automation data
                automation_dir = os.path.join(os.path.dirname(self.store_dir), "automation")
                if os.path.exists(automation_dir):
                    for fname in os.listdir(automation_dir):
                        fpath = os.path.join(automation_dir, fname)
                        if os.path.isfile(fpath) and fname.endswith(".json"):
                            zf.write(fpath, f"automation/{fname}")

            # Calculate checksum
            with open(file_path, "rb") as f:
                checksum = hashlib.sha256(f.read()).hexdigest()

            record["status"] = "success"
            record["completed_at"] = datetime.now().isoformat()
            record["size_bytes"] = os.path.getsize(file_path)
            record["checksum"] = checksum

        except Exception as e:
            record["status"] = "failed"
            record["error_message"] = str(e)
            record["completed_at"] = datetime.now().isoformat()

        # Save backup record
        backups = self._load_json(self._backups_file)
        backups.append(record)
        self._save_json(self._backups_file, backups)

        # Write audit
        self.record_audit("backup_created", "backup", resource_id=backup_id, module="ops",
                          outcome=record["status"])

        return record

    def list_backups(self) -> list:
        """List all backups."""
        return self._load_json(self._backups_file)

    def get_backup(self, backup_id: str) -> Optional[dict]:
        """Get backup by ID."""
        backups = self._load_json(self._backups_file)
        for b in backups:
            if b.get("backup_id") == backup_id:
                return b
        return None

    def verify_backup(self, backup_id: str) -> dict:
        """Verify a backup."""
        backup = self.get_backup(backup_id)
        if not backup:
            return {"backup_id": backup_id, "valid": False, "message": "Backup not found"}

        file_path = backup.get("file_path", "")
        if not os.path.exists(file_path):
            return {"backup_id": backup_id, "valid": False, "file_exists": False, "message": "File not found"}

        # Verify checksum
        with open(file_path, "rb") as f:
            actual_checksum = hashlib.sha256(f.read()).hexdigest()

        expected_checksum = backup.get("checksum", "")
        checksum_match = actual_checksum == expected_checksum

        return {
            "backup_id": backup_id,
            "valid": checksum_match,
            "checksum_match": checksum_match,
            "file_exists": True,
            "message": "Backup verified" if checksum_match else "Checksum mismatch",
        }

    # ── Diagnostics ─────────────────────────────────────────────────────

    def generate_diagnostics(self, options: dict = None) -> dict:
        """Generate a diagnostics report."""
        options = options or {}
        diagnostic_id = self._gen_id("diag")

        parts = []
        summary = {}

        # Health
        health = self.check_health()
        summary["health_status"] = health["status"]
        parts.append(f"# 系统诊断报告\n")
        parts.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        parts.append(f"## 1. 系统健康状态\n")
        parts.append(f"**整体状态**: {health['status']}\n")
        parts.append(f"**运行时间**: {health.get('uptime_seconds', 0)} 秒\n")
        parts.append(f"**版本**: {health.get('version', '')}\n")
        parts.append(f"**环境**: {health.get('environment', '')}\n")

        for svc in health.get("services", []):
            status_icon = "✅" if svc["status"] == "healthy" else "⚠️" if svc["status"] == "degraded" else "❌"
            parts.append(f"- {status_icon} {svc['service_name']}: {svc['status']}")
            if svc.get("message"):
                parts.append(f" - {svc['message']}")
            parts.append("")

        # Config
        if options.get("include_config", True):
            config = self.get_config_status()
            parts.append("\n## 2. 配置状态\n")
            parts.append(f"**环境**: {config['environment']}\n")
            parts.append(f"**DEBUG**: {config['debug']}\n")
            parts.append(f"**单用户模式**: {config['single_user_mode']}\n")

            parts.append("\n### 必需配置\n")
            for item in config.get("required", []):
                status = "✅" if item["configured"] else "❌"
                parts.append(f"- {status} {item['name']}: {item.get('masked_value', 'not configured')}\n")

            parts.append("\n### 可选配置\n")
            for item in config.get("optional", []):
                status = "✅" if item["configured"] else "⚪"
                parts.append(f"- {status} {item['name']}: {item.get('masked_value', 'not configured')}\n")

            if config.get("warnings"):
                parts.append("\n### 配置警告\n")
                for w in config["warnings"]:
                    parts.append(f"- ⚠️ {w}\n")

        # Metrics
        if options.get("include_metrics", True):
            metrics = self.get_metrics_summary()
            summary["api_requests"] = metrics["api"]["requests_total"]
            summary["api_errors"] = metrics["api"]["errors_total"]
            parts.append("\n## 3. API 指标\n")
            parts.append(f"- 请求总数: {metrics['api']['requests_total']}\n")
            parts.append(f"- 错误总数: {metrics['api']['errors_total']}\n")
            parts.append(f"- 错误率: {metrics['api']['error_rate']}\n")
            parts.append(f"- P50 延迟: {metrics['api']['p50_latency_ms']}ms\n")
            parts.append(f"- P95 延迟: {metrics['api']['p95_latency_ms']}ms\n")
            parts.append(f"- P99 延迟: {metrics['api']['p99_latency_ms']}ms\n")

            parts.append("\n### 自动化任务\n")
            parts.append(f"- 运行总数: {metrics['automation']['runs_total']}\n")
            parts.append(f"- 成功率: {metrics['automation']['success_rate']}\n")

        # Recent errors
        if options.get("include_recent_errors", True):
            errors = self.query_errors(limit=10)
            summary["recent_errors"] = errors["total"]
            if errors["errors"]:
                parts.append("\n## 4. 最近错误\n")
                for err in errors["errors"][:5]:
                    parts.append(f"- [{err.get('created_at', '')[:16]}] {err.get('error_type', '')}: {err.get('message', '')}\n")

        # Automation
        if options.get("include_recent_automation_runs", True):
            try:
                from ...services.automation.automation_service import automation_service
                runs = automation_service.list_runs()
                failed = [r for r in runs if r.get("status") == "failed"]
                summary["automation_runs_total"] = len(runs)
                summary["automation_failed"] = len(failed)
                if failed:
                    parts.append("\n## 5. 最近失败的自动化任务\n")
                    for run in failed[:5]:
                        parts.append(f"- [{run.get('created_at', '')[:16]}] {run.get('task_id', '')}: {run.get('error_message', '')}\n")
            except Exception:
                pass

        # Security
        parts.append("\n## 6. 安全配置\n")
        parts.append(f"- CORS: {os.environ.get('CORS_ALLOWED_ORIGINS', 'default')}\n")
        parts.append(f"- Rate Limit: {'enabled' if os.environ.get('ENABLE_RATE_LIMIT', 'false').lower() == 'true' else 'disabled'}\n")
        parts.append(f"- Secret Masking: {'enabled' if os.environ.get('SECRET_MASKING_ENABLED', 'true').lower() == 'true' else 'disabled'}\n")

        # Disclaimer
        parts.append("\n---\n")
        parts.append("**声明**: 本诊断报告仅用于系统运维和研究流程复盘，不构成任何投资建议。\n")

        content = "\n".join(parts)

        # Save report
        diag_dir = os.path.join(os.path.dirname(self.store_dir), "diagnostics")
        os.makedirs(diag_dir, exist_ok=True)
        file_path = os.path.join(diag_dir, f"{diagnostic_id}.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        return {
            "diagnostic_id": diagnostic_id,
            "status": "success",
            "summary": summary,
            "content_markdown": content,
            "file_path": file_path,
            "created_at": datetime.now().isoformat(),
        }

    # ── System Info ─────────────────────────────────────────────────────

    def get_system_info(self) -> dict:
        """Get system information."""
        import platform
        return {
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "hostname": platform.node(),
            "uptime_seconds": int(time.time() - self._start_time),
            "environment": os.environ.get("APP_ENV", "development"),
            "version": "0.12.0",
        }


# Global ops service instance
ops_service = OpsService()
