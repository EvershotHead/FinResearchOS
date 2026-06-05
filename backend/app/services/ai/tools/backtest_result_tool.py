"""BacktestResultTool - Read and explain BacktestLab results."""
from typing import Any

from .base import BaseAITool


class BacktestResultTool(BaseAITool):
    """Tool for reading and explaining BacktestLab results."""

    name = "backtest_result"
    description = "读取并解释 BacktestLab 回测结果，包括策略表现、基准比较、回撤、交易成本、换手率、敏感性等"
    input_schema = {
        "type": "object",
        "properties": {
            "run_id": {
                "type": "string",
                "description": "回测运行 ID（为空时使用最近一次）",
            },
            "include_trades": {
                "type": "boolean",
                "description": "是否包含交易记录",
                "default": False,
            },
            "include_positions": {
                "type": "boolean",
                "description": "是否包含持仓记录",
                "default": False,
            },
            "include_sensitivity": {
                "type": "boolean",
                "description": "是否包含敏感性分析",
                "default": True,
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute backtest result tool."""
        try:
            from ....api.backtest import backtest_runs

            run_id = tool_input.get("run_id")

            if run_id and run_id in backtest_runs:
                result = backtest_runs[run_id]
            elif backtest_runs:
                run_id = max(backtest_runs.keys())
                result = backtest_runs[run_id]
            else:
                return self._success_result(
                    summary={"status": "no_data", "message": "未找到 BacktestLab 回测结果。请先在 BacktestLab 运行一次回测。"},
                    data={},
                    warnings=["未找到回测结果，请先运行 BacktestLab 回测"],
                )

            # Extract key results
            summary_data = result.get("summary", {})
            risk_metrics = result.get("risk_metrics", {})
            relative_metrics = result.get("relative_metrics", {})
            turnover_stats = result.get("turnover_stats", {})

            summary = {
                "run_id": run_id,
                "strategy_type": summary_data.get("strategy_type", ""),
                "total_return": summary_data.get("total_return"),
                "annual_return": summary_data.get("annual_return"),
                "sharpe_ratio": summary_data.get("sharpe_ratio"),
                "max_drawdown": summary_data.get("max_drawdown"),
                "annual_volatility": summary_data.get("annual_volatility"),
                "sortino_ratio": summary_data.get("sortino_ratio"),
                "calmar_ratio": summary_data.get("calmar_ratio"),
                "total_trades": summary_data.get("total_trades"),
                "total_costs": summary_data.get("total_costs"),
                "n_rebalances": summary_data.get("n_rebalances"),
            }

            data = {
                "risk_metrics": risk_metrics,
                "relative_metrics": relative_metrics,
                "turnover_summary": turnover_stats,
                "quality_warnings": result.get("quality_warnings", []),
            }

            # Add trades if requested
            if tool_input.get("include_trades", False):
                data["trades"] = result.get("trades", [])[:20]  # Limit to 20

            # Add positions if requested
            if tool_input.get("include_positions", False):
                data["positions"] = result.get("positions", [])[:20]

            # Add sensitivity if requested
            if tool_input.get("include_sensitivity", True):
                data["sensitivity_results"] = result.get("sensitivity_results", [])[:10]

            return self._success_result(
                summary=summary,
                data=data,
                citations=[{"source": "BacktestLab", "section": "策略回测"}],
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"获取回测结果失败: {str(e)}")
