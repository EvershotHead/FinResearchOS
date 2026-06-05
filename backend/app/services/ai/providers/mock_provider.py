"""Mock LLM Provider - works without any API key."""
import re
from typing import Any

from .base import BaseLLMProvider


# ── Knowledge base for mock responses ──────────────────────────────────────

METRICS_KNOWLEDGE = {
    "sharpe": "Sharpe Ratio 衡量单位总波动风险对应的超额收益。计算公式为 (年化收益 - 无风险利率) / 年化波动率。一般而言，Sharpe > 1 表示较好，> 2 表示优秀，但需结合样本期和策略特性判断。",
    "sortino": "Sortino Ratio 类似 Sharpe，但只使用下行波动率（downside deviation）作为风险度量。对非对称收益分布更敏感，适合评估有偏策略。",
    "calmar": "Calmar Ratio = 年化收益 / |最大回撤|。衡量单位最大回撤对应的年化收益，适合评估尾部风险。",
    "max_drawdown": "最大回撤 (Maximum Drawdown) 是净值从历史最高点到最低点的最大跌幅。是衡量策略最坏情况的重要指标。",
    "var": "VaR (Value at Risk) 表示在给定置信水平下的最大预期损失。例如 95% VaR = -2% 表示有 95% 的把握日亏损不超过 2%。",
    "cvar": "CVaR (Conditional VaR) 又称 Expected Shortfall，是 VaR 以下损失的平均值。比 VaR 更能反映尾部风险。",
    "alpha": "Alpha 表示策略相对基准的超额收益。正 alpha 表示策略跑赢基准，负 alpha 表示跑输。",
    "beta": "Beta 衡量策略对基准的敏感度。Beta=1 表示与基准同步，Beta>1 表示放大波动，Beta<1 表示降低波动。",
    "tracking_error": "跟踪误差 (Tracking Error) 是策略收益与基准收益之差的标准差。衡量主动管理的偏离程度。",
    "information_ratio": "信息比率 (Information Ratio) = 超额收益 / 跟踪误差。衡量单位主动风险对应的超额收益。",
    "icir": "ICIR (IC Information Ratio) 是因子 IC 的均值除以 IC 的标准差，衡量因子预测能力的稳定性。ICIR > 0.5 通常认为因子有效。",
    "ic": "IC (Information Coefficient) 是因子值与未来收益的相关系数，衡量因子的预测能力。IC > 0.03 通常认为有一定预测力。",
    "car": "CAR (Cumulative Abnormal Return) 是事件窗口内异常收益的累计值，衡量事件对股价的总体影响。",
    "aar": "AAR (Average Abnormal Return) 是所有事件在某一天的平均异常收益，衡量事件的平均影响。",
}

SYSTEM_USAGE = """我是 FinResearchOS 的智能研究助手，可以帮助你：

1. **解释金融指标**：如 Sharpe、Sortino、VaR、ICIR 等
2. **分析回测结果**：解读 BacktestLab 的策略表现
3. **诊断组合风险**：分析 PortfolioLab 的风险指标
4. **解释因子研究**：解读 FactorLab 的 IC、分组回测结果
5. **说明宏观状态**：解读 MacroLab 的宏观周期和轮动信号
6. **解释事件研究**：解读 EventLab 的异常收益分析
7. **生成报告段落**：为研究报告生成分析文本

你可以直接提问，例如：
- "解释一下 Sharpe Ratio"
- "最近一次回测结果怎么样？"
- "帮我分析当前组合的风险"

本回答仅用于金融研究、学习和模型解释，不构成任何投资建议。"""

RISK_DISCLAIMER = "\n\n---\n*本回答仅用于金融研究、学习和模型解释，不构成任何投资建议。*"


