"""FactorLab API endpoints"""
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from typing import Optional
import pandas as pd
from pathlib import Path

from ..schemas.factors import (
    FactorAnalysisRequest,
    FactorAnalysisResponse,
    FactorInfo,
    AnalysisSummary,
    ICSummaryItem,
    GroupBacktestItem,
    GroupReturnItem,
    LongShortStats,
    UniverseUploadResponse,
)
from ..services.analytics import (
    FACTOR_REGISTRY,
    get_factor_list,
    FactorEngine,
    FactorCleaner,
    FactorCleaningConfig,
    ICAnalyzer,
    GroupBacktester,
    ForwardReturnCalculator,
)
from ..services.analytics.factor_cleaning import WinsorizeConfig, NeutralizeConfig
from ..core.config import settings

router = APIRouter(prefix="/api/v1/factors", tags=["factors"])

# Initialize services
factor_engine = FactorEngine()
factor_cleaner = FactorCleaner()
ic_analyzer = ICAnalyzer()
forward_return_calc = ForwardReturnCalculator()

# In-memory storage for run results (would be database in production)
factor_runs: dict[str, dict] = {}


def _load_ohlcv_data(
    data_source: str,
    symbols: list[str],
    start_date,
    end_date,
) -> tuple[pd.DataFrame, list[dict]]:
    """Load OHLCV data from specified source"""
    skipped = []
    all_data = []

    if data_source == "sample":
        # Load from sample file
        sample_path = Path(settings.SAMPLE_DATA_DIR) / "factorlab_sample_ohlcv.csv"
        if not sample_path.exists():
            raise HTTPException(status_code=404, detail="Sample data file not found")

        df = pd.read_csv(sample_path)
        df["date"] = pd.to_datetime(df["date"])

        # Filter by date range
        mask = (df["date"] >= pd.Timestamp(start_date)) & (df["date"] <= pd.Timestamp(end_date))
        df = df[mask]

        # Filter by symbols if provided
        if symbols:
            available_symbols = set(df["symbol"].unique())
            for sym in symbols:
                if sym not in available_symbols:
                    skipped.append({"symbol": sym, "reason": "not found in sample data"})
            df = df[df["symbol"].isin(symbols)]

        all_data.append(df)

    elif data_source == "csv":
        # Load from CSV files for each symbol
        from ..providers import CSVProvider
        csv_provider = CSVProvider()

        for symbol in symbols:
            try:
                df = csv_provider.get_ohlcv(symbol, start_date, end_date)
                df["symbol"] = symbol
                all_data.append(df)
            except Exception as e:
                skipped.append({"symbol": symbol, "reason": str(e)})

    elif data_source in ["tushare", "akshare"]:
        # Load from API providers
        if data_source == "tushare":
            from ..providers import TushareProvider
            provider = TushareProvider()
        else:
            from ..providers import AKShareProvider
            provider = AKShareProvider()

        if not provider.is_available():
            raise HTTPException(
                status_code=400,
                detail=f"Data source {data_source} is not available"
            )

        for symbol in symbols:
            try:
                df = provider.get_ohlcv(symbol, start_date, end_date)
                df["symbol"] = symbol
                all_data.append(df)
            except Exception as e:
                skipped.append({"symbol": symbol, "reason": str(e)})
    else:
        raise HTTPException(status_code=400, detail=f"Unknown data source: {data_source}")

    if not all_data:
        raise HTTPException(status_code=400, detail="No data loaded for any symbol")

    combined = pd.concat(all_data, ignore_index=True)
    return combined, skipped


@router.get("/list")
async def list_factors():
    """List all available factors"""
    factors = get_factor_list()
    return {"factors": factors}


