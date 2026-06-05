"""Data sources API"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from typing import Optional
from datetime import date

from ..providers import CSVProvider, TushareProvider, AKShareProvider
from ..core.config import settings

router = APIRouter(prefix="/api/data", tags=["data"])

# Initialize providers
csv_provider = CSVProvider()
tushare_provider = TushareProvider()
akshare_provider = AKShareProvider()


@router.get("/sources")
async def list_data_sources():
    """List available data sources"""
    sources = [
        {
            "name": "csv",
            "type": "file",
            "available": True,
            "description": "CSV file upload and local files"
        },
        {
            "name": "tushare",
            "type": "api",
            "available": tushare_provider.is_available(),
            "description": "Tushare financial data API"
        },
        {
            "name": "akshare",
            "type": "api",
            "available": akshare_provider.is_available(),
            "description": "AKShare free financial data API"
        }
    ]
    return {"sources": sources}


@router.get("/search")
async def search_symbols(
    query: str = Query(..., min_length=1, description="Search query"),
    source: Optional[str] = Query(None, description="Data source filter")
):
    """Search for symbols across data sources"""
    results = []

    if source is None or source == "csv":
        results.extend(csv_provider.search_symbol(query))

    if source is None or source == "tushare":
        results.extend(tushare_provider.search_symbol(query))

    if source is None or source == "akshare":
        results.extend(akshare_provider.search_symbol(query))

    return {"query": query, "results": results}


@router.get("/ohlcv/{symbol}")
async def get_ohlcv(
    symbol: str,
    start_date: date = Query(..., description="Start date"),
    end_date: date = Query(..., description="End date"),
    source: str = Query("csv", description="Data source (csv, tushare, akshare)")
):
    """Get OHLCV data for a symbol"""
    try:
        if source == "csv":
            df = csv_provider.get_ohlcv(symbol, start_date, end_date)
        elif source == "tushare":
            df = tushare_provider.get_ohlcv(symbol, start_date, end_date)
        elif source == "akshare":
            df = akshare_provider.get_ohlcv(symbol, start_date, end_date)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown source: {source}")

        return {
            "symbol": symbol,
            "source": source,
            "data": df.to_dict(orient="records"),
            "count": len(df)
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    """Upload a CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    content = await file.read()
    result = csv_provider.upload_csv(content, file.filename)

    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])

    return result


@router.get("/quality/{symbol}")
async def get_data_quality(symbol: str):
    """Check data quality for a symbol"""
    result = csv_provider.get_data_quality(symbol)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/samples")
async def list_sample_data():
    """List available sample data files"""
    from pathlib import Path

    sample_dir = Path(settings.SAMPLE_DATA_DIR)
    samples = []

    if sample_dir.exists():
        for f in sample_dir.glob("*.csv"):
            samples.append({
                "symbol": f.stem,
                "filename": f.name,
                "size": f.stat().st_size,
                "path": str(f)
            })

    return {"samples": samples}