class MockProvider(BaseLLMProvider):
    """Mock LLM provider that works without any external API."""

    name = "mock"
    display_name = "Mock Provider"
    requires_api_key = False

    def chat(
        self,
        messages: list[dict],
        tools: list[dict] | None = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> dict:
        """Generate mock response based on message content."""
        # Get the last user message
        user_msg = ""
        for msg in reversed(messages):
            if msg.get("role") == "user":
                user_msg = msg.get("content", "")
                break

        # Check if there's tool result context
        tool_context = ""
        for msg in messages:
            if msg.get("role") == "tool":
                tool_context = msg.get("content", "")
            if msg.get("role") == "system" and "tool" in msg.get("content", "").lower():
                tool_context += "\n" + msg.get("content", "")

        # Generate response based on content
        content = self._generate_response(user_msg, tool_context)

        return {
            "provider": self.name,
            "model": "mock-finance-research",
            "content": content,
            "tool_calls": [],
            "usage": {
                "input_tokens": len(user_msg) // 4,
                "output_tokens": len(content) // 4,
                "total_tokens": (len(user_msg) + len(content)) // 4,
            },
            "finish_reason": "stop",
        }

    def _generate_response(self, user_msg: str, tool_context: str) -> str:
        """Generate response based on user message and context."""
        msg_lower = user_msg.lower()

        # If we have tool context, summarize it
        if tool_context and len(tool_context) > 50:
            return self._summarize_tool_result(user_msg, tool_context)

        # Check for metric explanations
        for metric, explanation in METRICS_KNOWLEDGE.items():
            if metric.replace("_", " ") in msg_lower or metric in msg_lower:
                return f"## {metric.upper()}\n\n{explanation}{RISK_DISCLAIMER}"

        # Check for system usage questions
        if any(kw in msg_lower for kw in ["你是谁", "你能做什么", "帮助", "help", "功能", "怎么用"]):
            return SYSTEM_USAGE

        # Check for backtest questions
        if any(kw in msg_lower for kw in ["回测", "backtest", "策略"]):
            return self._handle_backtest_question(user_msg)

        # Check for factor questions
        if any(kw in msg_lower for kw in ["因子", "factor", "ic", "icir"]):
            return self._handle_factor_question(user_msg)

        # Check for portfolio questions
        if any(kw in msg_lower for kw in ["组合", "portfolio", "风险", "risk"]):
            return self._handle_portfolio_question(user_msg)

        # Check for macro questions
        if any(kw in msg_lower for kw in ["宏观", "macro", "周期", "regime"]):
            return self._handle_macro_question(user_msg)

        # Check for event questions
        if any(kw in msg_lower for kw in ["事件", "event", "异常收益"]):
            return self._handle_event_question(user_msg)

        # Check for report generation
        if any(kw in msg_lower for kw in ["报告", "report", "生成", "memo"]):
            return self._handle_report_request(user_msg)

        # Default response
        return self._default_response(user_msg)

    def _summarize_tool_result(self, user_msg: str, tool_context: str) -> str:
        """Summarize tool result into readable format."""
        # Parse key metrics from tool context
        summary_parts = ["## 分析结果\n"]

        # Extract common metrics
        metrics_to_find = {
            "total_return": "总收益",
            "annual_return": "年化收益",
            "sharpe_ratio": "Sharpe 比率",
            "max_drawdown": "最大回撤",
            "annual_volatility": "年化波动率",
            "sortino_ratio": "Sortino 比率",
            "calmar_ratio": "Calmar 比率",
            "var_95": "VaR (95%)",
            "cvar_95": "CVaR (95%)",
            "information_ratio": "信息比率",
            "alpha": "Alpha",
            "beta": "Beta",
            "tracking_error": "跟踪误差",
            "ic_mean": "IC 均值",
            "ic_ir": "ICIR",
            "regime": "宏观周期",
        }

        found_metrics = []
        for key, label in metrics_to_find.items():
            # Look for the metric in tool context
            pattern = rf'"{key}"[:\s]*([-\d.]+)'
            match = re.search(pattern, tool_context)
            if match:
                value = match.group(1)
                try:
                    val = float(value)
                    if "return" in key or "drawdown" in key or "var" in key or "cvar" in key:
                        found_metrics.append(f"- **{label}**: {val * 100:.2f}%")
                    else:
                        found_metrics.append(f"- **{label}**: {val:.4f}")
                except ValueError:
                    found_metrics.append(f"- **{label}**: {value}")

        if found_metrics:
            summary_parts.append("### 关键指标\n")
            summary_parts.extend(found_metrics)
            summary_parts.append("")

        # Add interpretation
        summary_parts.append("### 解读\n")
        if "max_drawdown" in tool_context.lower():
            summary_parts.append("最大回撤反映了策略在历史样本中的最坏表现。需要注意：")
            summary_parts.append("1. 历史最大回撤不代表未来最坏情况")
            summary_parts.append("2. 回撤期间的持仓和交易成本值得深入分析")
            summary_parts.append("3. 回撤恢复时间也是重要的风险维度\n")

        if "sharpe" in tool_context.lower():
            summary_parts.append("夏普比率是风险调整后收益的重要指标，但需注意：")
            summary_parts.append("1. 基于历史数据计算，不代表未来表现")
            summary_parts.append("2. 假设收益正态分布，对尾部风险不敏感")
            summary_parts.append("3. 应结合其他指标综合判断\n")

        summary_parts.append("### 研究建议\n")
        summary_parts.append("- 建议进一步分析回撤期间的持仓集中度")
        summary_parts.append("- 可尝试参数敏感性分析验证策略稳健性")
        summary_parts.append("- 结合宏观状态分析策略在不同周期的表现")

        summary_parts.append(RISK_DISCLAIMER)
        return "\n".join(summary_parts)

    def _handle_backtest_question(self, user_msg: str) -> str:
        """Handle backtest-related questions."""
        return f"""## 回测分析说明

BacktestLab 支持以下策略类型的回测分析：

| 策略 | 说明 |
|------|------|
| buy_and_hold | 等权重再平衡 |
| moving_average_timing | 基于均线的风险开关 |
| momentum_rotation | 选择动量最强的资产 |
| factor_long_only | 基于因子得分选股 |
| macro_rotation | 基于宏观周期配置 |

### 解读回测结果时应关注

1. **收益指标**：总收益、年化收益、超额收益
2. **风险指标**：最大回撤、波动率、VaR/CVaR
3. **风险调整收益**：Sharpe、Sortino、Calmar
4. **交易成本**：佣金、滑点、印花税的拖累
5. **换手率**：高换手率增加成本和执行风险
6. **参数敏感性**：策略对参数的依赖程度

### 重要提醒

- 历史回测不代表未来表现
- 样本内优化可能存在过拟合
- 交易成本和流动性约束会影响实际执行
- 信号滞后设置对结果影响显著

如需查看具体回测结果，请使用 BacktestLab 运行一次回测，或提供 run_id。

{RISK_DISCLAIMER}"""

    def _handle_factor_question(self, user_msg: str) -> str:
        """Handle factor-related questions."""
        return f"""## 因子研究说明

FactorLab 支持多因子分析，核心指标包括：

### IC (Information Coefficient)
因子值与未来收益的相关系数。IC > 0.03 通常认为有一定预测力。

### ICIR (IC Information Ratio)
IC 均值 / IC 标准差。ICIR > 0.5 通常认为因子有效且稳定。

### 分组回测
按因子值分组，比较各组收益差异。多空组合收益是因子价值的直接体现。

### 因子有效性判断标准

| 指标 | 一般标准 | 说明 |
|------|----------|------|
| IC 均值 | > 0.03 | 预测能力 |
| ICIR | > 0.5 | 预测稳定性 |
| 多空收益 | > 0 | 因子价值 |
| t 统计量 | > 2 | 统计显著性 |

### 注意事项

- 因子可能在样本期内有效但样本外失效（过拟合）
- 因子之间可能存在相关性（多重共线性）
- 交易成本会侵蚀因子收益
- 因子拥挤度会影响未来表现

{RISK_DISCLAIMER}"""

    def _handle_portfolio_question(self, user_msg: str) -> str:
        """Handle portfolio-related questions."""
        return f"""## 组合风险分析说明

PortfolioLab 提供以下分析维度：

### 风险指标
- 年化波动率、最大回撤、VaR/CVaR
- Sharpe、Sortino、Calmar 等风险调整收益

### 风险贡献
- 各资产对组合总风险的边际贡献
- 风险集中度分析

### 压力测试
- 历史情景（如 2008 金融危机、2020 疫情）
- 自定义冲击情景

### 组合优化
- 最小方差组合
- 最大夏普组合
- 风险平价组合

### 宏观状态分析
- 不同宏观周期下的组合表现
- 宏观风险暴露诊断

如需查看具体组合分析结果，请使用 PortfolioLab 运行分析，或提供 run_id。

{RISK_DISCLAIMER}"""

    def _handle_macro_question(self, user_msg: str) -> str:
        """Handle macro-related questions."""
        return f"""## 宏观策略分析说明

MacroLab 提供以下分析功能：

### 宏观指标转换
- 同比 (YoY)、环比 (MoM)
- 滚动 Z-Score、扩展百分位排名

### 宏观评分
- 增长、通胀、流动性、信贷、利率等类别评分
- 综合宏观评分

### 宏观周期识别
基于增长和通胀动量的四象限模型：

| 增长动量 | 通胀动量 | 周期 |
|----------|----------|------|
| > 0 | ≤ 0 | 复苏 |
| > 0 | > 0 | 过热 |
| ≤ 0 | > 0 | 滞胀 |
| ≤ 0 | ≤ 0 | 衰退 |

### 轮动信号
基于宏观周期的大类资产配置信号（股票、债券、商品、黄金、现金）。

如需查看具体宏观分析结果，请使用 MacroLab 运行分析，或提供 run_id。

{RISK_DISCLAIMER}"""

    def _handle_event_question(self, user_msg: str) -> str:
        """Handle event study questions."""
        return f"""## 事件研究说明

EventLab 提供事件冲击分析功能：

### 核心概念
- **AR (异常收益)**: 实际收益 - 预期收益
- **CAR (累计异常收益)**: 事件窗口内 AR 累计
- **AAR (平均异常收益)**: 所有事件的平均 AR
- **CAAR (累计平均异常收益)**: AAR 的累计值

### 统计检验
- t 检验：AAR/CAR 是否显著不为零
- 符号检验：正 CAR 比例是否显著偏离 50%
- Wilcoxon 检验：非参数检验

### 注意事项
- 事件定义和窗口选择影响结果
- 事件重叠可能导致偏差
- 样本量影响统计检验的效力

{RISK_DISCLAIMER}"""

    def _handle_report_request(self, user_msg: str) -> str:
        """Handle report generation requests."""
        return f"""## 报告生成说明

AICopilot 可以为你生成研究报告段落，支持以下类型：

### 可生成的段落类型
- **summary**: 结果摘要
- **methodology**: 方法说明
- **result_interpretation**: 结果解读
- **risk_analysis**: 风险分析
- **limitation**: 局限性说明
- **conclusion**: 结论

### 使用方法
1. 先在对应模块（如 BacktestLab）运行分析
2. 在对话中请求生成报告段落
3. 指定段落类型和 run_id

### 示例
- "帮我给最近的回测结果写一段风险分析"
- "生成组合分析的方法论说明"
- "为因子研究写一段结论"

生成的报告段落可用于研究报告、投资备忘录等文档。

{RISK_DISCLAIMER}"""

    def _default_response(self, user_msg: str) -> str:
        """Default response for unrecognized questions."""
        return f"""感谢你的提问。

作为 FinResearchOS 的研究助手，我可以帮助你：

1. **解释金融指标**：如 Sharpe、Sortino、VaR、ICIR 等
2. **分析回测结果**：解读策略表现和风险指标
3. **诊断组合风险**：分析风险贡献和压力测试
4. **说明宏观状态**：解读宏观周期和轮动信号
5. **解释事件研究**：解读异常收益分析
6. **生成报告段落**：为研究报告生成分析文本

请尝试更具体的问题，例如：
- "解释 Sharpe Ratio 的含义"
- "最近一次回测结果如何？"
- "帮我分析组合风险"

或者你可以先在对应模块运行分析，然后让我解读结果。

{RISK_DISCLAIMER}"""

    def _is_configured(self) -> bool:
        """Mock provider is always configured."""
        return True
