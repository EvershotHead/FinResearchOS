"""MacroResultTool - Read and explain MacroLab results."""
from typing import Any

from .base import BaseAITool


class MacroResultTool(BaseAITool):
    """Tool for reading and explaining MacroLab results."""

    name = "macro_result"
    description = "读取并解释 MacroLab 宏观分析结果，包括宏观评分、周期识别、轮动信号等"
    input_schema = {
        "type": "object",
        "properties": {
            "run_id": {
                "type": "string",
                "description": "分析运行 ID（为空时使用最近一次）",
            },
            "include_rotation_signals": {
                "type": "boolean",
                "description": "是否包含轮动信号",
                "default": True,
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute macro result tool."""
        try:
            from ....api.macro import macro_runs

            run_id = tool_input.get("run_id")

            if run_id and run_id in macro_runs:
                result = macro_runs[run_id]
            elif macro_runs:
                run_id = max(macro_runs.keys())
                result = macro_runs[run_id]
            else:
                return self._success_result(
                    summary={"status": "no_data", "message": "未找到 MacroLab 分析结果。请先在 MacroLab 运行一次宏观分析。"},
                    data={},
                    warnings=["未找到分析结果，请先运行 MacroLab 宏观分析"],
                )

            # Extract key results
            summary_data = result.get("summary", {})
            current_regime = result.get("current_regime", "unknown")
            category_scores = result.get("category_scores", {})
            rotation_signals = result.get("rotation_signals", [])

            summary = {
                "run_id": run_id,
                "current_regime": current_regime,
                "composite_score": summary_data.get("composite_score"),
                "date_range": f"{summary_data.get('start_date', '')} to {summary_data.get('end_date', '')}",
            }

            # Add category scores
            for cat, score in category_scores.items():
                summary[f"score_{cat}"] = score

            return self._success_result(
                summary=summary,
                data={
                    "current_regime": current_regime,
                    "category_scores": category_scores,
                    "rotation_signals": rotation_signals,
                    "quality_warnings": result.get("quality_warnings", []),
                },
                citations=[{"source": "MacroLab", "section": "宏观策略分析"}],
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"获取宏观分析结果失败: {str(e)}")
