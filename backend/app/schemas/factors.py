"""Schemas for FactorLab API"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date


class WinsorizeConfig(BaseModel):
    """Winsorization configuration"""
    enabled: bool = True
    method: Literal["quantile", "mad"] = "quantile"
    lower: float = Field(0.01, ge=0, le=0.5)
    upper: float = Field(0.99, ge=0.5, le=1)
    mad_n: float = Field(3.0, ge=0.1)


class NeutralizeConfig(BaseModel):
    """Neutralization configuration"""
    enabled: bool = False
    by_industry: bool = False
    by_market_cap: bool = False


class CleaningConfig(BaseModel):
    """Factor cleaning configuration"""
    missing: Literal["drop", "median", "mean"] = "drop"
    winsorize: WinsorizeConfig = Field(default_factory=WinsorizeConfig)
    standardize: Literal["zscore", "rank", "none"] = "zscore"
    neutralize: NeutralizeConfig = Field(default_factory=NeutralizeConfig)


class GroupBacktestConfig(BaseModel):
    """Group backtest configuration"""
    enabled: bool = True
    n_groups: int = Field(5, ge=2, le=10)
    rebalance: Literal["daily", "weekly", "monthly"] = "monthly"
    long_short: bool = True


class FactorAnalysisRequest(BaseModel):
    """Request for factor analysis"""
    universe: Optional[list[str]] = None  # List of symbols, or None for sample
    universe_file: Optional[str] = None  # Path to universe CSV
    start_date: date
    end_date: date
    data_source: Literal["csv", "tushare", "akshare", "sample"] = "sample"
    factors: list[str] = Field(..., min_length=1)
    horizons: list[int] = Field(default=[5, 10, 20], min_length=1)
    cleaning: CleaningConfig = Field(default_factory=CleaningConfig)
    group_backtest: GroupBacktestConfig = Field(default_factory=GroupBacktestConfig)


class FactorInfo(BaseModel):
    """Factor information"""
    name: str
    display_name: str
    category: str
    description: str
    formula: str
    required_fields: list[str]
    default_direction: str
    window: Optional[int] = None


class ICSummaryItem(BaseModel):
    """IC summary for a factor-horizon pair"""
    factor_name: str
    horizon: str
    ic_mean: float
    ic_std: float
    ic_ir: float
    ic_t_stat: float
    ic_positive_ratio: float
    ic_skew: float
    ic_kurtosis: float
    rank_ic_mean: float
    rank_ic_std: float
    rank_ic_ir: float
    rank_ic_t_stat: float
    rank_ic_positive_ratio: float
    n_dates: int
    n_observations: int


class GroupReturnItem(BaseModel):
    """Group return statistics"""
    group_id: int
    mean_return: float
    cumulative_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe: float
    max_drawdown: float
    win_rate: float


class LongShortStats(BaseModel):
    """Long-short portfolio statistics"""
    annualized_return: float
    annualized_volatility: float
    sharpe: float
    max_drawdown: float
    win_rate: float
    total_return: float


class GroupBacktestItem(BaseModel):
    """Group backtest result for a factor"""
    factor_name: str
    horizon: str
    n_groups: int
    rebalance: str
    group_returns: list[GroupReturnItem]
    long_short: Optional[LongShortStats] = None
    warnings: list[str] = []


class AnalysisSummary(BaseModel):
    """Summary of factor analysis run"""
    start_date: str
    end_date: str
    n_symbols_requested: int
    n_symbols_used: int
    n_dates: int
    n_factors: int
    horizons: list[int]
    skipped_symbols: list[dict] = []


class SkippedSymbol(BaseModel):
    """Information about a skipped symbol"""
    symbol: str
    reason: str


class FactorAnalysisResponse(BaseModel):
    """Response from factor analysis"""
    run_id: str
    status: str
    summary: AnalysisSummary
    ic_summary: list[ICSummaryItem]
    ic_series: list[dict]
    rank_ic_series: list[dict]
    group_backtest: list[GroupBacktestItem]
    long_short_nav: list[dict]
    factor_distribution: list[dict]
    quality_warnings: list[str]
    report_available: bool = True


class UniverseUploadResponse(BaseModel):
    """Response from universe upload"""
    success: bool
    n_symbols: int
    symbols: list[str]
    message: str
