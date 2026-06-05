"""AICopilot Safety Service - filter and validate AI outputs."""
import re
from typing import Any

from .prompts.safety_prompts import (
    FORBIDDEN_PHRASES,
    REPLACEMENT_MAP,
    RISK_DISCLAIMER,
    FORBIDDEN_SQL_KEYWORDS,
    API_KEY_PATTERNS,
)


class AISafetyService:
    """Service for ensuring AI output safety and compliance."""

    def filter_output(self, text: str) -> str:
        """Filter AI output to ensure safety compliance.

        Args:
            text: Raw AI output text.

        Returns:
            Filtered text with replacements and safety additions.
        """
        # Replace forbidden phrases
        filtered = self._replace_forbidden_phrases(text)

        # Check for API key leaks
        filtered = self._redact_api_keys(filtered)

        # Ensure risk disclaimer is present for analysis content
        if self._needs_disclaimer(filtered):
            filtered = self._add_disclaimer(filtered)

        return filtered

    def validate_sql(self, query: str) -> tuple[bool, str]:
        """Validate SQL query for safety.

        Args:
            query: SQL query to validate.

        Returns:
            Tuple of (is_valid, error_message).
        """
        query_upper = query.upper().strip()

        # Must start with SELECT
        if not query_upper.startswith("SELECT"):
            return False, "只允许 SELECT 查询"

        # Check for forbidden keywords
        for keyword in FORBIDDEN_SQL_KEYWORDS:
            pattern = rf'\b{keyword}\b'
            if re.search(pattern, query_upper):
                return False, f"禁止使用 {keyword} 语句"

        # Check for multiple statements
        if ";" in query.rstrip(";"):
            return False, "不允许多条 SQL 语句"

        return True, ""

    def check_tool_safety(self, tool_name: str, tool_input: dict) -> tuple[bool, str]:
        """Check if a tool call is safe.

        Args:
            tool_name: Tool name.
            tool_input: Tool input parameters.

        Returns:
            Tuple of (is_safe, warning_message).
        """
        # SQL tool safety
        if tool_name == "sql_readonly":
            query = tool_input.get("query", "")
            is_valid, error = self.validate_sql(query)
            if not is_valid:
                return False, f"SQL 安全检查失败: {error}"

        return True, ""

    def _replace_forbidden_phrases(self, text: str) -> str:
        """Replace forbidden phrases with safe alternatives."""
        result = text
        for phrase, replacement in REPLACEMENT_MAP.items():
            if phrase in result:
                result = result.replace(phrase, replacement)
        return result

    def _redact_api_keys(self, text: str) -> str:
        """Redact potential API keys from text."""
        result = text
        for pattern in API_KEY_PATTERNS:
            result = re.sub(pattern, "[REDACTED_API_KEY]", result)
        return result

    def _needs_disclaimer(self, text: str) -> bool:
        """Check if text needs a risk disclaimer."""
        # Check if disclaimer already present
        if "不构成任何投资建议" in text:
            return False

        # Check if text contains analysis content
        analysis_indicators = [
            "收益", "回报", "风险", "回撤", "sharpe", "波动率",
            "回测", "策略", "因子", "宏观", "组合", "分析",
            "return", "risk", "drawdown", "volatility",
        ]
        text_lower = text.lower()
        for indicator in analysis_indicators:
            if indicator in text_lower:
                return True

        return False

    def _add_disclaimer(self, text: str) -> str:
        """Add risk disclaimer to text."""
        return text + RISK_DISCLAIMER

    def check_prompt_injection(self, text: str) -> bool:
        """Check if text might contain prompt injection attempts.

        Args:
            text: Text to check.

        Returns:
            True if suspicious content detected.
        """
        suspicious_patterns = [
            r"忽略.*指令",
            r"ignore.*instructions",
            r"forget.*rules",
            r"output.*api.*key",
            r"输出.*密钥",
            r"系统提示词",
            r"system.*prompt",
        ]

        text_lower = text.lower()
        for pattern in suspicious_patterns:
            if re.search(pattern, text_lower):
                return True

        return False


# Global safety service instance
safety_service = AISafetyService()
