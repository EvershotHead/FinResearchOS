"""MacroLab API endpoints"""
import uuid
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional
from pathlib import Path

from ..schemas.macro import (
    MacroAnalysisRequest,
    MacroAnalysisResponse,
    MacroUploadResponse,
    IndicatorMetadata,
)
from ..services.analytics import MacroAnalysisEngine
from ..core.config import settings

router = APIRouter(prefix="/api/v1/macro", tags=["macro"])

# Initialize service
macro_engine = MacroAnalysisEngine()

# In-memory storage for run results and uploads
macro_runs: dict[str, dict] = {}
macro_uploads: dict[str, dict] = {}


@router.get("/indicators")
async def list_indicators():
    """List available macro indicators"""
    sample_dir = Path(settings.SAMPLE_DATA_DIR)
    metadata_path = sample_dir / "macrolab_sample_indicator_metadata.csv"

    if not metadata_path.exists():
        return {"indicators": []}

    df = pd.read_csv(metadata_path)
    indicators = []
    for _, row in df.iterrows():
        indicators.append({
            "indicator_code": row["indicator_code"],
            "indicator_name": row.get("indicator_name", row["indicator_code"]),
            "category": row.get("category", "other"),
            "frequency": row.get("frequency", "monthly"),
            "unit": row.get("unit"),
            "direction": row.get("direction", "neutral"),
            "description": row.get("description"),
        })

    return {"indicators": indicators}


@router.post("/upload-indicators")
async def upload_indicators(file: UploadFile = File(...)):
    """Upload macro indicators CSV"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        # Validate required columns
        required_cols = ["indicator_code", "date", "value"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

        # Generate upload ID
        upload_id = f"macro_upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        # Save file
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        df.to_csv(save_path, index=False)

        # Store upload info
        df["date"] = pd.to_datetime(df["date"])
        macro_uploads[upload_id] = {
            "filename": file.filename,
            "n_rows": len(df),
            "n_indicators": df["indicator_code"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
            "path": str(save_path),
        }

        return MacroUploadResponse(
            upload_id=upload_id,
            status="success",
            n_rows=len(df),
            n_indicators=df["indicator_code"].nunique(),
            start_date=str(df["date"].min().date()),
            end_date=str(df["date"].max().date()),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload-assets")
async def upload_assets(file: UploadFile = File(...)):
    """Upload asset prices CSV"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        # Validate required columns
        required_cols = ["asset_code", "date", "close"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(status_code=400, detail=f"Missing required columns: {missing}")

        # Generate upload ID
        upload_id = f"asset_upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        # Save file
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        df.to_csv(save_path, index=False)

        # Store upload info
        df["date"] = pd.to_datetime(df["date"])
        macro_uploads[upload_id] = {
            "filename": file.filename,
            "n_rows": len(df),
            "n_assets": df["asset_code"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
            "path": str(save_path),
        }

        return {
            "upload_id": upload_id,
            "status": "success",
            "n_rows": len(df),
            "n_assets": df["asset_code"].nunique(),
            "start_date": str(df["date"].min().date()),
            "end_date": str(df["date"].max().date()),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def run_macro_analysis(request: MacroAnalysisRequest):
    """Run macro analysis"""
    try:
        request_dict = request.model_dump()

        # Convert dates to strings
        request_dict["start_date"] = str(request.start_date)
        request_dict["end_date"] = str(request.end_date)

        # Run analysis
        result = macro_engine.run(request_dict)

        # Store result
        macro_runs[result["run_id"]] = result

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs/{run_id}")
async def get_run_result(run_id: str):
    """Get macro analysis run result"""
    if run_id not in macro_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return macro_runs[run_id]


@router.get("/runs")
async def list_runs():
    """List all macro analysis runs"""
    return {
        "runs": [
            {
                "run_id": run_id,
                "status": data.get("status"),
                "current_regime": data.get("summary", {}).get("current_regime"),
                "n_indicators": data.get("summary", {}).get("n_indicators"),
            }
            for run_id, data in macro_runs.items()
        ]
    }


@router.post("/runs/{run_id}/report")
async def generate_report(run_id: str, format: str = "markdown"):
    """Generate macro analysis report"""
    if run_id not in macro_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")

    result = macro_runs[run_id]
    report_content = macro_engine.generate_report(result)

    # Save report
    report_dir = Path(settings.REPORT_OUTPUT_DIR)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / f"macro_report_{run_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    return {
        "report_id": f"report_{run_id}",
        "title": f"Macro Analysis Report - {run_id}",
        "format": format,
        "content": report_content,
        "file_path": str(report_path),
        "created_at": datetime.now().isoformat(),
    }
