"""Research Workspace Service - manages projects, items, notes, tasks, hypotheses, datasets, timeline, templates, exports, and AI context."""
import json
import os
import uuid
from datetime import datetime, date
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


class WorkspaceService:
    """Main service for Research Workspace functionality."""

    def __init__(self):
        self.store_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "data", "workspace"
        )
        os.makedirs(self.store_dir, exist_ok=True)
        self._projects_file = os.path.join(self.store_dir, "projects.json")
        self._items_file = os.path.join(self.store_dir, "items.json")
        self._notes_file = os.path.join(self.store_dir, "notes.json")
        self._tasks_file = os.path.join(self.store_dir, "tasks.json")
        self._hypotheses_file = os.path.join(self.store_dir, "hypotheses.json")
        self._datasets_file = os.path.join(self.store_dir, "datasets.json")
        self._timeline_file = os.path.join(self.store_dir, "timeline.json")
        self._exports_file = os.path.join(self.store_dir, "exports.json")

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

    # ── Dashboard ───────────────────────────────────────────────────────

    def get_dashboard_summary(self) -> dict:
        projects = self._load_json(self._projects_file)
        tasks = self._load_json(self._tasks_file)
        items = self._load_json(self._items_file)
        notes = self._load_json(self._notes_file)

        n_projects = len(projects)
        n_active = len([p for p in projects if p.get("status") == "active"])
        n_completed = len([p for p in projects if p.get("status") == "completed"])
        n_archived = len([p for p in projects if p.get("status") == "archived"])
        n_notes = len(notes)
        n_tasks_open = len([t for t in tasks if t.get("status") in ("todo", "doing", "blocked")])
        n_reports = len([i for i in items if i.get("item_type") == "report"])
        n_runs = len([i for i in items if i.get("item_type", "").endswith("_run")])

        recent_activity = self._load_json(self._timeline_file)
        recent_activity.sort(key=lambda x: x.get("created_at", ""), reverse=True)

        task_summary = {
            "todo": len([t for t in tasks if t.get("status") == "todo"]),
            "doing": len([t for t in tasks if t.get("status") == "doing"]),
            "done": len([t for t in tasks if t.get("status") == "done"]),
            "blocked": len([t for t in tasks if t.get("status") == "blocked"]),
        }

        type_counts: dict[str, int] = {}
        for p in projects:
            pt = p.get("project_type", "custom")
            type_counts[pt] = type_counts.get(pt, 0) + 1
        project_type_distribution = [{"type": k, "count": v} for k, v in type_counts.items()]

        return {
            "summary": {
                "n_projects": n_projects,
                "n_active_projects": n_active,
                "n_completed_projects": n_completed,
                "n_archived_projects": n_archived,
                "n_notes": n_notes,
                "n_tasks_open": n_tasks_open,
                "n_reports_linked": n_reports,
                "n_runs_linked": n_runs,
            },
            "recent_projects": projects[:5],
            "recent_activity": recent_activity[:10],
            "task_summary": task_summary,
            "project_type_distribution": project_type_distribution,
        }

    # ── Projects ────────────────────────────────────────────────────────

    def create_project(self, request: dict) -> dict:
        now = datetime.now().isoformat()
        project = {
            "project_id": self._gen_id("project"),
            "title": request.get("title", "Untitled"),
            "description": request.get("description"),
            "project_type": request.get("project_type", "custom"),
            "status": "active",
            "priority": request.get("priority", "medium"),
            "tags": request.get("tags", []),
            "owner": request.get("owner"),
            "start_date": request.get("start_date"),
            "due_date": request.get("due_date"),
            "created_at": now,
            "updated_at": now,
            "archived_at": None,
            "metadata": {},
        }
        projects = self._load_json(self._projects_file)
        projects.append(project)
        self._save_json(self._projects_file, projects)
        self._record_event(project["project_id"], "project_created", f"项目创建: {project['title']}", metadata={"project_type": project["project_type"]})
        return project

    def get_project(self, project_id: str) -> Optional[dict]:
        projects = self._load_json(self._projects_file)
        for p in projects:
            if p.get("project_id") == project_id:
                return p
        return None

    def update_project(self, project_id: str, request: dict) -> Optional[dict]:
        projects = self._load_json(self._projects_file)
        for i, p in enumerate(projects):
            if p.get("project_id") == project_id:
                for key, value in request.items():
                    if value is not None:
                        p[key] = value
                p["updated_at"] = datetime.now().isoformat()
                projects[i] = p
                self._save_json(self._projects_file, projects)
                self._record_event(project_id, "project_updated", f"项目更新: {p['title']}")
                return p
        return None

    def delete_project(self, project_id: str) -> dict:
        projects = self._load_json(self._projects_file)
        projects = [p for p in projects if p.get("project_id") != project_id]
        self._save_json(self._projects_file, projects)
        return {"status": "deleted", "project_id": project_id}

    def archive_project(self, project_id: str) -> Optional[dict]:
        return self.update_project(project_id, {"status": "archived", "archived_at": datetime.now().isoformat()})

    def list_projects(self, filters: dict = None) -> list:
        projects = self._load_json(self._projects_file)
        if not filters:
            return projects
        result = []
        for p in projects:
            if filters.get("status") and p.get("status") != filters["status"]:
                continue
            if filters.get("project_type") and p.get("project_type") != filters["project_type"]:
                continue
            if filters.get("tag") and filters["tag"] not in p.get("tags", []):
                continue
            if filters.get("query"):
                q = filters["query"].lower()
                if q not in p.get("title", "").lower() and q not in (p.get("description") or "").lower():
                    continue
            result.append(p)
        return result

    # ── Project Items ───────────────────────────────────────────────────

    def add_item(self, project_id: str, request: dict) -> dict:
        now = datetime.now().isoformat()
        item = {
            "item_id": self._gen_id("item"),
            "project_id": project_id,
            "item_type": request.get("item_type", "dataset"),
            "title": request.get("title", ""),
            "description": request.get("description"),
            "source_module": request.get("source_module"),
            "source_id": request.get("source_id"),
            "source_run_id": request.get("source_run_id"),
            "source_report_id": request.get("source_report_id"),
            "source_conversation_id": request.get("source_conversation_id"),
            "tags": request.get("tags", []),
            "pinned": request.get("pinned", False),
            "created_at": now,
            "updated_at": now,
            "metadata": {},
        }
        items = self._load_json(self._items_file)
        items.append(item)
        self._save_json(self._items_file, items)
        item["resolved_summary"] = self.resolve_item_summary(item)
        self._record_event(project_id, "item_added", f"添加 {item['item_type']}: {item['title']}", related_item_id=item["item_id"], source_module=item.get("source_module"))
        return item

    def remove_item(self, project_id: str, item_id: str) -> dict:
        items = self._load_json(self._items_file)
        items = [i for i in items if not (i.get("item_id") == item_id and i.get("project_id") == project_id)]
        self._save_json(self._items_file, items)
        self._record_event(project_id, "item_removed", f"移除 item: {item_id}", related_item_id=item_id)
        return {"status": "removed", "item_id": item_id}

    def list_items(self, project_id: str, item_type: str = None) -> list:
        items = self._load_json(self._items_file)
        result = [i for i in items if i.get("project_id") == project_id]
        if item_type:
            result = [i for i in result if i.get("item_type") == item_type]
        return result

    def pin_item(self, project_id: str, item_id: str, pinned: bool) -> Optional[dict]:
        items = self._load_json(self._items_file)
        for i, item in enumerate(items):
            if item.get("item_id") == item_id and item.get("project_id") == project_id:
                items[i]["pinned"] = pinned
                items[i]["updated_at"] = datetime.now().isoformat()
                self._save_json(self._items_file, items)
                return items[i]
        return None

    def resolve_item_summary(self, item: dict) -> dict:
        item_type = item.get("item_type", "")
        source_run_id = item.get("source_run_id")
        if not source_run_id and item_type.endswith("_run"):
            return {"status": "no_run_id", "warnings": ["未指定 run_id"]}
        try:
            if item_type == "backtest_run":
                return self._resolve_backtest_run(source_run_id)
            elif item_type == "macro_run":
                return self._resolve_macro_run(source_run_id)
            elif item_type == "portfolio_run":
                return self._resolve_portfolio_run(source_run_id)
            elif item_type == "factor_run":
                return self._resolve_factor_run(source_run_id)
            elif item_type == "event_run":
                return self._resolve_event_run(source_run_id)
            elif item_type == "asset_run":
                return self._resolve_asset_run(source_run_id)
            elif item_type == "report":
                return {"status": "ok", "type": "report", "report_id": item.get("source_report_id")}
            elif item_type == "ai_conversation":
                return {"status": "ok", "type": "conversation", "conversation_id": item.get("source_conversation_id")}
            else:
                return {"status": "ok", "type": item_type}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    def _resolve_backtest_run(self, run_id: str) -> dict:
        try:
            from ...api.backtest import backtest_runs
            if run_id in backtest_runs:
                result = backtest_runs[run_id]
                summary = result.get("summary", {})
                return {"status": "ok", "strategy_type": summary.get("strategy_type", ""), "total_return": summary.get("total_return"), "annual_return": summary.get("annual_return"), "sharpe_ratio": summary.get("sharpe_ratio"), "max_drawdown": summary.get("max_drawdown")}
            return {"status": "not_found", "warnings": [f"未找到 backtest run: {run_id}"]}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    def _resolve_macro_run(self, run_id: str) -> dict:
        try:
            from ...api.macro import macro_runs
            if run_id in macro_runs:
                result = macro_runs[run_id]
                return {"status": "ok", "current_regime": result.get("current_regime", ""), "composite_score": result.get("summary", {}).get("composite_score")}
            return {"status": "not_found", "warnings": [f"未找到 macro run: {run_id}"]}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    def _resolve_portfolio_run(self, run_id: str) -> dict:
        try:
            from ...api.portfolio import portfolio_runs
            if run_id in portfolio_runs:
                result = portfolio_runs[run_id]
                summary = result.get("summary", {})
                return {"status": "ok", "annual_return": summary.get("annual_return"), "sharpe_ratio": summary.get("sharpe_ratio"), "max_drawdown": summary.get("max_drawdown")}
            return {"status": "not_found", "warnings": [f"未找到 portfolio run: {run_id}"]}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    def _resolve_factor_run(self, run_id: str) -> dict:
        try:
            from ...api.factors import factor_runs
            if run_id in factor_runs:
                result = factor_runs[run_id]
                return {"status": "ok", "n_factors": result.get("summary", {}).get("n_factors", 0)}
            return {"status": "not_found", "warnings": [f"未找到 factor run: {run_id}"]}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    def _resolve_event_run(self, run_id: str) -> dict:
        try:
            from ...api.events import event_runs
            if run_id in event_runs:
                result = event_runs[run_id]
                summary = result.get("summary", {})
                return {"status": "ok", "n_events": summary.get("n_events", 0), "model": summary.get("model", "")}
            return {"status": "not_found", "warnings": [f"未找到 event run: {run_id}"]}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    def _resolve_asset_run(self, run_id: str) -> dict:
        try:
            from ...api.analysis import analysis_runs
            if run_id in analysis_runs:
                result = analysis_runs[run_id]
                summary = result.get("summary", {})
                return {"status": "ok", "symbol": summary.get("symbol", ""), "annual_return": summary.get("annual_return"), "sharpe_ratio": summary.get("sharpe_ratio")}
            return {"status": "not_found", "warnings": [f"未找到 asset run: {run_id}"]}
        except Exception as e:
            return {"status": "error", "warnings": [str(e)]}

    # ── Notes ───────────────────────────────────────────────────────────

    def create_note(self, project_id: str, request: dict) -> dict:
        now = datetime.now().isoformat()
        note = {"note_id": self._gen_id("note"), "project_id": project_id, "title": request.get("title", ""), "content_markdown": request.get("content_markdown", ""), "tags": request.get("tags", []), "linked_items": request.get("linked_items", []), "created_at": now, "updated_at": now}
        notes = self._load_json(self._notes_file)
        notes.append(note)
        self._save_json(self._notes_file, notes)
        self._record_event(project_id, "note_created", f"创建笔记: {note['title']}")
        return note

    def update_note(self, note_id: str, request: dict) -> Optional[dict]:
        notes = self._load_json(self._notes_file)
        for i, n in enumerate(notes):
            if n.get("note_id") == note_id:
                for key, value in request.items():
                    if value is not None:
                        n[key] = value
                n["updated_at"] = datetime.now().isoformat()
                notes[i] = n
                self._save_json(self._notes_file, notes)
                self._record_event(n["project_id"], "note_updated", f"更新笔记: {n['title']}")
                return n
        return None

    def list_notes(self, project_id: str) -> list:
        notes = self._load_json(self._notes_file)
        return [n for n in notes if n.get("project_id") == project_id]

    def delete_note(self, note_id: str) -> dict:
        notes = self._load_json(self._notes_file)
        notes = [n for n in notes if n.get("note_id") != note_id]
        self._save_json(self._notes_file, notes)
        return {"status": "deleted", "note_id": note_id}

    # ── Tasks ───────────────────────────────────────────────────────────

    def create_task(self, project_id: str, request: dict) -> dict:
        now = datetime.now().isoformat()
        task = {"task_id": self._gen_id("task"), "project_id": project_id, "title": request.get("title", ""), "description": request.get("description"), "status": "todo", "priority": request.get("priority", "medium"), "due_date": request.get("due_date"), "linked_items": request.get("linked_items", []), "created_at": now, "updated_at": now, "completed_at": None}
        tasks = self._load_json(self._tasks_file)
        tasks.append(task)
        self._save_json(self._tasks_file, tasks)
        self._record_event(project_id, "task_created", f"创建任务: {task['title']}")
        return task

    def update_task(self, task_id: str, request: dict) -> Optional[dict]:
        tasks = self._load_json(self._tasks_file)
        for i, t in enumerate(tasks):
            if t.get("task_id") == task_id:
                for key, value in request.items():
                    if value is not None:
                        t[key] = value
                t["updated_at"] = datetime.now().isoformat()
                tasks[i] = t
                self._save_json(self._tasks_file, tasks)
                return t
        return None

    def complete_task(self, task_id: str) -> Optional[dict]:
        tasks = self._load_json(self._tasks_file)
        for i, t in enumerate(tasks):
            if t.get("task_id") == task_id:
                t["status"] = "done"
                t["completed_at"] = datetime.now().isoformat()
                t["updated_at"] = datetime.now().isoformat()
                tasks[i] = t
                self._save_json(self._tasks_file, tasks)
                self._record_event(t["project_id"], "task_completed", f"完成任务: {t['title']}")
                return t
        return None

    def list_tasks(self, project_id: str, status: str = None) -> list:
        tasks = self._load_json(self._tasks_file)
        result = [t for t in tasks if t.get("project_id") == project_id]
        if status:
            result = [t for t in result if t.get("status") == status]
        return result

    # ── Hypotheses ──────────────────────────────────────────────────────

    def create_hypothesis(self, project_id: str, request: dict) -> dict:
        now = datetime.now().isoformat()
        hypothesis = {"hypothesis_id": self._gen_id("hyp"), "project_id": project_id, "statement": request.get("statement", ""), "rationale": request.get("rationale"), "status": request.get("status", "untested"), "confidence": request.get("confidence"), "evidence_item_ids": request.get("evidence_item_ids", []), "created_at": now, "updated_at": now}
        hypotheses = self._load_json(self._hypotheses_file)
        hypotheses.append(hypothesis)
        self._save_json(self._hypotheses_file, hypotheses)
        self._record_event(project_id, "hypothesis_created", f"创建假设: {hypothesis['statement'][:50]}")
        return hypothesis

    def update_hypothesis(self, hypothesis_id: str, request: dict) -> Optional[dict]:
        hypotheses = self._load_json(self._hypotheses_file)
        for i, h in enumerate(hypotheses):
            if h.get("hypothesis_id") == hypothesis_id:
                for key, value in request.items():
                    if value is not None:
                        h[key] = value
                h["updated_at"] = datetime.now().isoformat()
                hypotheses[i] = h
                self._save_json(self._hypotheses_file, hypotheses)
                self._record_event(h["project_id"], "hypothesis_updated", f"更新假设: {h['statement'][:50]}")
                return h
        return None

    def link_evidence(self, hypothesis_id: str, item_ids: list) -> Optional[dict]:
        hypotheses = self._load_json(self._hypotheses_file)
        for i, h in enumerate(hypotheses):
            if h.get("hypothesis_id") == hypothesis_id:
                existing = set(h.get("evidence_item_ids", []))
                existing.update(item_ids)
                h["evidence_item_ids"] = list(existing)
                h["updated_at"] = datetime.now().isoformat()
                hypotheses[i] = h
                self._save_json(self._hypotheses_file, hypotheses)
                return h
        return None

    def list_hypotheses(self, project_id: str) -> list:
        hypotheses = self._load_json(self._hypotheses_file)
        return [h for h in hypotheses if h.get("project_id") == project_id]

    # ── Datasets ────────────────────────────────────────────────────────

    def add_dataset_reference(self, project_id: str, request: dict) -> dict:
        now = datetime.now().isoformat()
        dataset = {"dataset_id": self._gen_id("ds"), "project_id": project_id, "name": request.get("name", ""), "data_source": request.get("data_source", ""), "data_type": request.get("data_type", ""), "path_or_table": request.get("path_or_table"), "start_date": request.get("start_date"), "end_date": request.get("end_date"), "symbols": request.get("symbols", []), "description": request.get("description"), "quality_summary": {}, "created_at": now, "metadata": {}}
        datasets = self._load_json(self._datasets_file)
        datasets.append(dataset)
        self._save_json(self._datasets_file, datasets)
        self._record_event(project_id, "dataset_added", f"添加数据集: {dataset['name']}")
        return dataset

    def list_dataset_references(self, project_id: str) -> list:
        datasets = self._load_json(self._datasets_file)
        return [d for d in datasets if d.get("project_id") == project_id]

    # ── Timeline ────────────────────────────────────────────────────────

    def _record_event(self, project_id: str, event_type: str, title: str, description: str = None, related_item_id: str = None, source_module: str = None, metadata: dict = None):
        event = {"event_id": self._gen_id("evt"), "project_id": project_id, "event_type": event_type, "title": title, "description": description, "related_item_id": related_item_id, "source_module": source_module, "created_at": datetime.now().isoformat(), "metadata": metadata or {}}
        timeline = self._load_json(self._timeline_file)
        timeline.append(event)
        self._save_json(self._timeline_file, timeline)

    def get_timeline(self, project_id: str, limit: int = 100) -> list:
        timeline = self._load_json(self._timeline_file)
        project_events = [e for e in timeline if e.get("project_id") == project_id]
        project_events.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return project_events[:limit]

    # ── Templates ───────────────────────────────────────────────────────

    def list_templates(self) -> list:
        return [
            {"template_id": "asset_research", "title": "单资产研究模板", "description": "适合分析某一资产的收益、风险和走势特征。", "project_type": "asset_research", "default_tasks": [{"title": "获取资产行情数据", "priority": "high"}, {"title": "运行 Asset Terminal 分析", "priority": "high"}, {"title": "生成单资产分析报告", "priority": "medium"}, {"title": "写研究结论", "priority": "medium"}], "default_hypotheses": [{"statement": "该资产在样本期内可能存在阶段性收益风险特征。", "status": "untested"}], "recommended_modules": ["asset_terminal", "reportlab", "aicopilot"]},
            {"template_id": "factor_research", "title": "因子研究模板", "description": "适合多因子分析、IC 检验、分组回测和因子评估。", "project_type": "factor_research", "default_tasks": [{"title": "定义股票池", "priority": "high"}, {"title": "选择因子", "priority": "high"}, {"title": "运行 FactorLab", "priority": "high"}, {"title": "分析 IC / Rank IC", "priority": "medium"}, {"title": "生成因子报告", "priority": "medium"}], "default_hypotheses": [{"statement": "所选因子在样本期内可能具有一定的预测能力。", "status": "untested"}], "recommended_modules": ["factorlab", "reportlab", "aicopilot"]},
            {"template_id": "event_study", "title": "事件研究模板", "description": "适合分析事件冲击对资产价格的影响。", "project_type": "event_study", "default_tasks": [{"title": "定义事件类型", "priority": "high"}, {"title": "收集事件 CSV", "priority": "high"}, {"title": "运行 EventLab", "priority": "high"}, {"title": "分析 AR / CAR / CAAR", "priority": "medium"}], "default_hypotheses": [{"statement": "事件发生后可能存在显著的异常收益。", "status": "untested"}], "recommended_modules": ["eventlab", "reportlab", "aicopilot"]},
            {"template_id": "macro_research", "title": "宏观研究模板", "description": "适合宏观周期识别、资产联动和轮动信号研究。", "project_type": "macro_research", "default_tasks": [{"title": "选择宏观指标", "priority": "high"}, {"title": "运行 MacroLab", "priority": "high"}, {"title": "识别宏观状态", "priority": "high"}, {"title": "生成宏观报告", "priority": "medium"}], "default_hypotheses": [{"statement": "宏观状态可能对大类资产表现有显著影响。", "status": "untested"}], "recommended_modules": ["macrolab", "reportlab", "aicopilot"]},
            {"template_id": "portfolio_research", "title": "组合风险研究模板", "description": "适合组合风险管理、压力测试和优化分析。", "project_type": "portfolio_research", "default_tasks": [{"title": "导入组合权重", "priority": "high"}, {"title": "运行 PortfolioLab", "priority": "high"}, {"title": "分析风险贡献", "priority": "high"}, {"title": "生成组合风险报告", "priority": "medium"}], "default_hypotheses": [{"statement": "组合风险可能集中在少数资产上。", "status": "untested"}], "recommended_modules": ["portfoliolab", "reportlab", "aicopilot"]},
            {"template_id": "backtest_research", "title": "策略回测研究模板", "description": "适合策略规则定义、回测分析、参数敏感性和报告。", "project_type": "backtest_research", "default_tasks": [{"title": "定义策略规则", "priority": "high"}, {"title": "准备价格和信号数据", "priority": "high"}, {"title": "运行 BacktestLab", "priority": "high"}, {"title": "分析基准比较", "priority": "medium"}, {"title": "做参数敏感性", "priority": "medium"}, {"title": "生成回测报告", "priority": "medium"}], "default_hypotheses": [{"statement": "策略在样本内可能跑赢基准。", "status": "untested"}, {"statement": "策略表现可能对参数敏感。", "status": "untested"}], "recommended_modules": ["backtestlab", "reportlab", "aicopilot"]},
            {"template_id": "multi_module_research", "title": "多模块研究模板", "description": "适合大型综合研究项目，串联多个分析模块。", "project_type": "multi_module_research", "default_tasks": [{"title": "定义研究问题", "priority": "high"}, {"title": "准备数据集", "priority": "high"}, {"title": "运行宏观分析", "priority": "high"}, {"title": "运行因子分析", "priority": "high"}, {"title": "运行组合分析", "priority": "high"}, {"title": "运行策略回测", "priority": "high"}, {"title": "使用 AICopilot 做跨模块诊断", "priority": "medium"}, {"title": "生成项目级研究报告", "priority": "medium"}], "default_hypotheses": [{"statement": "宏观状态与策略表现之间可能存在关联。", "status": "untested"}], "recommended_modules": ["macrolab", "factorlab", "portfoliolab", "backtestlab", "aicopilot"]},
        ]

    def create_project_from_template(self, template_id: str, overrides: dict) -> dict:
        templates = {t["template_id"]: t for t in self.list_templates()}
        template = templates.get(template_id)
        if not template:
            raise ValueError(f"Unknown template: {template_id}")
        project = self.create_project({"title": overrides.get("title", template["title"]), "description": overrides.get("description", template["description"]), "project_type": template.get("project_type", "custom"), "priority": overrides.get("priority", "medium"), "tags": overrides.get("tags", []) + template.get("recommended_modules", [])})
        for task_def in template.get("default_tasks", []):
            self.create_task(project["project_id"], task_def)
        for hyp_def in template.get("default_hypotheses", []):
            self.create_hypothesis(project["project_id"], hyp_def)
        return project

    # ── Export ───────────────────────────────────────────────────────────

    def export_project_markdown(self, project_id: str, options: dict = None) -> dict:
        options = options or {}
        project = self.get_project(project_id)
        if not project:
            return {"status": "error", "error": "Project not found"}
        export_id = self._gen_id("export")
        lines = []
        lines.append(f"# 研究项目报告：{project['title']}\n")
        lines.append("## 1. 项目摘要\n")
        lines.append(f"- **项目类型**: {project.get('project_type', '')}")
        lines.append(f"- **项目状态**: {project.get('status', '')}")
        lines.append(f"- **优先级**: {project.get('priority', '')}")
        lines.append(f"- **标签**: {', '.join(project.get('tags', []))}")
        lines.append(f"- **创建时间**: {project.get('created_at', '')}")
        if project.get("description"):
            lines.append(f"\n{project['description']}\n")
        if options.get("include_hypotheses", True):
            hypotheses = self.list_hypotheses(project_id)
            if hypotheses:
                lines.append("\n## 2. 研究假设\n")
                for h in hypotheses:
                    lines.append(f"- **假设**: {h['statement']}")
                    lines.append(f"  - 状态: {h.get('status', 'untested')}")
                    if h.get("rationale"):
                        lines.append(f"  - 依据: {h['rationale']}")
                    lines.append("")
        if options.get("include_datasets", True):
            datasets = self.list_dataset_references(project_id)
            if datasets:
                lines.append("\n## 3. 数据与样本\n")
                for d in datasets:
                    lines.append(f"- **{d['name']}**: {d.get('data_source', '')} ({d.get('data_type', '')})")
                    if d.get("start_date"):
                        lines.append(f"  - 区间: {d['start_date']} ~ {d.get('end_date', '')}")
                    lines.append("")
        if options.get("include_runs_summary", True):
            items = self.list_items(project_id)
            run_items = [i for i in items if i.get("item_type", "").endswith("_run")]
            if run_items:
                lines.append("\n## 4. 已绑定分析运行\n")
                for item in run_items:
                    lines.append(f"### {item['title']}")
                    lines.append(f"- 类型: {item.get('item_type', '')}")
                    lines.append(f"- 模块: {item.get('source_module', '')}")
                    lines.append(f"- Run ID: {item.get('source_run_id', '')}")
                    summary = self.resolve_item_summary(item)
                    if summary.get("status") == "ok":
                        for k, v in summary.items():
                            if k not in ("status", "warnings"):
                                lines.append(f"- {k}: {v}")
                    lines.append("")
        if options.get("include_notes", True):
            notes = self.list_notes(project_id)
            if notes:
                lines.append("\n## 5. 研究笔记\n")
                for n in notes:
                    lines.append(f"### {n['title']}\n")
                    lines.append(n.get("content_markdown", ""))
                    lines.append("")
        if options.get("include_tasks", True):
            tasks = self.list_tasks(project_id)
            if tasks:
                lines.append("\n## 6. 任务清单\n")
                status_map = {"todo": "待办", "doing": "进行中", "done": "已完成", "blocked": "阻塞"}
                for t in tasks:
                    lines.append(f"- [{status_map.get(t.get('status', ''), t.get('status', ''))}] {t['title']}")
                lines.append("")
        if options.get("include_timeline", True):
            timeline = self.get_timeline(project_id, limit=20)
            if timeline:
                lines.append("\n## 7. 项目时间线\n")
                for e in timeline:
                    lines.append(f"- {e.get('created_at', '')[:16]} - {e['title']}")
                lines.append("")
        lines.append("\n---\n")
        lines.append("**风险声明**: 本报告仅用于金融研究、学习和模型实验，不构成任何投资建议。\n")
        content = "\n".join(lines)
        exports = self._load_json(self._exports_file)
        export_record = {"export_id": export_id, "project_id": project_id, "format": "markdown", "content": content, "file_path": None, "created_at": datetime.now().isoformat(), "metadata": options}
        exports.append(export_record)
        self._save_json(self._exports_file, exports)
        self._record_event(project_id, "export_created", "导出项目: markdown")
        return export_record

    def export_project_html(self, project_id: str, options: dict = None) -> dict:
        md_result = self.export_project_markdown(project_id, options)
        if md_result.get("status") == "error":
            return md_result
        content = md_result.get("content", "")
        html_content = self._markdown_to_html(content)
        export_id = self._gen_id("export")
        exports = self._load_json(self._exports_file)
        export_record = {"export_id": export_id, "project_id": project_id, "format": "html", "content": html_content, "file_path": None, "created_at": datetime.now().isoformat(), "metadata": options or {}}
        exports.append(export_record)
        self._save_json(self._exports_file, exports)
        return export_record

    def _markdown_to_html(self, md: str) -> str:
        lines = md.split("\n")
        html_lines = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Research Report</title>', '<style>body{font-family:sans-serif;max-width:900px;margin:0 auto;padding:20px;line-height:1.6}', 'h1{color:#1a1a1a;border-bottom:2px solid #3b82f6;padding-bottom:10px}h2{color:#1e40af;margin-top:30px}h3{color:#1e3a5f}', '.disclaimer{background:#fef3c7;padding:15px;border-radius:8px;margin-top:30px}</style></head><body>']
        for line in lines:
            if line.startswith("# "):
                html_lines.append(f"<h1>{line[2:]}</h1>")
            elif line.startswith("## "):
                html_lines.append(f"<h2>{line[3:]}</h2>")
            elif line.startswith("### "):
                html_lines.append(f"<h3>{line[4:]}</h3>")
            elif line.startswith("- **"):
                html_lines.append(f"<li><strong>{line[4:]}</strong></li>")
            elif line.startswith("- "):
                html_lines.append(f"<li>{line[2:]}</li>")
            elif line.startswith("---"):
                html_lines.append("<hr>")
            elif line.startswith("**风险声明**"):
                html_lines.append(f'<div class="disclaimer">{line}</div>')
            elif line.strip():
                html_lines.append(f"<p>{line}</p>")
        html_lines.append("</body></html>")
        return "\n".join(html_lines)

    # ── AI Context ──────────────────────────────────────────────────────

    def build_project_context(self, project_id: str) -> dict:
        project = self.get_project(project_id)
        if not project:
            return {"status": "error", "warnings": ["未找到项目"]}
        items = self.list_items(project_id)
        notes = self.list_notes(project_id)
        tasks = self.list_tasks(project_id)
        hypotheses = self.list_hypotheses(project_id)
        datasets = self.list_dataset_references(project_id)
        linked_runs: dict[str, list] = {}
        for item in items:
            if item.get("item_type", "").endswith("_run"):
                module = item.get("source_module", "unknown")
                if module not in linked_runs:
                    linked_runs[module] = []
                summary = self.resolve_item_summary(item)
                linked_runs[module].append({"item_id": item["item_id"], "run_id": item.get("source_run_id"), "title": item["title"], "summary": summary})
        notes_summary = ""
        if notes:
            notes_parts = []
            for n in notes[:5]:
                content = n.get("content_markdown", "")[:200]
                notes_parts.append(f"### {n['title']}\n{content}")
            notes_summary = "\n\n".join(notes_parts)
        open_tasks = [t for t in tasks if t.get("status") in ("todo", "doing", "blocked")]
        reports = [i for i in items if i.get("item_type") == "report"]
        context_summary = f"## 项目: {project['title']}\n\n类型: {project.get('project_type', '')}\n状态: {project.get('status', '')}\n描述: {project.get('description', '')}\n\n绑定分析运行: {len([i for i in items if i.get('item_type', '').endswith('_run')])} 个\n笔记: {len(notes)} 条\n任务: {len(tasks)} 个 (待办: {len(open_tasks)})\n假设: {len(hypotheses)} 个"
        return {"project_id": project_id, "context_summary": context_summary, "linked_runs": linked_runs, "notes_summary": notes_summary, "hypotheses": hypotheses, "open_tasks": open_tasks, "reports": [{"item_id": r["item_id"], "title": r["title"]} for r in reports], "warnings": []}

    def summarize_project_for_llm(self, project_id: str) -> str:
        ctx = self.build_project_context(project_id)
        if ctx.get("status") == "error":
            return "未找到项目。"
        parts = [ctx["context_summary"]]
        if ctx["linked_runs"]:
            parts.append("\n## 已绑定分析运行\n")
            for module, runs in ctx["linked_runs"].items():
                parts.append(f"### {module}")
                for run in runs:
                    parts.append(f"- {run['title']} ({run.get('run_id', '')})")
        if ctx["notes_summary"]:
            parts.append(f"\n## 笔记摘要\n{ctx['notes_summary']}")
        if ctx["hypotheses"]:
            parts.append("\n## 研究假设\n")
            for h in ctx["hypotheses"]:
                parts.append(f"- {h['statement']} (状态: {h.get('status', 'untested')})")
        if ctx["open_tasks"]:
            parts.append("\n## 待办任务\n")
            for t in ctx["open_tasks"]:
                parts.append(f"- {t['title']} ({t.get('priority', '')})")
        return "\n".join(parts)

    def get_project_linked_runs(self, project_id: str) -> dict:
        items = self.list_items(project_id)
        result: dict[str, list] = {}
        for item in items:
            if item.get("item_type", "").endswith("_run"):
                module = item.get("source_module", "unknown")
                if module not in result:
                    result[module] = []
                result[module].append({"item_id": item["item_id"], "run_id": item.get("source_run_id"), "title": item["title"]})
        return result

    # ── Project Detail ──────────────────────────────────────────────────

    def get_project_detail(self, project_id: str) -> dict:
        project = self.get_project(project_id)
        if not project:
            return {"status": "error", "error": "Project not found"}
        items = self.list_items(project_id)
        notes = self.list_notes(project_id)
        tasks = self.list_tasks(project_id)
        hypotheses = self.list_hypotheses(project_id)
        datasets = self.list_dataset_references(project_id)
        timeline = self.get_timeline(project_id, limit=50)
        for item in items:
            item["resolved_summary"] = self.resolve_item_summary(item)
        n_tasks = len(tasks)
        n_done = len([t for t in tasks if t.get("status") == "done"])
        return {"project": project, "items": items, "notes": notes, "tasks": tasks, "hypotheses": hypotheses, "datasets": datasets, "timeline": timeline, "summary": {"n_items": len(items), "n_notes": len(notes), "n_tasks": n_tasks, "n_tasks_done": n_done, "n_hypotheses": len(hypotheses), "n_datasets": len(datasets), "progress": round(n_done / n_tasks, 2) if n_tasks > 0 else 0}}

    # ── Research Memo ───────────────────────────────────────────────────

    def generate_research_memo(self, project_id: str, options: dict = None) -> dict:
        options = options or {}
        project = self.get_project(project_id)
        if not project:
            return {"status": "error", "error": "Project not found"}
        ctx = self.build_project_context(project_id)
        memo_id = self._gen_id("memo")
        lines = []
        lines.append(f"# 研究备忘录：{project['title']}\n")
        lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        lines.append("## 项目摘要\n")
        lines.append(ctx["context_summary"])
        if ctx["linked_runs"]:
            lines.append("\n## 分析结果摘要\n")
            for module, runs in ctx["linked_runs"].items():
                lines.append(f"### {module}\n")
                for run in runs:
                    lines.append(f"**{run['title']}**")
                    summary = run.get("summary", {})
                    if summary.get("status") == "ok":
                        for k, v in summary.items():
                            if k not in ("status", "warnings"):
                                lines.append(f"- {k}: {v}")
                    lines.append("")
        if options.get("include_hypotheses", True) and ctx["hypotheses"]:
            lines.append("\n## 研究假设\n")
            for h in ctx["hypotheses"]:
                lines.append(f"- **假设**: {h['statement']}")
                lines.append(f"  - 状态: {h.get('status', 'untested')}")
                if h.get("rationale"):
                    lines.append(f"  - 依据: {h['rationale']}")
                lines.append("")
        if options.get("include_notes", True) and ctx["notes_summary"]:
            lines.append(f"\n## 研究笔记\n{ctx['notes_summary']}")
        if ctx["open_tasks"]:
            lines.append("\n## 待办任务\n")
            for t in ctx["open_tasks"]:
                lines.append(f"- {t['title']} (优先级: {t.get('priority', '')})")
            lines.append("")
        lines.append("\n---\n")
        lines.append("**风险声明**: 本备忘录仅用于金融研究、学习和模型实验，不构成任何投资建议。\n")
        content = "\n".join(lines)
        self._record_event(project_id, "ai_memo_generated", "生成研究备忘录")
        return {"memo_id": memo_id, "title": f"研究备忘录：{project['title']}", "content": content, "created_at": datetime.now().isoformat(), "warnings": ["本研究备忘录仅供研究参考，不构成投资建议。"]}


# Global workspace service instance
workspace_service = WorkspaceService()
