# Developer Guide

## 概述

本指南面向开发者，介绍 FinResearchOS 的项目结构、代码规范和扩展方法。

---

## 项目结构

```
FinResearchOS/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/             # API 路由 (15 个)
│   │   ├── core/            # 配置、数据库
│   │   ├── middleware/      # 中间件
│   │   ├── providers/       # 数据提供者
│   │   ├── schemas/         # Pydantic 模型
│   │   ├── services/        # 业务逻辑
│   │   └── main.py          # FastAPI 入口
│   ├── data/                # 数据文件
│   ├── tests/               # 测试文件 (66 个)
│   └── requirements.txt
├── frontend/                # Next.js 前端
│   ├── src/
│   │   ├── app/             # 页面 (19 个)
│   │   ├── components/      # 组件
│   │   └── lib/             # 工具库
│   └── package.json
├── scripts/                 # 工具脚本
├── docs/                    # 文档
└── docker-compose.yml
```

---

## 后端架构

### 4 层架构

```
API Layer (app/api/)
  → Service Layer (app/services/)
    → Provider Layer (app/providers/)
      → Data Layer (DuckDB, CSV, JSON)
```

### API 路由

所有路由在 `app/api/` 目录下，注册在 `app/main.py`：

```python
from .api import health, data_sources, analysis, factors, events, macro, portfolio, backtest, ai, workspace, automation, ops, governance, portal

app.include_router(health.router)
# ... 其他路由
```

### 服务层

服务按功能组织在 `app/services/` 目录：

- `analytics/` - 分析引擎（FactorLab, EventLab, MacroLab, PortfolioLab, BacktestLab）
- `ai/` - AI 服务（providers, tools, RAG, prompts）
- `automation/` - 自动化服务（scheduler, jobs, workflow）
- `workspace/` - 工作台服务（projects, notes, tasks）
- `ops/` - 运维服务（health, metrics, audit）
- `governance/` - 治理服务（users, permissions）
- `portal/` - 门户服务（dashboard, search）

### Schema 定义

所有 Pydantic 模型在 `app/schemas/` 目录：

```python
from pydantic import BaseModel, Field
from enum import Enum

class MyRequest(BaseModel):
    name: str
    value: float = 0.0

class MyResponse(BaseModel):
    status: str
    data: dict
```

---

## 添加新模块

### 1. 创建 Schema

在 `app/schemas/mymodule.py`：

```python
from pydantic import BaseModel

class MyModuleRequest(BaseModel):
    param1: str
    param2: int = 10

class MyModuleResponse(BaseModel):
    run_id: str
    status: str
    summary: dict
```

### 2. 创建服务

在 `app/services/mymodule/` 目录创建服务类：

```python
class MyModuleService:
    def run(self, request: dict) -> dict:
        # 业务逻辑
        return {"run_id": "...", "status": "success", "summary": {}}
```

### 3. 创建 API 路由

在 `app/api/mymodule.py`：

```python
from fastapi import APIRouter
router = APIRouter(prefix="/api/v1/mymodule", tags=["mymodule"])

@router.post("/run")
async def run_analysis(request: MyModuleRequest):
    result = service.run(request.model_dump())
    return result
```

### 4. 注册路由

在 `app/main.py` 添加：

```python
from .api import mymodule
app.include_router(mymodule.router)
```

### 5. 创建测试

在 `tests/test_mymodule.py`：

```python
class TestMyModule:
    def test_run(self):
        result = service.run({"param1": "test"})
        assert result["status"] == "success"
```

### 6. 生成样本数据

在 `scripts/generate_mymodule_sample_data.py` 创建数据生成脚本。

---

## 测试规范

### 测试结构

```python
class TestFeatureName:
    def setup_method(self):
        """每个测试方法前执行"""
        self.service = MyService()

    def test_specific_behavior(self):
        """测试具体行为"""
        result = self.service.do_something()
        assert result["status"] == "success"
```

### 运行测试

```bash
# 运行所有测试
cd backend && python3 -m pytest tests/ -v

# 运行单个文件
python3 -m pytest tests/test_backtest_engine.py -v

# 运行单个测试
python3 -m pytest tests/test_backtest_engine.py::TestBacktestEngine::test_run_basic -v
```

### 测试数据

使用 `np.random.seed(42)` 确保可重现性：

```python
import numpy as np

def setup_method(self):
    np.random.seed(42)
    self.data = np.random.normal(0, 1, 100)
```

---

## 前端开发

### 页面结构

页面在 `frontend/src/app/` 目录，使用 Next.js App Router：

```tsx
'use client'

import { useState, useEffect } from 'react'

export default function MyPage() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetch(`${API_BASE}/api/v1/mymodule/data`)
      .then(res => res.json())
      .then(setData)
  }, [])

  return <div>{/* 页面内容 */}</div>
}
```

### 添加新页面

1. 创建 `frontend/src/app/myroute/page.tsx`
2. 在 `Navigation.tsx` 添加导航链接

---

## 环境变量

在 `backend/app/core/config.py` 配置：

```python
class Settings(BaseSettings):
    DATABASE_URL: str = "duckdb:///./data/finresearch.db"
    CORS_ORIGINS: list = ["http://localhost:3000"]
    # 添加新变量
    MY_CUSTOM_VAR: str = "default_value"
```

---

## 代码规范

### Python

- 使用 type hints
- 使用 Pydantic 模型验证数据
- 编写 docstring
- 遵循 PEP 8

### TypeScript

- 使用 TypeScript 严格模式
- 使用 Tailwind CSS
- 组件使用函数式写法

---

## 部署

### Docker

```bash
docker compose up --build
```

### 本地开发

```bash
# 后端
cd backend && uvicorn app.main:app --reload

# 前端
cd frontend && npm run dev
```

---

## 常见问题

### Q: 如何调试 API？

A: 访问 http://localhost:8000/docs 查看 Swagger UI

### Q: 如何添加新的 AI 工具？

A: 在 `app/services/ai/tools/` 创建工具类，注册到 `registry.py`

### Q: 如何添加新的自动化任务？

A: 在 `app/services/automation/jobs/` 创建任务类
