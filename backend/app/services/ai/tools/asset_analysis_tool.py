"""AssetAnalysisTool - Read and explain Asset Terminal results."""
from typing import Any

from .base import BaseAITool


class AssetAnalysisTool(BaseAITool):
    """Tool for reading and explaining asset analysis results."""

    name = "asset_analysis"
    description = "读取并解释 Asset Terminal 单资产分析结果，包括收益率、波动率、风险指标等"
    input_schema = {
        "type": "object",
        "properties": {
            "symbol": {
                "type": "string",
                "description": "资产代码（如 000001.SZ）",
            },
            "run_id": {
                "type": "string",
                "description": "分析运行 ID（为空时使用最近一次）",
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute asset analysis tool."""
        try:
            # Try to get result from API router's in-memory store
            from ....api.analysis import analysis_runs

            run_id = tool_input.get("run_id")
            symbol = tool_input.get("symbol", "")

            if run_id and run_id in analysis_runs:
                result = analysis_runs[run_id]
            elif analysis_runs:
                # Get most recent
                run_id = max(analysis_runs.keys())
                result = analysis_runs[run_id]
            else:
                return self._success_result(
                    summary={"status": "no_data", "message": "未找到 Asset Terminal 分析结果。请先在 Asset Terminal 运行一次分析。"},
                    data={},
                    warnings=["未找到分析结果，请先运行 Asset Terminal 分析"],
                )

            # Extract key metrics
            summary = result.get("summary", {})
            key_metrics = {
                "symbol": summary.get("symbol", symbol),
                "annual_return": summary.get("annual_return"),
                "annual_volatility": summary.get("annual_volatility"),
                "sharpe_ratio": summary.get("sharpe_ratio"),
                "max_drawdown": summary.get("max_drawdown"),
                "sortino_ratio": summary.get("sortino_ratio"),
                "calmar_ratio": summary.get("calmar_ratio"),
                "var_95": summary.get("var_95"),
                "cvar_95": summary.get("cvar_95"),
            }

            # Filter None values
            key_metrics = {k: v for k, v in key_metrics.items() if v is not None}

            return self._success_result(
                summary=key_metrics,
                data={"full_result": result},
                citations=[{"source": "Asset Terminal", "section": "单资产分析"}],
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"获取资产分析结果失败: {str(e)}")
