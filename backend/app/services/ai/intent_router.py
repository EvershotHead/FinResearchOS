"""Intent Router - classify user messages and select tools."""
import re
from typing import Any


class IntentRouter:
    """Rule-based intent classification for copilot messages."""

    # Intent patterns with keywords and associated tools
    INTENT_PATTERNS = {
        "backtest_question": {
            "keywords": ["回测", "backtest", "策略", "策略表现", "sharpe", "sortino", "calmar", "最大回撤", "交易成本", "换手率", "敏感性"],
            "tools": ["backtest_result"],
        },
        "factor_question": {
            "keywords": ["因子", "factor", "ic", "icir", "分组回测", "多空", "因子收益", "因子分析"],
            "tools": ["factor_result"],
        },
        "portfolio_question": {
            "keywords": ["组合", "portfolio", "风险贡献", "压力测试", "优化", "风险平价", "最小方差"],
            "tools": ["portfolio_result"],
        },
        "macro_question": {
            "keywords": ["宏观", "macro", "周期", "regime", "轮动", "复苏", "过热", "滞胀", "衰退", "宏观评分"],
            "tools": ["macro_result"],
        },
        "event_question": {
            "keywords": ["事件", "event", "异常收益", "car", "aar", "事件研究", "事件窗口"],
            "tools": ["event_study_result"],
        },
        "asset_analysis_question": {
            "keywords": ["资产分析", "asset", "单资产", "收益率", "波动率", "资产表现"],
            "tools": ["asset_analysis"],
        },
        "methodology_question": {
            "keywords": ["什么是", "是什么", "怎么理解", "解释", "定义", "含义", "原理", "公式", "计算方法"],
            "tools": ["methodology_lookup"],
        },
        "report_generation": {
            "keywords": ["报告", "report", "生成报告", "研究备忘录", "memo", "写一段", "生成一段"],
            "tools": ["report_generation"],
        },
        "data_summary": {
            "keywords": ["数据源", "数据", "data", "样本数据", "可用数据", "有什么数据"],
            "tools": ["data_summary"],
        },
    }

    # Cross-module diagnosis patterns
    CROSS_MODULE_PATTERNS = [
        {
            "pattern": r"(宏观|macro).*(组合|portfolio)|组合.*宏观",
            "tools": ["macro_result", "portfolio_result"],
        },
        {
            "pattern": r"(回测|backtest).*(组合|portfolio)|组合.*回测",
            "tools": ["backtest_result", "portfolio_result"],
        },
        {
            "pattern": r"(因子|factor).*(回测|backtest)|回测.*因子",
            "tools": ["factor_result", "backtest_result"],
        },
        {
            "pattern": r"(事件|event).*(资产|asset)|资产.*事件",
            "tools": ["event_study_result", "asset_analysis"],
        },
        {
            "pattern": r"(宏观|macro).*(回测|backtest)|回测.*宏观",
            "tools": ["macro_result", "backtest_result"],
        },
        {
            "pattern": r"诊断|综合分析|跨模块|多模块",
            "tools": ["macro_result", "portfolio_result"],
        },
    ]

    def classify_intent(self, message: str) -> dict:
        """Classify user message intent.

        Args:
            message: User message text.

        Returns:
            Dict with 'intent' and 'tools' keys.
        """
        message_lower = message.lower()

        # Check cross-module patterns first
        for pattern_info in self.CROSS_MODULE_PATTERNS:
            if re.search(pattern_info["pattern"], message_lower):
                return {
                    "intent": "cross_module_diagnosis",
                    "tools": pattern_info["tools"],
                }

        # Score each intent
        scores: dict[str, float] = {}
        for intent, config in self.INTENT_PATTERNS.items():
            score = 0.0
            for keyword in config["keywords"]:
                if keyword in message_lower:
                    score += 1.0
            if score > 0:
                scores[intent] = score

        if not scores:
            return {
                "intent": "general_chat",
                "tools": [],
            }

        # Get highest scoring intent
        best_intent = max(scores, key=scores.get)  # type: ignore
        return {
            "intent": best_intent,
            "tools": self.INTENT_PATTERNS[best_intent]["tools"],
        }

    def select_tools(self, message: str, available_tools: list[str]) -> list[str]:
        """Select tools to use based on message.

        Args:
            message: User message.
            available_tools: List of available tool names.

        Returns:
            List of tool names to use.
        """
        result = self.classify_intent(message)
        tools = result.get("tools", [])

        # Filter to only available tools
        return [t for t in tools if t in available_tools]
