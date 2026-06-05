# AICopilot 智能金融研究助手

## 概述

AICopilot 是 FinResearchOS 的智能金融研究助手，能够理解系统内数据、调用分析模块、解释图表结果、生成报告段落、诊断策略表现，辅助研究决策。

## 架构

```
用户消息
→ IntentRouter (意图识别)
→ Tool Selection (工具选择)
→ Tool Execution (工具执行)
→ RAG Retrieval (知识库检索)
→ LLM Provider (模型调用)
→ Safety Filter (安全过滤)
→ Response (响应)
```

## 核心组件

### 1. AI Providers

支持 4 种 LLM Provider：

| Provider | 说明 | 需要 API Key |
|----------|------|--------------|
| MockProvider | 内置模拟器，无需外部 API | 否 |
| OpenAICompatibleProvider | OpenAI 兼容 API | 是 |
| ClaudeCompatibleProvider | Claude 兼容 API | 是 |
| LocalCompatibleProvider | 本地 LLM 服务 | 否 |

**环境变量配置：**

```bash
# OpenAI Compatible
OPENAI_COMPATIBLE_API_KEY=your_key
OPENAI_COMPATIBLE_BASE_URL=https://api.openai.com/v1
OPENAI_COMPATIBLE_MODEL=gpt-4

# Claude Compatible
CLAUDE_API_KEY=your_key
CLAUDE_BASE_URL=https://api.anthropic.com
CLAUDE_MODEL=claude-3-sonnet-20240229

# Local LLM
LOCAL_LLM_BASE_URL=http://localhost:11434/v1
LOCAL_LLM_MODEL=llama2
LOCAL_LLM_API_KEY=optional
```

### 2. AI Tools

系统提供 10 个内置工具：

| 工具 | 说明 |
|------|------|
| data_summary | 查询数据源和样本数据 |
| asset_analysis | 读取 Asset Terminal 结果 |
| factor_result | 读取 FactorLab 结果 |
| event_study_result | 读取 EventLab 结果 |
| macro_result | 读取 MacroLab 结果 |
| portfolio_result | 读取 PortfolioLab 结果 |
| backtest_result | 读取 BacktestLab 结果 |
| report_generation | 生成报告段落 |
| methodology_lookup | 查询方法论文档 |
| sql_readonly | 执行只读 SQL 查询 |

### 3. RAG 知识库

基于项目文档的检索增强生成系统：

- 自动索引 `docs/` 目录下的文档
- 支持 Markdown、TXT、CSV、PDF 格式
- 使用 TF-IDF 嵌入和关键词匹配
- 支持用户上传文档扩展知识库

### 4. Intent Router

基于规则的意图分类器，支持 12 种意图：

- general_chat
- methodology_question
- asset_analysis_question
- factor_question
- event_question
- macro_question
- portfolio_question
- backtest_question
- report_generation
- data_summary
- cross_module_diagnosis
- unknown

### 5. Conversation Store

JSON 文件持久化的对话存储：

- 支持多轮对话
- 保存消息历史
- 记录工具调用
- 支持对话管理（创建、删除、重命名）

## 使用方法

### 基本对话

1. 访问 `/copilot` 页面
2. 默认使用 MockProvider（无需 API Key）
3. 输入问题即可开始对话

### 示例问题

```
解释最近一次回测结果
分析当前组合的主要风险
解释 momentum_20 因子的 ICIR
根据 MacroLab 结果生成宏观摘要
用 sample 数据跑一个动量轮动回测
生成一份组合风险备忘录
```

### 跨模块诊断

AICopilot 支持跨模块分析：

```
结合宏观状态，分析当前组合有什么风险
这个策略回测结果和组合风险有什么关系？
FactorLab 的因子结果能解释回测表现吗？
```

### 生成报告

支持生成各类报告段落：

```
帮我给这个回测结果写一段"风险与局限"
生成组合分析的方法论说明
为因子研究写一段结论
```

## API 端点

### Provider 管理

- `GET /api/v1/ai/providers` - 列出可用 Provider
- `POST /api/v1/ai/providers/test` - 测试 Provider 连接

### 对话管理

- `POST /api/v1/ai/conversations` - 创建对话
- `GET /api/v1/ai/conversations` - 列出对话
- `GET /api/v1/ai/conversations/{id}/messages` - 获取消息
- `DELETE /api/v1/ai/conversations/{id}` - 删除对话

### 聊天

- `POST /api/v1/ai/chat` - 发送消息

### 工具

- `GET /api/v1/ai/tools` - 列出可用工具
- `POST /api/v1/ai/tools/run` - 手动运行工具

### RAG

- `POST /api/v1/ai/rag/reindex` - 重建索引
- `POST /api/v1/ai/rag/search` - 搜索知识库
- `POST /api/v1/ai/documents/upload` - 上传文档

### 设置

- `GET /api/v1/ai/settings` - 获取设置
- `POST /api/v1/ai/settings` - 更新设置

### 报告

- `POST /api/v1/ai/research-memo` - 生成研究备忘录

## 安全机制

1. **禁用词过滤**：自动替换投资建议类表述
2. **API Key 保护**：不输出密钥信息
3. **SQL 只读**：只允许 SELECT 查询
4. **风险声明**：自动添加免责声明
5. **Prompt Injection 防护**：检测并阻止注入攻击

## 已知限制

1. MockProvider 为模板化回复，不调用外部模型
2. RAG 使用简单 TF-IDF 嵌入，精度有限
3. Intent Router 基于规则，复杂问题可能误分类
4. 工具调用依赖各模块已有运行结果
5. 不支持流式响应
