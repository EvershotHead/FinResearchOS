"""FactorResultTool - Read and explain FactorLab results."""
from typing import Any

from .base import BaseAITool


class FactorResultTool(BaseAITool):
    """Tool for reading and explaining FactorLab results."""

    name = "factor_result"
    description = "读取并解释 FactorLab 多因子分析结果，包括 IC、ICIR、分组回测、多空组合等"
    input_schema = {
        "type": "object",
        "properties": {
            "run_id": {
                "type": "string",
                "description": "分析运行 ID（为空时使用最近一次）",
            },
            "factor_name": {
                "type": "string",
                "description": "因子名称（可选，为空时返回所有因子）",
            },
            "include_series": {
                "type": "boolean",
                "description": "是否包含时间序列数据",
                "default": False,
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute factor result tool."""
        try:
            from ....api.factors import factor_runs

            run_id = tool_input.get("run_id")
            factor_name = tool_input.get("factor_name")

            if run_id and run_id in factor_runs:
                result = factor_runs[run_id]
            elif factor_runs:
                run_id = max(factor_runs.keys())
                result = factor_runs[run_id]
            else:
                return self._success_result(
                    summary={"status": "no_data", "message": "未找到 FactorLab 分析结果。请先在 FactorLab 运行一次分析。"},
                    data={},
                    warnings=["未找到分析结果，请先运行 FactorLab 分析"],
                )

            # Extract IC summary
            ic_summary = result.get("ic_summary", [])
            if factor_name:
                ic_summary = [ic for ic in ic_summary if ic.get("factor_name") == factor_name]

            # Extract group backtest
            group_backtest = result.get("group_backtest", [])
            if factor_name:
                group_backtest = [gb for gb in group_backtest if gb.get("factor_name") == factor_name]

            # Build summary
            summary = {
                "run_id": run_id,
                "n_factors": result.get("summary", {}).get("n_factors", 0),
                "date_range": f"{result.get('summary', {}).get('start_date', '')} to {result.get('summary', {}).get('end_date', '')}",
            }

            # Add IC stats for each factor
            for ic in ic_summary[:5]:  # Limit to 5 factors
                fname = ic.get("factor_name", "")
                summary[f"{fname}_ic_mean"] = ic.get("ic_mean")
                summary[f"{fname}_ic_ir"] = ic.get("ic_ir")

            return self._success_result(
                summary=summary,
                data={
                    "ic_summary": ic_summary,
                    "group_backtest": group_backtest,
                    "quality_warnings": result.get("quality_warnings", []),
                },
                citations=[{"source": "FactorLab", "section": "多因子分析"}],
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"获取因子分析结果失败: {str(e)}")
