"""Analysis API"""
from fastapi import APIRouter, HTTPException, Query
from datetime import date
from typing import Optional

from ..services import AssetAnalyzer, ReportGenerator
from ..providers import CSVProvider, TushareProvider, AKShareProvider

router = APIRouter(prefix="/api/analysis", tags=["analysis"])

# Initialize services
analyzer = AssetAnalyzer()
report_generator = ReportGenerator()
csv_provider = CSVProvider()
tushare_provider = TushareProvider()
akshare_provider = AKShareProvider()


@router.post("/asset")
async def analyze_asset(
    symbol: str = Query(..., description="Asset symbol"),
    start_date: date = Query(..., description="Start date"),
    end_date: date = Query(..., description="End date"),
    source: str = Query("csv", description="Data source"),
    risk_free_rate: Optional[float] = Query(None, description="Risk-free rate override")
):
    """Perform single asset analysis"""
    try:
        # Get data
        if source == "csv":
            df = csv_provider.get_ohlcv(symbol, start_date, end_date)
        elif source == "tushare":
            df = tushare_provider.get_ohlcv(symbol, start_date, end_date)
        elif source == "akshare":
            df = akshare_provider.get_ohlcv(symbol, start_date, end_date)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown source: {source}")

        # Perform analysis
        result = analyzer.analyze(df, symbol, risk_free_rate)

        return {
            "status": "success",
            "result": result.to_dict()
        }

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/report")
async def generate_report(
    symbol: str = Query(..., description="Asset symbol"),
    start_date: date = Query(..., description="Start date"),
    end_date: date = Query(..., description="End date"),
    source: str = Query("csv", description="Data source"),
    format: str = Query("markdown", description="Report format (markdown/html)"),
    risk_free_rate: Optional[float] = Query(None, description="Risk-free rate override")
):
    """Generate analysis report"""
    try:
        # Get data
        if source == "csv":
            df = csv_provider.get_ohlcv(symbol, start_date, end_date)
        elif source == "tushare":
            df = tushare_provider.get_ohlcv(symbol, start_date, end_date)
        elif source == "akshare":
            df = akshare_provider.get_ohlcv(symbol, start_date, end_date)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown source: {source}")

        # Perform analysis
        result = analyzer.analyze(df, symbol, risk_free_rate)

        # Generate report
        if format == "html":
            report_content = report_generator.generate_html(result)
            media_type = "text/html"
        else:
            report_content = report_generator.generate_markdown(result)
            media_type = "text/markdown"

        # Save report
        report_path = report_generator.save_report(result, format)

        return {
            "status": "success",
            "symbol": symbol,
            "format": format,
            "report": report_content,
            "file_path": report_path,
            "metrics": result.to_dict()
        }

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics")
async def get_available_metrics():
    """List available analysis metrics"""
    return {
        "metrics": [
            {
                "name": "total_return",
                "label": "Total Return",
                "description": "Cumulative return over the period",
                "type": "percentage"
            },
            {
                "name": "annualized_return",
                "label": "Annualized Return",
                "description": "Yearly rate of return",
                "type": "percentage"
            },
            {
                "name": "annualized_volatility",
                "label": "Annualized Volatility",
                "description": "Standard deviation of returns (annualized)",
                "type": "percentage"
            },
            {
                "name": "max_drawdown",
                "label": "Max Drawdown",
                "description": "Largest peak-to-trough decline",
                "type": "percentage"
            },
            {
                "name": "sharpe_ratio",
                "label": "Sharpe Ratio",
                "description": "Return per unit of total risk",
                "type": "ratio"
            },
            {
                "name": "sortino_ratio",
                "label": "Sortino Ratio",
                "description": "Return per unit of downside risk",
                "type": "ratio"
            },
            {
                "name": "calmar_ratio",
                "label": "Calmar Ratio",
                "description": "Return relative to max drawdown",
                "type": "ratio"
            },
            {
                "name": "var_95",
                "label": "VaR (95%)",
                "description": "Daily Value at Risk at 95% confidence",
                "type": "percentage"
            },
            {
                "name": "cvar_95",
                "label": "CVaR (95%)",
                "description": "Expected loss beyond VaR 95%",
                "type": "percentage"
            }
        ]
    }
