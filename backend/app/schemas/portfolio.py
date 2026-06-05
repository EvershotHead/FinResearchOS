"""Schemas for PortfolioLab API"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum


class PortfolioFrequency(str, Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"


class ReturnType(str, Enum):
    simple = "simple"
    log = "log"


class RebalanceMethod(str, Enum):
    fixed_weight_rebalanced = "fixed_weight_rebalanced"
    buy_and_hold = "buy_and_hold"


class OptimizationMethod(str, Enum):
    equal_weight = "equal_weight"
    minimum_variance = "minimum_variance"
    maximum_sharpe = "maximum_sharpe"
    risk_parity = "risk_parity"
    volatility_target = "volatility_target"


class AssetClass(str, Enum):
    equity = "equity"
    bond = "bond"
    commodity = "commodity"
    gold = "gold"
    cash = "cash"
    fx = "fx"
    credit = "credit"
    fund = "fund"
    stock = "stock"
    index = "index"
    other = "other"


class PortfolioHolding(BaseModel):
    """Single portfolio holding"""
    symbol: str
    weight: float
    asset_name: Optional[str] = None
    asset_class: Optional[str] = None
    currency: str = "CNY"


class PortfolioAnalysisRequest(BaseModel):
    """Request for portfolio analysis"""
    portfolio_source: str = "sample"
    price_source: str = "sample"
    portfolio_upload_id: Optional[str] = None
    price_upload_id: Optional[str] = None
    portfolio: Optional[list[PortfolioHolding]] = None
    symbols: Optional[list[str]] = None
    start_date: date = Field(default_factory=lambda: date(2016, 1, 1))
    end_date: date = Field(default_factory=lambda: date(2025, 12, 31))
    frequency: PortfolioFrequency = PortfolioFrequency.monthly
    return_type: ReturnType = ReturnType.simple
    rebalance_method: RebalanceMethod = RebalanceMethod.fixed_weight_rebalanced
    normalize_weights: bool = True
    allow_short: bool = False
    min_weight: float = 0.0
    max_weight: float = 1.0
    risk_free_rate: float = 0.02
    confidence_levels: list[float] = [0.95, 0.99]
    rolling_window: int = 12
    correlation_method: str = "pearson"
    run_optimization: bool = True
    optimization_methods: list[OptimizationMethod] = [
        OptimizationMethod.equal_weight,
        OptimizationMethod.minimum_variance,
        OptimizationMethod.maximum_sharpe,
        OptimizationMethod.risk_parity,
    ]
    run_stress_test: bool = True
    stress_scenarios: list[str] = ["equity_crash", "stagflation_shock", "recession_shock"]
    include_macro_regime_analysis: bool = True
    macro_run_id: Optional[str] = None


class PortfolioSummary(BaseModel):
    """Summary of portfolio analysis"""
    portfolio_name: str
    start_date: str
    end_date: str
    frequency: str
    n_assets: int
    n_observations: int
    total_return: Optional[float] = None
    annual_return: Optional[float] = None
    annual_volatility: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    sortino_ratio: Optional[float] = None
    calmar_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    var_95: Optional[float] = None
    cvar_95: Optional[float] = None


class RiskMetrics(BaseModel):
    """Risk metrics for portfolio"""
    total_return: Optional[float] = None
    annual_return: Optional[float] = None
    annual_volatility: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    sortino_ratio: Optional[float] = None
    calmar_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    drawdown_start_date: Optional[str] = None
    drawdown_end_date: Optional[str] = None
    recovery_date: Optional[str] = None
    var_95: Optional[float] = None
    var_99: Optional[float] = None
    cvar_95: Optional[float] = None
    cvar_99: Optional[float] = None
    skewness: Optional[float] = None
    kurtosis: Optional[float] = None
    win_rate: Optional[float] = None
    best_period_return: Optional[float] = None
    worst_period_return: Optional[float] = None
    positive_periods: Optional[int] = None
    negative_periods: Optional[int] = None


class RiskContribution(BaseModel):
    """Risk contribution of an asset"""
    symbol: str
    asset_name: Optional[str] = None
    asset_class: Optional[str] = None
    weight: float
    marginal_risk_contribution: float
    risk_contribution: float
    risk_contribution_pct: float


class ReturnContribution(BaseModel):
    """Return contribution of an asset"""
    symbol: str
    asset_name: Optional[str] = None
    asset_class: Optional[str] = None
    weight: float
    total_return_contribution: float
    return_contribution_pct: float


class StressTestResult(BaseModel):
    """Stress test scenario result"""
    scenario_id: str
    scenario_name: str
    portfolio_return: float
    portfolio_nav_after_shock: float
    worst_asset_contributor: Optional[str] = None
    best_asset_contributor: Optional[str] = None
    asset_impacts: list[dict] = []
    description: str


class OptimizationResult(BaseModel):
    """Optimization result"""
    method: str
    weights: dict
    expected_return: float
    expected_volatility: float
    expected_sharpe: float
    max_weight: Optional[float] = None
    min_weight: Optional[float] = None
    optimization_status: str = "success"
    warnings: list[str] = []


class MacroRegimePerformance(BaseModel):
    """Portfolio performance by macro regime"""
    regime: str
    mean_return: Optional[float] = None
    median_return: Optional[float] = None
    volatility: Optional[float] = None
    sharpe_like: Optional[float] = None
    max_drawdown: Optional[float] = None
    positive_ratio: Optional[float] = None
    n_obs: int = 0


class PortfolioAnalysisResponse(BaseModel):
    """Response from portfolio analysis"""
    run_id: str
    status: str
    summary: PortfolioSummary
    portfolio_nav: list[dict] = []
    portfolio_returns: list[dict] = []
    drawdown_series: list[dict] = []
    risk_metrics: RiskMetrics
    rolling_metrics: list[dict] = []
    asset_returns: list[dict] = []
    correlation_matrix: list[dict] = []
    covariance_matrix: list[dict] = []
    risk_contributions: list[RiskContribution] = []
    return_contributions: list[ReturnContribution] = []
    stress_results: list[StressTestResult] = []
    optimization_results: list[OptimizationResult] = []
    macro_regime_performance: list[MacroRegimePerformance] = []
    attribution_results: list[dict] = []
    quality_warnings: list[str] = []
    skipped_assets: list[dict] = []
    report_available: bool = True


class PortfolioUploadResponse(BaseModel):
    """Response from portfolio upload"""
    upload_id: str
    status: str
    portfolio_name: Optional[str] = None
    n_assets: int
    weight_sum: float
    normalized: bool
    warnings: list[str] = []
    invalid_rows: list[dict] = []
