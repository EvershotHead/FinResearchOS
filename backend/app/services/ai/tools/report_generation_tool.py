"""ReportGenerationTool - Generate report sections using ReportLab."""
import uuid
from datetime import datetime
from typing import Any

from .base import BaseAITool


class ReportGenerationTool(BaseAITool):
    """Tool for generating report sections and research memos."""

    name = "report_generation"
    description = "生成研究报告段落或研究备忘录，支持 summary、methodology、risk_analysis、conclusion 等类型"
    input_schema = {
        "type": "object",
        "properties": {
            "report_type": {
                "type": "string",
                "enum": ["asset", "factor", "event", "macro", "portfolio", "backtest", "memo"],
                "description": "报告类型",
            },
            "run_id": {
                "type": "string",
                "description": "分析运行 ID",
            },
            "section_type": {
                "type": "string",
                "enum": ["summary", "methodology", "result_interpretation", "risk_analysis", "limitation", "conclusion"],
                "description": "段落类型",
            },
            "format": {
                "type": "string",
                "enum": ["markdown"],
                "description": "输出格式",
                "default": "markdown",
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute report generation tool."""
        try:
            report_type = tool_input.get("report_type", "memo")
            section_type = tool_input.get("section_type", "summary")

            # Get context from the relevant lab
            report_context = self._get_report_context(report_type, tool_input.get("run_id"))

            # Generate the report section
            content = self._generate_section(section_type, report_type, report_context)

            report_id = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

            return self._success_result(
                summary={
                    "report_id": report_id,
                    "report_type": report_type,
                    "section_type": section_type,
                    "word_count": len(content),
                },
                data={
                    "report_id": report_id,
                    "title": f"{report_type.upper()} - {section_type}",
                    "content": content,
                    "format": "markdown",
                },
                citations=[{"source": "ReportLab", "section": section_type}],
                display_type="text",
            )
        except Exception as e:
            return self._error_result(f"生成报告失败: {str(e)}")

    def _get_report_context(self, report_type: str, run_id: str | None) -> dict:
        """Get context data for report generation."""
        context = {"module": report_type}

        try:
            if report_type == "backtest":
                from ....api.backtest import backtest_runs
                if run_id and run_id in backtest_runs:
                    result = backtest_runs[run_id]
                elif backtest_runs:
                    result = backtest_runs[max(backtest_runs.keys())]
                else:
                    return context
                context["metrics"] = result.get("summary", {})
                context["risk_metrics"] = result.get("risk_metrics", {})

            elif report_type == "portfolio":
                from ....api.portfolio import portfolio_runs
                if run_id and run_id in portfolio_runs:
                    result = portfolio_runs[run_id]
                elif portfolio_runs:
                    result = portfolio_runs[max(portfolio_runs.keys())]
                else:
                    return context
                context["metrics"] = result.get("summary", {})
                context["risk_metrics"] = result.get("risk_metrics", {})

            elif report_type == "factor":
                from ....api.factors import factor_runs
                if run_id and run_id in factor_runs:
                    result = factor_runs[run_id]
                elif factor_runs:
                    result = factor_runs[max(factor_runs.keys())]
                else:
                    return context
                context["metrics"] = result.get("summary", {})

            elif report_type == "macro":
                from ....api.macro import macro_runs
                if run_id and run_id in macro_runs:
                    result = macro_runs[run_id]
                elif macro_runs:
                    result = macro_runs[max(macro_runs.keys())]
                else:
                    return context
                context["metrics"] = result.get("summary", {})

            elif report_type == "event":
                from ....api.events import event_runs
                if run_id and run_id in event_runs:
                    result = event_runs[run_id]
                elif event_runs:
                    result = event_runs[max(event_runs.keys())]
                else:
                    return context
                context["metrics"] = result.get("summary", {})
        except Exception:
            pass

        return context

    def _generate_section(self, section_type: str, report_type: str, context: dict) -> str:
        """Generate a report section using templates."""
        metrics = context.get("metrics", {})
        risk_metrics = context.get("risk_metrics", {})

        if section_type == "summary":
            return self._generate_summary(report_type, metrics)
        elif section_type == "methodology":
            return self._generate_methodology(report_type)
        elif section_type == "risk_analysis":
            return self._generate_risk_analysis(report_type, risk_metrics)
        elif section_type == "limitation":
            return self._generate_limitation(report_type)
        elif section_type == "conclusion":
            return self._generate_conclusion(report_type, metrics)
        else:
            return self._generate_summary(report_type, metrics)

    def _generate_summary(self, report_type: str, metrics: dict) -> str:
        """Generate summary section."""
        lines = [f"## {report_type.upper()} 分析结果摘要\n"]

        if not metrics:
            lines.append("暂无分析数据。请先运行相关分析。")
            return "\n".join(lines)

        lines.append("### 关键指标\n")
        lines.append("| 指标 | 数值 |")
        lines.append("|------|------|")

        for key, value in metrics.items():
            if isinstance(value, float):
                if "return" in key or "drawdown" in key or "var" in key:
                    lines.append(f"| {key} | {value*100:.2f}% |")
                else:
                    lines.append(f"| {key} | {value:.4f} |")
            elif value is not None:
                lines.append(f"| {key} | {value} |")

        lines.append("\n*本分析基于历史样本数据，不代表未来表现。*")
        return "\n".join(lines)

    def _generate_methodology(self, report_type: str) -> str:
        """Generate methodology section."""
        methods = {
            "backtest": "本回测分析采用历史模拟方法，基于指定策略在历史价格数据上进行模拟交易。交易成本模型包含佣金、滑点和印花税。信号滞后设置避免了未来函数偏差。",
            "portfolio": "组合分析基于历史收益率数据，计算风险指标、风险贡献和压力测试结果。优化采用均值-方差框架，考虑约束条件下的最优权重。",
            "factor": "因子分析采用横截面回归方法，计算因子 IC 和 ICIR。分组回测按因子值分 quintile，比较各组收益表现。",
            "macro": "宏观分析基于宏观经济指标的转换和评分，识别经济周期阶段，并生成大类资产轮动信号。",
            "event": "事件研究采用事件窗口方法，计算异常收益 (AR) 和累计异常收益 (CAR)，并进行统计显著性检验。",
        }
        return f"## 方法说明\n\n{methods.get(report_type, '暂无方法说明。')}"

    def _generate_risk_analysis(self, report_type: str, risk_metrics: dict) -> str:
        """Generate risk analysis section."""
        lines = [f"## {report_type.upper()} 风险分析\n"]

        if risk_metrics:
            lines.append("### 风险指标\n")
            for key, value in risk_metrics.items():
                if isinstance(value, (int, float)):
                    lines.append(f"- **{key}**: {value}")
            lines.append("")

        lines.append("### 风险提示\n")
        lines.append("1. 历史表现不代表未来结果")
        lines.append("2. 模型基于历史数据估计，存在估计误差")
        lines.append("3. 交易成本和流动性约束可能影响实际执行")
        lines.append("4. 参数敏感性需要进一步验证")
        lines.append("\n*本分析仅供研究参考，不构成投资建议。*")
        return "\n".join(lines)

    def _generate_limitation(self, report_type: str) -> str:
        """Generate limitation section."""
        return f"""## {report_type.upper()} 研究局限

### 主要假设与局限

1. **数据质量**：分析结果依赖于输入数据的准确性和完整性
2. **模型假设**：模型基于特定假设（如正态分布、线性关系），实际可能偏离
3. **样本偏差**：历史样本可能存在生存偏差和选择偏差
4. **参数稳定性**：模型参数可能随时间变化
5. **交易成本**：实际交易成本可能高于模型假设

### 建议进一步验证

- 样本外测试验证策略稳健性
- 参数敏感性分析评估模型依赖
- 不同市场环境下的表现分析
- 实际交易成本和流动性评估

*本分析仅供研究参考，不构成投资建议。*"""

    def _generate_conclusion(self, report_type: str, metrics: dict) -> str:
        """Generate conclusion section."""
        lines = [f"## {report_type.upper()} 结论\n"]

        if metrics:
            lines.append("基于本次分析，主要结论如下：\n")

            # Extract key findings
            total_return = metrics.get("total_return")
            sharpe = metrics.get("sharpe_ratio")
            max_dd = metrics.get("max_drawdown")

            if total_return is not None:
                lines.append(f"- 样本内总收益为 {total_return*100:.2f}%")
            if sharpe is not None:
                lines.append(f"- 风险调整后收益（Sharpe）为 {sharpe:.2f}")
            if max_dd is not None:
                lines.append(f"- 最大回撤为 {max_dd*100:.2f}%")
        else:
            lines.append("暂无足够数据得出结论。请先运行相关分析。")

        lines.append("\n### 下一步建议")
        lines.append("- 进行样本外验证")
        lines.append("- 分析参数敏感性")
        lines.append("- 结合宏观状态进行诊断")
        lines.append("\n*本分析仅供研究参考，不构成投资建议。*")
        return "\n".join(lines)
