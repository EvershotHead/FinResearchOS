"""Schemas for BacktestLab API"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum


class BacktestFrequency(str, Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    quarterly = "quarterly"


class StrategyType(str, Enum):
    buy_and_hold = "buy_and_hold"
    moving_average_timing = "moving_average_timing"
    momentum_rotation = "momentum_rotation"
    factor_long_only = "factor_long_only"
    macro_rotation = "macro_rotation"
    event_driven = "event_driven"


class SignalSource(str, Enum):
    generated = "generated"
    uploaded = "uploaded"
    factorlab_run = "factorlab_run"
    macrolab_run = "macrolab_run"
    eventlab_run = "eventlab_run"
    sample = "sample"


class WeightingMethod(str, Enum):
    equal = "equal"
    score_weighted = "score_weighted"
    rank_weighted = "rank_weighted"
    inverse_volatility = "inverse_volatility"
    fixed = "fixed"


class SignalMethod(str, Enum):
    hold_previous_signal = "hold_previous_signal"
    drop_rebalance_date = "drop_rebalance_date"
    set_to_cash = "set_to_cash"


class BacktestConstraints(BaseModel):
    """Weight constraints for backtest"""
    long_only: bool = True
    allow_short: bool = False
    min_weight: float = 0.0
    max_weight: float = 0.6
    max_positions: Optional[int] = None
    cash_asset: str = "CASH"


class BacktestCostConfig(BaseModel):
    """Transaction cost configuration"""
    commission_rate: float = 0.0003
    slippage_rate: float = 0.0005
    stamp_tax_rate: float = 0.0
    min_commission: float = 0.0


class BacktestSensitivityConfig(BaseModel):
    """Sensitivity analysis configuration"""
    enabled: bool = False
    parameters: dict = {}
    max_grid_runs: int = 20


class BacktestRequest(BaseModel):
    """Request for backtest run"""
    strategy_type: StrategyType
    price_source: str = "sample"
    signal_source: SignalSource = SignalSource.generated
    benchmark_source: str = "sample"
    price_upload_id: Optional[str] = None
    signal_upload_id: Optional[str] = None
    benchmark_upload_id: Optional[str] = None
    factorlab_run_id: Optional[str] = None
    macrolab_run_id: Optional[str] = None
    eventlab_run_id: Optional[str] = None
    symbols: Optional[list[str]] = None
    start_date: date = Field(default_factory=lambda: date(2016, 1, 1))
    end_date: date = Field(default_factory=lambda: date(2025, 12, 31))
    frequency: BacktestFrequency = BacktestFrequency.monthly
    rebalance_frequency: BacktestFrequency = BacktestFrequency.monthly
    signal_lag: int = 1
    initial_capital: float = 1_000_000
    risk_free_rate: float = 0.02
    benchmark_symbol: Optional[str] = "BENCHMARK"
    strategy_params: dict = {}
    constraints: BacktestConstraints = BacktestConstraints()
    costs: BacktestCostConfig = BacktestCostConfig()
    run_sensitivity: bool = False
    sensitivity_config: Optional[BacktestSensitivityConfig] = None


class BacktestSummary(BaseModel):
    """Summary of backtest results"""
    strategy_type: str
    start_date: str
    end_date: str
    frequency: str
    n_assets: int
    n_rebalance_dates: int
    initial_capital: float
    final_nav: Optional[float] = None
    total_return: Optional[float] = None
    annual_return: Optional[float] = None
    annual_volatility: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    sortino_ratio: Optional[float] = None
    calmar_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    var_95: Optional[float] = None
    cvar_95: Optional[float] = None
    skewness: Optional[float] = None
    kurtosis: Optional[float] = None
    win_rate: Optional[float] = None
    best_period_return: Optional[float] = None
    worst_period_return: Optional[float] = None
    benchmark_total_return: Optional[float] = None
    excess_total_return: Optional[float] = None
    tracking_error: Optional[float] = None
    information_ratio: Optional[float] = None
    alpha: Optional[float] = None
    beta: Optional[float] = None
    up_capture: Optional[float] = None
    down_capture: Optional[float] = None
    correlation_to_benchmark: Optional[float] = None
    total_transaction_cost: Optional[float] = None
    transaction_cost_drag: Optional[float] = None
    total_turnover: Optional[float] = None
    annualized_turnover: Optional[float] = None
    n_trades: int = 0
    n_rebalances: int = 0
    signal_lag: int = 1


class BacktestResponse(BaseModel):
    """Response from backtest run"""
    run_id: str
    status: str
    summary: BacktestSummary
    nav_series: list[dict] = []
    benchmark_nav_series: list[dict] = []
    excess_nav_series: list[dict] = []
    returns_series: list[dict] = []
    drawdown_series: list[dict] = []
    risk_metrics: dict = {}
    relative_metrics: dict = {}
    annual_returns: list[dict] = []
    monthly_returns: list[dict] = []
    positions: list[dict] = []
    trades: list[dict] = []
    turnover_series: list[dict] = []
    weight_history: list[dict] = []
    attribution: list[dict] = []
    sensitivity_results: list[dict] = []
    quality_warnings: list[str] = []
    skipped_assets: list[dict] = []
    skipped_rebalance_dates: list[dict] = []
    report_available: bool = True


class StrategyInfo(BaseModel):
    """Strategy information"""
    strategy_type: str
    display_name: str
    description: str
    required_inputs: list[str]
    parameters: list[dict] = []


class UploadResponse(BaseModel):
    """Response from data upload"""
    upload_id: str
    status: str
    n_rows: int
    n_assets: int
    start_date: str
    end_date: str
    warnings: list[str] = []
