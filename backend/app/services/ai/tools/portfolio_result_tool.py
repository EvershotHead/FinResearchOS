"""PortfolioResultTool - Read and explain PortfolioLab results."""
from typing import Any

from .base import BaseAITool


class PortfolioResultTool(BaseAITool):
    """Tool for reading and explaining PortfolioLab results."""

    name = "portfolio_result"
    description = "读取并解释 PortfolioLab 组合分析结果，包括风险指标、风险贡献、压力测试、优化结果等"
    input_schema = {
        "type": "object",
        "properties": {
            "run_id": {
                "type": "string",
                "description": "分析运行 ID（为空时使用最近一次）",
            },
            "include_stress": {
                "type": "boolean",
                "description": "是否包含压力测试结果",
                "default": True,
            },
            "include_optimization": {
                "type": "boolean",
                "description": "是否包含优化结果",
                "default": True,
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute portfolio result tool."""
        try:
            from ....api.portfolio import portfolio_runs

            run_id = tool_input.get("run_id")

            if run_id and run_id in portfolio_runs:
                result = portfolio_runs[run_id]
            elif portfolio_runs:
                run_id = max(portfolio_runs.keys())
                result = portfolio_runs[run_id]
            else:
                return self._success_result(
                    summary={"status": "no_data", "message": "未找到 PortfolioLab 分析结果。请先在 PortfolioLab 运行一次分析。"},
                    data={},
                    warnings=["未找到分析结果，请先运行 PortfolioLab 组合分析"],
                )

            # Extract key results
            summary_data = result.get("summary", {})
            risk_metrics = result.get("risk_metrics", {})
            risk_contributions = result.get("risk_contributions", [])

            summary = {
                "run_id": run_id,
                "annual_return": summary_data.get("annual_return"),
                "annual_volatility": summary_data.get("annual_volatility"),
                "sharpe_ratio": summary_data.get("sharpe_ratio"),
                "max_drawdown": summary_data.get("max_drawdown"),
                "n_assets": summary_data.get("n_assets"),
            }

            data = {
                "risk_metrics": risk_metrics,
                "risk_contributions": risk_contributions[:10],  # Limit to top 10
                "quality_warnings": result.get("quality_warnings", []),
            }

            # Add stress test results if requested
            if tool_input.get("include_stress", True):
                data["stress_results"] = result.get("stress_results", [])[:5]

            # Add optimization results if requested
            if tool_input.get("include_optimization", True):
                data["optimization_results"] = result.get("optimization_results", [])[:5]

            return self._success_result(
                summary=summary,
                data=data,
                citations=[{"source": "PortfolioLab", "section": "组合风险管理"}],
                display_type="table",
            )
        except Exception as e:
            return self._error_result(f"获取组合分析结果失败: {str(e)}")