@router.get("/definitions/{factor_name}")
async def get_factor_definition(factor_name: str):
    """Get definition of a specific factor"""
    if factor_name not in FACTOR_REGISTRY:
        raise HTTPException(status_code=404, detail=f"Factor {factor_name} not found")

    factor = FACTOR_REGISTRY[factor_name]
    return {
        "name": factor.name,
        "display_name": factor.display_name,
        "category": factor.category,
        "description": factor.description,
        "formula": factor.formula,
        "required_fields": factor.required_fields,
        "default_direction": factor.default_direction,
        "window": factor.window,
    }


@router.post("/universe/upload")
async def upload_universe(file: UploadFile = File(...)):
    """Upload a universe CSV file"""
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    try:
        content = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(content))

        if "symbol" not in df.columns:
            raise HTTPException(status_code=400, detail="CSV must contain 'symbol' column")

        symbols = df["symbol"].tolist()

        # Save to uploads directory
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        save_path = upload_dir / f"universe_{file.filename}"
        with open(save_path, "wb") as f:
            f.write(content)

        return UniverseUploadResponse(
            success=True,
            n_symbols=len(symbols),
            symbols=symbols,
            message=f"Universe uploaded with {len(symbols)} symbols"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def run_factor_analysis(request: FactorAnalysisRequest):
    """Run factor analysis"""
    run_id = f"factor_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

    try:
        # Load data
        symbols = request.universe or []
        ohlcv, skipped = _load_ohlcv_data(
            request.data_source,
            symbols,
            request.start_date,
            request.end_date,
        )

        if ohlcv.empty:
            raise HTTPException(status_code=400, detail="No data available for analysis")

        # Track unique symbols
        unique_symbols = ohlcv["symbol"].unique()
        n_symbols_used = len(unique_symbols)
        n_dates = ohlcv["date"].nunique()

        # Compute factors
        factor_df = factor_engine.compute_factors(ohlcv, request.factors)

        # Clean factors - convert Pydantic models to dataclasses
        winsorize_config = WinsorizeConfig(
            enabled=request.cleaning.winsorize.enabled,
            method=request.cleaning.winsorize.method,
            lower=request.cleaning.winsorize.lower,
            upper=request.cleaning.winsorize.upper,
            mad_n=request.cleaning.winsorize.mad_n,
        )
        neutralize_config = NeutralizeConfig(
            enabled=request.cleaning.neutralize.enabled,
            by_industry=request.cleaning.neutralize.by_industry,
            by_market_cap=request.cleaning.neutralize.by_market_cap,
        )
        cleaning_config = FactorCleaningConfig(
            missing=request.cleaning.missing,
            winsorize=winsorize_config,
            standardize=request.cleaning.standardize,
            neutralize=neutralize_config,
        )
        factor_df = factor_cleaner.clean(factor_df, cleaning_config)

        # Compute forward returns
        forward_returns = forward_return_calc.compute(ohlcv, request.horizons)

        # IC Analysis
        ic_result = ic_analyzer.analyze(factor_df, forward_returns, request.horizons)

        # Group Backtest
        group_backtest_results = []
        long_short_nav_data = []

        if request.group_backtest.enabled:
            backtester = GroupBacktester(
                n_groups=request.group_backtest.n_groups,
                rebalance=request.group_backtest.rebalance,
                long_short=request.group_backtest.long_short,
            )

            for factor_name in request.factors:
                for horizon in request.horizons:
                    try:
                        bt_result = backtester.run(
                            factor_df, forward_returns, factor_name, horizon
                        )
                        group_backtest_results.append(bt_result)

                        # Collect long-short NAV
                        if bt_result.long_short and not bt_result.long_short.nav_series.empty:
                            for _, row in bt_result.long_short.nav_series.iterrows():
                                long_short_nav_data.append({
                                    "date": str(row["date"]),
                                    "factor": factor_name,
                                    "horizon": f"{horizon}d",
                                    "nav": float(row["nav"]),
                                })
                    except Exception as e:
                        # Skip this factor-horizon combination
                        pass

        # Compute factor distribution statistics
        factor_distribution = []
        for factor_name in request.factors:
            fdata = factor_df[factor_df["factor_name"] == factor_name]["factor_value"]
            if not fdata.empty:
                factor_distribution.append({
                    "factor_name": factor_name,
                    "mean": float(fdata.mean()),
                    "std": float(fdata.std()),
                    "min": float(fdata.min()),
                    "max": float(fdata.max()),
                    "median": float(fdata.median()),
                    "skew": float(fdata.skew()),
                    "kurtosis": float(fdata.kurtosis()),
                    "n_valid": int(fdata.notna().sum()),
                    "n_missing": int(fdata.isna().sum()),
                })

        # Prepare IC series data
        ic_series_data = []
        rank_ic_series_data = []
        if not ic_result.ic_series.empty:
            for _, row in ic_result.ic_series.iterrows():
                ic_series_data.append({
                    "date": str(row["date"]),
                    "factor": row["factor_name"],
                    "horizon": row["horizon"],
                    "ic": float(row["ic"]) if pd.notna(row["ic"]) else None,
                })
                rank_ic_series_data.append({
                    "date": str(row["date"]),
                    "factor": row["factor_name"],
                    "horizon": row["horizon"],
                    "rank_ic": float(row["rank_ic"]) if pd.notna(row["rank_ic"]) else None,
                })

        # Prepare IC summary
        ic_summary = [
            ICSummaryItem(**s.to_dict())
            for s in ic_result.summaries
        ]

        # Prepare group backtest summary
        group_bt_summary = []
        for bt in group_backtest_results:
            group_bt_summary.append(GroupBacktestItem(
                factor_name=bt.factor_name,
                horizon=bt.horizon,
                n_groups=bt.n_groups,
                rebalance=bt.rebalance,
                group_returns=[
                    GroupReturnItem(**g.to_dict())
                    for g in bt.group_returns
                ],
                long_short=LongShortStats(**bt.long_short.to_dict()) if bt.long_short else None,
                warnings=bt.warnings,
            ))

        # Quality warnings
        quality_warnings = ic_result.warnings.copy()
        for bt in group_backtest_results:
            quality_warnings.extend(bt.warnings)

        # Summary
        summary = AnalysisSummary(
            start_date=str(request.start_date),
            end_date=str(request.end_date),
            n_symbols_requested=len(symbols) if symbols else n_symbols_used,
            n_symbols_used=n_symbols_used,
            n_dates=n_dates,
            n_factors=len(request.factors),
            horizons=request.horizons,
            skipped_symbols=skipped,
        )

        # Store result
        result_data = {
            "run_id": run_id,
            "status": "success",
            "summary": summary.model_dump(),
            "ic_summary": [s.model_dump() for s in ic_summary],
            "ic_series": ic_series_data,
            "rank_ic_series": rank_ic_series_data,
            "group_backtest": [g.model_dump() for g in group_bt_summary],
            "long_short_nav": long_short_nav_data,
            "factor_distribution": factor_distribution,
            "quality_warnings": quality_warnings,
        }
        factor_runs[run_id] = result_data

        return result_data

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/runs/{run_id}")
async def get_run_result(run_id: str):
    """Get result of a factor analysis run"""
    if run_id not in factor_runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    return factor_runs[run_id]


@router.get("/runs")
async def list_runs():
    """List all factor analysis runs"""
    return {
        "runs": [
            {
                "run_id": run_id,
                "status": data.get("status"),
                "start_date": data.get("summary", {}).get("start_date"),
                "end_date": data.get("summary", {}).get("end_date"),
            }
            for run_id, data in factor_runs.items()
        ]
    }


@router.post("/sample/universe")
async def get_sample_universe():
    """Get sample universe data"""
    sample_path = Path(settings.SAMPLE_DATA_DIR) / "factorlab_sample_universe.csv"
    if not sample_path.exists():
        raise HTTPException(status_code=404, detail="Sample universe file not found")

    df = pd.read_csv(sample_path)
    return {
        "symbols": df["symbol"].tolist(),
        "universe": df.to_dict(orient="records"),
    }
