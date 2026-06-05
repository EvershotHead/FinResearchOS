"""EventStudyResultTool - Read and explain EventLab results."""
from typing import Any

from .base import BaseAITool


class EventStudyResultTool(BaseAITool):
    """Tool for reading and explaining EventLab results."""

    name = "event_study_result"
    description = "读取并解释 EventLab 事件研究结果，包括 AR、CAR、AAR、CAAR、显著性检验等"
    input_schema = {
        "type": "object",
        "properties": {
            "run_id": {
                "type": "string",
                "description": "分析运行 ID（为空时使用最近一次）",
            },
            "event_type": {
                "type": "string",
                "description": "事件类型（可选）",
            },
            "car_window": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "CAR 窗口（如 [-3, 3]）",
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute event study result tool."""
        try:
            from ....api.events import event_runs

            run_id = tool_input.get("run_id")

            if run_id and run_id in event_runs:
                result = event_runs[run_id]
            elif event_runs:
                run_id = max(event_runs.keys())
                result = event_runs[run_id]
            else:
                return self._success_result(
                    summary={"status": "no_data", "message": "未找到 EventLab 分析结果。请先在 EventLab 运行一次事件研究。"},
                    data={},
                    warnings=["未找到分析结果，请先运行 EventLab 事件研究"],
                )

            # Extract key results
            summary_data = result.get("summary", {})
            car_summary = result.get("car_summary", [])
            group_results = result.get("group_results", [])

            summary = {
                "run_id": run_id,
                "n_events": summary_data.get("n_events", 0),
                "model": summary_data.get("model", ""),
                "date_range": f"{summary_data.get('start_date', '')} to {summary_data.get('end_date', '')}",
            }

            # Add CAR stats
            for car in car_summary[:3]:
                window = car.get("window", "")
                summary[f"car_{window}"] = car.get("mean_car")
                summary[f"t_stat_{window}"] = car.get("t_stat")

            return self._success_result(
                summary=summary,
                data={
                    "car_summary": car_summary,
                    "group_results": group_results,
                    "quality_warnings": result.get("quality_warnings", []),
                },
                citations=[{"source": "EventLab", "section": "事件研究"}],
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"获取事件研究结果失败: {str(e)}")
