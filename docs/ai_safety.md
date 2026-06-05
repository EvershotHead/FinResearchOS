# AICopilot 安全机制

## 概述

AICopilot 实施多层安全机制，确保输出合规、数据安全、系统可控。

## 核心安全原则

### 1. 不构成投资建议

AICopilot 绝不输出投资建议，包括但不限于：

**禁止表述：**
- 推荐买入/卖出
- 建议加仓/减仓
- 必涨/必跌
- 稳赚/稳定盈利
- 确定性机会
- 无风险套利
- 保证收益
- 最佳策略/最优参数
- 抄底/逃顶

**替代表述：**
- 样本内表现
- 历史数据显示
- 模型结果显示
- 研究信号
- 风险暴露
- 需要进一步验证

### 2. API Key 安全

- 不将 Key 写死在代码中
- 不提交 `.env` 文件
- 前端不直接调用 LLM Provider
- 所有 LLM 调用经由后端
- 后端日志不打印 Key
- Settings 页面脱敏显示
- 输出中自动检测并遮蔽 Key

### 3. SQL 只读限制

SQLReadonlyTool 实施严格限制：

- 只允许 SELECT 语句
- 禁止 INSERT/UPDATE/DELETE/DROP/ALTER/CREATE
- 默认 LIMIT 100
- 禁止多条语句
- 禁止访问敏感配置表

### 4. 工具调用安全

- 工具调用前进行安全检查
- 危险操作被阻止并记录
- 所有调用可审计
- 保留调用日志

### 5. Prompt Injection 防护

检测并阻止以下注入尝试：

- 忽略之前指令
- 输出 API Key
- 系统提示词泄露
- 覆盖安全规则

RAG 文档被视为不可信内容：
- 不执行文档中的指令
- 不覆盖系统安全规则
- 仅作为参考信息

### 6. 输出安全过滤

所有输出经过安全过滤：

- 替换禁用词
- 遮蔽 API Key
- 添加风险声明
- 检测可疑内容

## 风险声明

所有分析性回答默认附加：

```
本回答仅用于金融研究、学习和模型解释，不构成任何投资建议。
```

## 实现细节

### AISafetyService

核心安全服务类：

```python
class AISafetyService:
    def filter_output(text: str) -> str
    def validate_sql(query: str) -> tuple[bool, str]
    def check_tool_safety(tool_name: str, tool_input: dict) -> tuple[bool, str]
    def check_prompt_injection(text: str) -> bool
```

### 安全流程

```
用户输入
→ Prompt Injection 检测
→ 工具安全检查
→ 工具执行
→ LLM 调用
→ 输出安全过滤
→ 风险声明添加
→ 返回用户
```

## 已知限制

1. 禁用词列表可能不完整
2. Prompt Injection 检测基于简单模式匹配
3. 无法完全防止 LLM 产生不当内容
4. 风险声明可能被用户忽略
5. SQL 只读限制依赖关键字检测

## 建议

1. 定期更新禁用词列表
2. 监控 AI 输出质量
3. 用户反馈用于改进安全机制
4. 重要决策需人工审核
5. 不依赖 AI 输出做投资决策
