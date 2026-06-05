"""Report generation prompts for AICopilot."""


def get_report_prompt(section_type: str, context: dict) -> str:
    """Get prompt for generating a report section.

    Args:
        section_type: Type of section to generate.
        context: Context data for the report.

    Returns:
        Prompt string for report generation.
    """
    prompts = {
        "summary": _get_summary_prompt,
        "methodology": _get_methodology_prompt,
        "result_interpretation": _get_result_interpretation_prompt,
        "risk_analysis": _get_risk_analysis_prompt,
        "limitation": _get_limitation_prompt,
        "conclusion": _get_conclusion_prompt,
    }

    prompt_fn = prompts.get(section_type, _get_summary_prompt)
    return prompt_fn(context)


def _get_summary_prompt(context: dict) -> str:
    """Generate summary section prompt."""
    module = context.get("module", "analysis")
    metrics = context.get("metrics", {})
    date_range = context.get("date_range", "")

    metrics_text = "\n".join([f"- {k}: {v}" for k, v in metrics.items()])

    return f"""请为以下{module}分析结果撰写一段"结果摘要"段落，用于研究报告。

分析期间：{date_range}

关键指标：
{metrics_text}

要求：
1. 简洁概括核心发现
2. 突出关键指标
3. 使用客观的研究语气
4. 不包含投资建议
5. 约 150-250 字
"""


def _get_methodology_prompt(context: dict) -> str:
    """Generate methodology section prompt."""
    module = context.get("module", "analysis")
    params = context.get("parameters", {})

    params_text = "\n".join([f"- {k}: {v}" for k, v in params.items()])

    return f"""请为以下{module}分析撰写一段"方法说明"段落，用于研究报告。

分析参数：
{params_text}

要求：
1. 说明分析方法和模型
2. 解释关键参数选择
3. 说明数据来源和处理
4. 使用专业的学术语气
5. 约 200-300 字
"""


def _get_result_interpretation_prompt(context: dict) -> str:
    """Generate result interpretation prompt."""
    module = context.get("module", "analysis")
    metrics = context.get("metrics", {})
    findings = context.get("findings", [])

    metrics_text = "\n".join([f"- {k}: {v}" for k, v in metrics.items()])
    findings_text = "\n".join([f"- {f}" for f in findings])

    return f"""请为以下{module}分析结果撰写一段"结果解读"段落，用于研究报告。

关键指标：
{metrics_text}

主要发现：
{findings_text}

要求：
1. 解释指标含义和数值意义
2. 分析可能的原因
3. 与基准或预期对比
4. 保持客观中立
5. 约 200-350 字
"""


def _get_risk_analysis_prompt(context: dict) -> str:
    """Generate risk analysis section prompt."""
    module = context.get("module", "analysis")
    risk_metrics = context.get("risk_metrics", {})
    warnings = context.get("warnings", [])

    risk_text = "\n".join([f"- {k}: {v}" for k, v in risk_metrics.items()])
    warnings_text = "\n".join([f"- {w}" for w in warnings])

    return f"""请为以下{module}分析撰写一段"风险与局限"段落，用于研究报告。

风险指标：
{risk_text}

质量警告：
{warnings_text}

要求：
1. 分析主要风险来源
2. 说明指标的局限性
3. 提示过拟合、样本偏差等风险
4. 强调历史表现不代表未来
5. 约 150-250 字
"""


def _get_limitation_prompt(context: dict) -> str:
    """Generate limitation section prompt."""
    module = context.get("module", "analysis")
    assumptions = context.get("assumptions", [])

    assumptions_text = "\n".join([f"- {a}" for a in assumptions])

    return f"""请为以下{module}分析撰写一段"研究局限"段落，用于研究报告。

分析假设：
{assumptions_text}

要求：
1. 列出主要假设和局限
2. 说明数据质量和覆盖范围问题
3. 提示模型风险
4. 建议进一步验证方向
5. 约 150-200 字
"""


def _get_conclusion_prompt(context: dict) -> str:
    """Generate conclusion section prompt."""
    module = context.get("module", "analysis")
    summary = context.get("summary", "")
    key_findings = context.get("key_findings", [])

    findings_text = "\n".join([f"- {f}" for f in key_findings])

    return f"""请为以下{module}分析撰写一段"结论"段落，用于研究报告。

分析摘要：{summary}

关键发现：
{findings_text}

要求：
1. 总结核心结论
2. 强调研究价值和适用场景
3. 提示进一步研究方向
4. 以风险声明结尾
5. 约 150-250 字
"""


def get_research_memo_prompt(topic: str, context: dict) -> str:
    """Get prompt for generating a research memo.

    Args:
        topic: Memo topic.
        context: Context data including run results.

    Returns:
        Prompt string for memo generation.
    """
    context_text = ""
    for key, value in context.items():
        if isinstance(value, dict):
            context_text += f"\n### {key}\n"
            for k, v in value.items():
                context_text += f"- {k}: {v}\n"
        elif isinstance(value, list):
            context_text += f"\n### {key}\n"
            for item in value[:5]:  # Limit to 5 items
                context_text += f"- {item}\n"

    return f"""请撰写一份关于"{topic}"的研究备忘录。

相关分析结果：
{context_text}

要求：
1. 包含标题、摘要、详细分析、风险提示、结论
2. 使用专业的研究语气
3. 结构清晰，逻辑连贯
4. 不包含投资建议
5. 以风险声明结尾
6. 总长度约 500-800 字

请使用 Markdown 格式输出。
"""
