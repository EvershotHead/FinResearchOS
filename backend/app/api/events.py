"""EventLab API endpoints"""
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File
from typing import Optional
import pandas as pd
from pathlib import Path

from ..schemas.events import (
    EventStudyRequest,
    EventStudyResponse,
    EventType,
    EventUploadResponse,
    EventSummary,
    EventInput,
)
from ..services.analytics import EventStudyEngine
from ..core.config import settings

router = APIRouter(prefix="/api/v1/events", tags=["events"])

# Initialize service
event_study_engine = EventStudyEngine()

# In-memory storage for run results and uploads
event_runs: dict[str, dict] = {}
event_uploads: dict[str, dict] = {}

# Predefined event types
EVENT_TYPES = [
    EventType(value="earnings", label="财报公告", description="上市公司定期报告或业绩公告"),
    EventType(value="buyback", label="回购公告", description="公司发布股份回购计划或进展"),
    EventType(value="penalty", label="监管处罚", description="监管机构对公司进行处罚"),
    EventType(value="policy", label="政策发布", description="相关政策法规发布"),
    EventType(value="dividend", label="分红公告", description="公司分红送转公告"),
    EventType(value="restructuring", label="并购重组", description="公司并购重组相关公告"),
]


@router.get("/types")
async def list_event_types():
    """List available event types"""
    return {"event_types": [t.model_dump() for t in EVENT_TYPES]}


@router.post("/upload")
async def upload_events(file: UploadFile = File(...)):
    """Upload events CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        # Validate required columns
        required_cols = ["symbol", "event_date"]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {missing}"
            )

        # Validate event dates
        warnings = []
        invalid_rows = []
        valid_rows = []

        for idx, row in df.iterrows():
            try:
                pd.to_datetime(row["event_date"])
                valid_rows.append(idx)
            except Exception:
                invalid_rows.append({
                    "row": idx + 2,  # 1-indexed + header
                    "reason": f"event_date '{row['event_date']}' is not parseable",
                })

        # Generate upload ID
        upload_id = f"event_upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        # Save valid events
        valid_df = df.loc[valid_rows]
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"{upload_id}.csv"
        valid_df.to_csv(save_path, index=False)

        # Store upload info
        event_uploads[upload_id] = {
            "filename": file.filename,
            "n_events": len(df),
            "n_valid": len(valid_rows),
            "n_invalid": len(invalid_rows),
            "path": str(save_path),
        }

        return EventUploadResponse(
            upload_id=upload_id,
            status="success",
            n_events=len(df),
            n_valid_events=len(valid_rows),
            n_invalid_events=len(invalid_rows),
            warnings=warnings,
            invalid_rows=invalid_rows,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/run-study")
async def run_event_study(request: EventStudyRequest):
    """Run event study analysis"""
    try:
        # Prepare request dict
        request_dict = request.model_dump()

        # Load events based on source
        if request.events_source == "upload" and request.upload_id:
            if request.upload_id not in event_uploads:
                raise HTTPException(status_code=404, detail=f"Upload {request.upload_id} not found")
            # Load from uploaded file
            upload_info = event_uploads[request.upload_id]
            request_dict["_events_path"] = upload_info["path"]

        # Run event study
        result = event_study_engine.run(request_dict)

        # Store result
        event_runs[result["run_id"]] = result

        return result

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs/{run_id}")
async def get_run_result(run_id: str):
    """Get event study run result"""
    if run_id not in event_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return event_runs[run_id]


@router.get("/runs")
async def list_runs():
    """List all event study runs"""
    return {
        "runs": [
            {
                "run_id": run_id,
                "status": data.get("status"),
                "model": data.get("summary", {}).get("model"),
                "n_events_used": data.get("summary", {}).get("n_events_used"),
            }
            for run_id, data in event_runs.items()
        ]
    }


@router.post("/runs/{run_id}/report")
async def generate_report(run_id: str, format: str = "markdown"):
    """Generate event study report"""
    if run_id not in event_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")

    result = event_runs[run_id]
    report_content = event_study_engine.generate_report(result)

    # Save report
    report_dir = Path(settings.REPORT_OUTPUT_DIR)
    report_dir.mkdir(parents=True, exist_ok=True)
    report_path = report_dir / f"event_study_{run_id}.md"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)

    return {
        "report_id": f"report_{run_id}",
        "title": f"Event Study Report - {run_id}",
        "format": format,
        "content": report_content,
        "file_path": str(report_path),
        "created_at": datetime.now().isoformat(),
    }


@router.get("/sample/events")
async def get_sample_events():
    """Get sample events data"""
    sample_path = Path(settings.SAMPLE_DATA_DIR) / "eventlab_sample_events.csv"
    if not sample_path.exists():
        raise HTTPException(status_code=404, detail="Sample events file not found")

    df = pd.read_csv(sample_path)
    return {
        "n_events": len(df),
        "events": df.head(20).to_dict(orient="records"),
    }
