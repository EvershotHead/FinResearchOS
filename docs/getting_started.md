# Getting Started

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/FinResearchOS.git
cd FinResearchOS
```

### 2. 配置环境

```bash
cp .env.example .env
# 编辑 .env 配置（可选）
```

### 3. Docker 启动（推荐）

```bash
docker compose up --build
```

访问：
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### 4. 本地开发启动

#### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
npm run dev
```

### 5. 生成样本数据

```bash
python scripts/generate_all_sample_data.py
```

### 6. 运行 Demo

```bash
python scripts/run_demo_pipeline.py
```

或访问 http://localhost:3000/demo

## 常见问题

### Q: 后端启动失败？

A: 检查 Python 版本（需要 3.10+）和依赖是否安装完整。

### Q: 前端白屏？

A: 检查 `NEXT_PUBLIC_API_URL` 是否正确配置。

### Q: 没有数据？

A: 运行 `python scripts/generate_all_sample_data.py` 生成样本数据。

### Q: AICopilot 不可用？

A: 默认使用 MockProvider，无需 API Key。如需使用外部 LLM，请配置相应环境变量。

### Q: 如何配置 Tushare？

A: 在 `.env` 中设置 `TUSHARE_TOKEN=your_token`，从 https://tushare.pro/ 获取。
