"""Schemas for MacroLab API"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum


class MacroFrequency(str, Enum):
    daily = "daily"
    weekly = "weekly"
    monthly = "monthly"
    quarterly = "quarterly"


class MacroCategory(str, Enum):
    growth = "growth"
    inflation = "inflation"
    liquidity = "liquidity"
    credit = "credit"
    interest_rate = "interest_rate"
    exchange_rate = "exchange_rate"
    policy = "policy"
    external = "external"
    commodity = "commodity"
    sentiment = "sentiment"


class IndicatorDirection(str, Enum):
    positive = "positive"
    negative = "negative"
    neutral = "neutral"


class MacroRegime(str, Enum):
    recovery = "recovery"
    overheat = "overheat"
    stagflation = "stagflation"
    recession = "recession"
    unknown = "unknown"


class AssetSignal(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class IndicatorMetadata(BaseModel):
    """Indicator metadata"""
    indicator_code: str
    indicator_name: str
    category: str
    frequency: str = "monthly"
    unit: Optional[str] = None
    direction: str = "neutral"
    description: Optional[str] = None


class MacroAnalysisRequest(BaseModel):
    """Request for macro analysis"""
    macro_source: str = "sample"
    asset_source: str = "sample"
    indicator_upload_id: Optional[str] = None
    asset_upload_id: Optional[str] = None
    indicators: Optional[list[str]] = None
    start_date: date = Field(default_factory=lambda: date(2016, 1, 1))
    end_date: date = Field(default_factory=lambda: date(2025, 12, 31))
    frequency: MacroFrequency = MacroFrequency.monthly
    transforms: list[str] = ["zscore", "percentile_rank", "diff"]
    score_method: str = "percentile"
    regime_method: str = "growth_inflation"
    rolling_window: int = Field(36, ge=6, le=120)
    asset_horizons: list[int] = [1, 3, 6]
    correlation_method: str = "pearson"
    include_rotation_signal: bool = True


class MacroSummary(BaseModel):
    """Summary of macro analysis"""
    start_date: str
    end_date: str
    frequency: str
    n_indicators: int
    n_assets: int
    n_observations: int
    current_macro_score: Optional[float] = None
    current_growth_score: Optional[float] = None
    current_inflation_score: Optional[float] = None
    current_liquidity_score: Optional[float] = None
    current_credit_score: Optional[float] = None
    current_regime: str = "unknown"
    data_coverage: float = 0.0


class CategoryScore(BaseModel):
    """Category score item"""
    date: str
    category: str
    score: float
    n_indicators: int


class MacroScoreItem(BaseModel):
    """Macro score time series item"""
    date: str
    macro_score: float
    growth_score: Optional[float] = None
    inflation_score: Optional[float] = None
    liquidity_score: Optional[float] = None
    credit_score: Optional[float] = None
    interest_rate_score: Optional[float] = None
    external_score: Optional[float] = None
    data_coverage: float = 1.0


class RegimeItem(BaseModel):
    """Regime time series item"""
    date: str
    growth_inflation_regime: str
    credit_liquidity_regime: Optional[str] = None
    macro_score: Optional[float] = None
    growth_score: Optional[float] = None
    inflation_score: Optional[float] = None
    liquidity_score: Optional[float] = None
    credit_score: Optional[float] = None
    regime_confidence: float = 0.5


class AssetReturnItem(BaseModel):
    """Asset return item"""
    date: str
    asset_code: str
    asset_name: str
    asset_class: str
    return_1m: Optional[float] = None
    return_3m: Optional[float] = None
    return_6m: Optional[float] = None
    return_12m: Optional[float] = None


class MacroAssetCorrelation(BaseModel):
    """Macro-asset correlation"""
    indicator_code: str
    asset_code: str
    horizon: str
    correlation: float
    n_obs: int


class AssetPerformanceByRegime(BaseModel):
    """Asset performance by regime"""
    regime: str
    asset_code: str
    asset_name: str
    asset_class: str
    mean_return_1m: float
    median_return_1m: float
    volatility_1m: float
    positive_ratio: float
    n_obs: int


class RotationSignal(BaseModel):
    """Rotation signal for asset class"""
    asset_class: str
    score: float
    signal: str
    reason: str
    supporting_indicators: list[str] = []


class MacroAnalysisResponse(BaseModel):
    """Response from macro analysis"""
    run_id: str
    status: str
    summary: MacroSummary
    indicator_series: list[dict] = []
    transformed_indicators: list[dict] = []
    category_scores: list[CategoryScore] = []
    macro_score_series: list[MacroScoreItem] = []
    regime_series: list[RegimeItem] = []
    asset_returns: list[AssetReturnItem] = []
    macro_asset_correlations: list[MacroAssetCorrelation] = []
    asset_performance_by_regime: list[AssetPerformanceByRegime] = []
    rotation_signals: list[RotationSignal] = []
    quality_warnings: list[str] = []
    report_available: bool = True


class MacroUploadResponse(BaseModel):
    """Response from macro data upload"""
    upload_id: str
    status: str
    n_rows: int
    n_indicators: int
    start_date: str
    end_date: str
    warnings: list[str] = []
    invalid_rows: list[dict] = []
