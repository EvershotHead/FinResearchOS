"""PortfolioLab API endpoints"""
import uuid
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional
from pathlib import Path

from ..schemas.portfolio import (
    PortfolioAnalysisRequest,
    PortfolioAnalysisResponse,
    PortfolioUploadResponse,
)
from ..services.analytics import PortfolioAnalysisEngine
from ..core.config import settings

router = APIRouter(prefix="/api/v1/portfolio", tags=["portfolio"])

# Initialize service
portfolio_engine = PortfolioAnalysisEngine()

# In-memory storage for run results and uploads
portfolio_runs: dict[str, dict] = {}
portfolio_uploads: dict[str, dict] = {}


@router.get("/sample")
async def get_sample_portfolio():
    """Get sample portfolio and related metadata."""
    sample_dir = Path(settings.SAMPLE_DATA_DIR)
    result = {"portfolio": None, "prices_summary": None, "scenarios": []}

    # Load sample portfolio
    portfolio_path = sample_dir / "portfoliolab_sample_portfolio.csv"
    if portfolio_path.exists():
        df = pd.read_csv(portfolio_path)
        result["portfolio"] = {
            "portfolio_name": "样例多资产组合",
            "n_assets": len(df),
            "weight_sum": round(float(df["weight"].sum()), 4),
            "holdings": df.to_dict(orient="records"),
        }

    # Load prices summary
    prices_path = sample_dir / "portfoliolab_sample_prices.csv"
    if prices_path.exists():
        df = pd.read_csv(prices_path)
        df["date"] = pd.to_datetime(df["date"])
        result["prices_summary"] = {
            "n_rows": len(df),
            "n_assets": df["symbol"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }

    # Load scenarios
    scenarios_path = sample_dir / "portfoliolab_sample_scenarios.csv"
    if scenarios_path.exists():
        df = pd.read_csv(scenarios_path)
        seen = set()
        for _, row in df.iterrows():
            sid = row["scenario_id"]
            if sid not in seen:
                seen.add(sid)
                result["scenarios"].append({
                    "scenario_id": sid,
                    "scenario_name": row["scenario_name"],
                    "description": row.get("description", ""),
                })

    return result


@router.post("/upload")
async def upload_portfolio(file: UploadFile = File(...)):
    """Upload portfolio holdings CSV."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        required_cols = ["symbol", "weight"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

        upload_id = f"portfolio_upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        df.to_csv(save_path, index=False)

        portfolio_name = df["portfolio_name"].iloc[0] if "portfolio_name" in df.columns else None
        weight_sum = float(df["weight"].sum())
        normalized = abs(weight_sum - 1.0) < 0.01

        portfolio_uploads[upload_id] = {
            "filename": file.filename,
            "portfolio_name": portfolio_name,
            "n_assets": len(df),
            "weight_sum": weight_sum,
            "path": str(save_path),
        }

        return PortfolioUploadResponse(
            upload_id=upload_id,
            status="success",
            portfolio_name=portfolio_name,
            n_assets=len(df),
            weight_sum=weight_sum,
            normalized=normalized,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload-prices")
async def upload_prices(file: UploadFile = File(...)):
    """Upload asset prices CSV."""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        required_cols = ["symbol", "date", "close"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

        upload_id = f"price_upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        df.to_csv(save_path, index=False)

        df["date"] = pd.to_datetime(df["date"])
        portfolio_uploads[upload_id] = {
            "filename": file.filename,
            "n_rows": len(df),
            "n_assets": df["symbol"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
            "path": str(save_path),
        }

        return {
            "upload_id": upload_id,
            "status": "success",
            "n_rows": len(df),
            "n_assets": df["symbol"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def run_portfolio_analysis(request: PortfolioAnalysisRequest):
    """Run portfolio analysis."""
    try:
        request_dict = request.model_dump()
        request_dict["start_date"] = str(request.start_date)
        request_dict["end_date"] = str(request.end_date)

        result = portfolio_engine.run(request_dict)
        portfolio_runs[result["run_id"]] = result

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs/{run_id}")
async def get_run_result(run_id: str):
    """Get portfolio analysis run result."""
    if run_id not in portfolio_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return portfolio_runs[run_id]


@router.get("/runs")
async def list_runs():
    """List all portfolio analysis runs."""
    return {
        "runs": [
            {
                "run_id": run_id,
                "status": data.get("status"),
                "portfolio_name": data.get("summary", {}).get("portfolio_name"),
                "n_assets": data.get("summary", {}).get("n_assets"),
            }
            for run_id, data in portfolio_runs.items()
        ]
    }


@router.post("/runs/{run_id}/report")
async def generate_report(run_id: str, format: str = "markdown"):
    """Generate portfolio analysis report."""
    if run_id not in portfolio_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")

    result = portfolio_runs[run_id]
    report_content = portfolio_engine.generate_report(result)

    report_dir = Path(settings.REPORT_OUTPUT_DIR)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / f"portfolio_report_{run_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    return {
        "report_id": f"report_{run_id}",
        "title": f"Portfolio Analysis Report - {run_id}",
        "format": format,
        "content": report_content,
        "file_path": str(report_path),
        "created_at": datetime.now().isoformat(),
    }
