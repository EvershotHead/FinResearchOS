"""BacktestLab API endpoints."""
import uuid
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional
from pathlib import Path

from ..schemas.backtest import (
    BacktestRequest,
    BacktestResponse,
    StrategyInfo,
    UploadResponse,
)
from ..services.analytics.backtest_engine import BacktestEngine
from ..services.analytics.backtest_strategies import StrategyFactory
from ..core.config import settings

router = APIRouter(prefix="/api/v1/backtest", tags=["backtest"])

# Initialize engine
backtest_engine = BacktestEngine()

# In-memory storage
backtest_runs: dict[str, dict] = {}
backtest_uploads: dict[str, dict] = {}


@router.get("/strategies")
async def list_strategies():
    """List available backtest strategies."""
    strategy_defs = [
        {
            "strategy_type": "buy_and_hold",
            "display_name": "买入持有策略",
            "description": "按照初始权重持有资产，可选择定期再平衡。",
            "required_inputs": ["prices"],
            "parameters": [
                {"name": "weights", "type": "dict", "description": "资产权重字典"},
                {"name": "rebalance_method", "type": "str", "description": "再平衡方式"},
            ],
        },
        {
            "strategy_type": "moving_average_timing",
            "display_name": "均线择时策略",
            "description": "当资产价格高于均线时持有，否则转为安全资产。",
            "required_inputs": ["prices"],
            "parameters": [
                {"name": "ma_window", "type": "int", "description": "均线窗口"},
                {"name": "safe_asset", "type": "str", "description": "安全资产代码"},
            ],
        },
        {
            "strategy_type": "momentum_rotation",
            "display_name": "动量轮动策略",
            "description": "根据过去收益率选择排名靠前的资产进行配置。",
            "required_inputs": ["prices"],
            "parameters": [
                {"name": "lookback", "type": "int", "description": "动量回看期"},
                {"name": "top_n", "type": "int", "description": "选择资产数量"},
                {"name": "weighting_method", "type": "str", "description": "权重方法"},
                {"name": "safe_asset", "type": "str", "description": "安全资产代码"},
            ],
        },
        {
            "strategy_type": "factor_long_only",
            "display_name": "因子多头策略",
            "description": "基于因子得分选择排名靠前的资产做多。",
            "required_inputs": ["prices"],
            "parameters": [
                {"name": "top_quantile", "type": "float", "description": "选择分位数"},
                {"name": "max_positions", "type": "int", "description": "最大持仓数"},
            ],
        },
        {
            "strategy_type": "macro_rotation",
            "display_name": "宏观轮动策略",
            "description": "根据宏观信号调整资产配置权重。",
            "required_inputs": ["prices", "macro_signals"],
            "parameters": [
                {"name": "base_weights", "type": "dict", "description": "基准资产权重"},
            ],
        },
        {
            "strategy_type": "event_driven",
            "display_name": "事件驱动策略",
            "description": "基于事件信号进行交易（预留接口）。",
            "required_inputs": ["prices", "event_signals"],
            "parameters": [],
        },
    ]
    return {"strategies": strategy_defs}


@router.get("/sample")
async def get_sample_data_summary():
    """Get sample data summary."""
    sample_dir = Path(settings.SAMPLE_DATA_DIR)
    result = {"prices": None, "benchmark": None, "signals": [], "factor_signals": [], "macro_signals": []}

    # Prices
    prices_path = sample_dir / "backtestlab_sample_prices.csv"
    if prices_path.exists():
        df = pd.read_csv(prices_path)
        df["date"] = pd.to_datetime(df["date"])
        result["prices"] = {
            "n_rows": len(df),
            "n_assets": df["symbol"].nunique(),
            "symbols": sorted(df["symbol"].unique().tolist()),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }

    # Benchmark
    bench_path = sample_dir / "backtestlab_sample_benchmark.csv"
    if bench_path.exists():
        df = pd.read_csv(bench_path)
        df["date"] = pd.to_datetime(df["date"])
        result["benchmark"] = {
            "n_rows": len(df),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }

    # Signals
    sig_path = sample_dir / "backtestlab_sample_signals.csv"
    if sig_path.exists():
        df = pd.read_csv(sig_path)
        result["signals"] = [{"n_rows": len(df), "n_symbols": df["symbol"].nunique()}]

    return result


@router.post("/upload-prices")
async def upload_prices(file: UploadFile = File(...)):
    """Upload price data CSV."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        required_cols = ["symbol", "date", "close"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

        upload_id = f"backtest_price_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        df.to_csv(save_path, index=False)

        df["date"] = pd.to_datetime(df["date"])
        backtest_uploads[upload_id] = {
            "filename": file.filename,
            "n_rows": len(df),
            "n_assets": df["symbol"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
            "path": str(save_path),
        }

        return UploadResponse(
            upload_id=upload_id,
            status="success",
            n_rows=len(df),
            n_assets=df["symbol"].nunique(),
            start_date=str(df["date"].min().date()),
            end_date=str(df["date"].max().date()),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload-signals")
async def upload_signals(file: UploadFile = File(...)):
    """Upload signal data CSV."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        required_cols = ["date", "symbol", "signal"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

        upload_id = f"backtest_signal_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        df.to_csv(save_path, index=False)

        df["date"] = pd.to_datetime(df["date"])
        backtest_uploads[upload_id] = {
            "filename": file.filename,
            "n_rows": len(df),
            "n_symbols": df["symbol"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
            "path": str(save_path),
        }

        return {
            "upload_id": upload_id,
            "status": "success",
            "n_rows": len(df),
            "n_symbols": df["symbol"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/run")
async def run_backtest(request: BacktestRequest):
    """Run a backtest."""
    try:
        request_dict = request.model_dump()
        request_dict["start_date"] = str(request.start_date)
        request_dict["end_date"] = str(request.end_date)

        # Convert enums to strings
        request_dict["strategy_type"] = request.strategy_type.value
        request_dict["signal_source"] = request.signal_source.value
        request_dict["frequency"] = request.frequency.value
        request_dict["rebalance_frequency"] = request.rebalance_frequency.value

        result = backtest_engine.run(request_dict)
        backtest_runs[result["run_id"]] = result

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs/{run_id}")
async def get_run_result(run_id: str):
    """Get backtest run result."""
    if run_id not in backtest_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return backtest_runs[run_id]


@router.get("/runs")
async def list_runs():
    """List all backtest runs."""
    return {
        "runs": [
            {
                "run_id": run_id,
                "status": data.get("status"),
                "strategy_type": data.get("summary", {}).get("strategy_type"),
                "total_return": data.get("summary", {}).get("total_return"),
            }
            for run_id, data in backtest_runs.items()
        ]
    }


@router.post("/runs/{run_id}/report")
async def generate_report(run_id: str, format: str = "markdown"):
    """Generate backtest report."""
    if run_id not in backtest_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")

    result = backtest_runs[run_id]
    report_content = backtest_engine.generate_report(result)

    report_dir = Path(settings.REPORT_OUTPUT_DIR)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / f"backtest_report_{run_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    return {
        "report_id": f"report_{run_id}",
        "title": f"Backtest Report - {run_id}",
        "format": format,
        "content": report_content,
        "file_path": str(report_path),
        "created_at": datetime.now().isoformat(),
    }
