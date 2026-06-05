"""Result Summarizer - summarize tool results for LLM context."""
from typing import Any


class ResultSummarizer:
    """Summarize tool results to reduce context size for LLM."""

    MAX_SUMMARY_LENGTH = 2000

    def summarize_tool_result(self, tool_result: dict) -> str:
        """Summarize a tool result into a concise text.

        Args:
            tool_result: Tool result dict.

        Returns:
            Summarized text.
        """
        tool_name = tool_result.get("tool_name", "unknown")
        status = tool_result.get("status", "unknown")
        summary = tool_result.get("summary", {})
        warnings = tool_result.get("warnings", [])

        parts = [f"## 工具: {tool_name}"]
        parts.append(f"状态: {status}")

        if summary:
            parts.append("\n### 关键指标")
            for key, value in summary.items():
                if isinstance(value, float):
                    if "return" in key or "drawdown" in key or "var" in key:
                        parts.append(f"- {key}: {value*100:.2f}%")
                    else:
                        parts.append(f"- {key}: {value:.4f}")
                elif value is not None:
                    parts.append(f"- {key}: {value}")

        if warnings:
            parts.append("\n### 警告")
            for w in warnings[:3]:
                parts.append(f"- {w}")

        result = "\n".join(parts)

        # Truncate if too long
        if len(result) > self.MAX_SUMMARY_LENGTH:
            result = result[:self.MAX_SUMMARY_LENGTH] + "\n... (已截断)"

        return result

    def summarize_multiple_results(self, tool_results: list[dict]) -> str:
        """Summarize multiple tool results.

        Args:
            tool_results: List of tool result dicts.

        Returns:
            Combined summary text.
        """
        if not tool_results:
            return "无工具调用结果。"

        parts = []
        for result in tool_results:
            parts.append(self.summarize_tool_result(result))

        combined = "\n\n---\n\n".join(parts)

        # Truncate if too long
        if len(combined) > self.MAX_SUMMARY_LENGTH * 2:
            combined = combined[:self.MAX_SUMMARY_LENGTH * 2] + "\n... (已截断)"

        return combined

    def extract_key_metrics(self, tool_result: dict) -> dict:
        """Extract key metrics from tool result.

        Args:
            tool_result: Tool result dict.

        Returns:
            Dict of key metrics.
        """
        summary = tool_result.get("summary", {})
        data = tool_result.get("data", {})

        metrics = {}

        # Extract from summary
        key_fields = [
            "total_return", "annual_return", "sharpe_ratio", "max_drawdown",
            "annual_volatility", "sortino_ratio", "calmar_ratio",
            "var_95", "cvar_95", "information_ratio", "alpha", "beta",
            "tracking_error", "ic_mean", "ic_ir", "current_regime",
        ]

        for field in key_fields:
            if field in summary:
                metrics[field] = summary[field]

        return metrics


# Global summarizer instance
result_summarizer = ResultSummarizer()
