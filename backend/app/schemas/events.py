"""Schemas for EventLab API"""
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import date
from enum import Enum


class EventStudyModel(str, Enum):
    """Event study model types"""
    mean_adjusted = "mean_adjusted"
    market_adjusted = "market_adjusted"
    market_model = "market_model"


class EventDateAdjustment(str, Enum):
    """Event date adjustment methods"""
    next_trading_day = "next_trading_day"
    previous_trading_day = "previous_trading_day"
    nearest_trading_day = "nearest_trading_day"
    drop_non_trading_day = "drop_non_trading_day"


class OverlapPolicy(str, Enum):
    """Event overlap handling policy"""
    keep_all = "keep_all"
    drop_later = "drop_later"
    drop_both = "drop_both"


class EventInput(BaseModel):
    """Single event input"""
    event_id: Optional[str] = None
    symbol: str
    event_date: str
    event_type: str
    event_name: Optional[str] = None
    description: Optional[str] = None
    industry: Optional[str] = None
    market_cap: Optional[float] = None
    market_cap_group: Optional[str] = None
    source: Optional[str] = None


class BootstrapConfig(BaseModel):
    """Bootstrap configuration"""
    enabled: bool = False
    n_bootstrap: int = Field(1000, ge=100, le=10000)
    confidence_level: float = Field(0.95, ge=0.9, le=0.999)
    random_seed: int = 42


class EventStudyRequest(BaseModel):
    """Request for event study analysis"""
    events_source: Literal["sample", "upload", "manual"] = "sample"
    upload_id: Optional[str] = None
    events: Optional[list[EventInput]] = None
    data_source: Literal["sample", "csv", "tushare", "akshare"] = "sample"
    benchmark_symbol: str = "SAMPLE_INDEX"
    model: EventStudyModel = EventStudyModel.market_model
    estimation_window: tuple[int, int] = (-120, -20)
    event_window: tuple[int, int] = (-5, 5)
    event_date_adjustment: EventDateAdjustment = EventDateAdjustment.next_trading_day
    min_estimation_obs: int = Field(30, ge=10, le=252)
    car_windows: list[tuple[int, int]] = [(-1, 1), (-3, 3), (-5, 5), (0, 1), (0, 3), (0, 5)]
    group_by: list[str] = ["event_type", "industry"]
    overlap_policy: OverlapPolicy = OverlapPolicy.keep_all
    bootstrap: Optional[BootstrapConfig] = None


class EventType(BaseModel):
    """Event type definition"""
    value: str
    label: str
    description: str


class EventValidationResult(BaseModel):
    """Event validation result"""
    n_events: int
    n_valid: int
    n_invalid: int
    warnings: list[str] = []
    invalid_rows: list[dict] = []


class EventUploadResponse(BaseModel):
    """Response from event upload"""
    upload_id: str
    status: str
    n_events: int
    n_valid_events: int
    n_invalid_events: int
    warnings: list[str] = []
    invalid_rows: list[dict] = []


class EventSummary(BaseModel):
    """Summary of event study run"""
    model: str
    benchmark_symbol: str
    estimation_window: list[int]
    event_window: list[int]
    n_events_requested: int
    n_events_used: int
    n_events_skipped: int
    n_symbols: int
    start_date: str
    end_date: str


class AARItem(BaseModel):
    """Average Abnormal Return item"""
    relative_day: int
    aar: float
    n_events: int
    std: float
    t_stat: float
    p_value: float
    significant_10pct: bool
    significant_5pct: bool
    significant_1pct: bool


class CAARItem(BaseModel):
    """Cumulative Average Abnormal Return item"""
    relative_day: int
    caar: float
    n_events: int
    t_stat: float
    p_value: float


class CARSummaryItem(BaseModel):
    """CAR window summary"""
    window: str
    mean_car: float
    median_car: float
    std_car: float
    t_stat: float
    p_value: float
    n_events: int
    positive_ratio: float
    sign_test_p_value: Optional[float] = None
    wilcoxon_p_value: Optional[float] = None


class EventLevelResult(BaseModel):
    """Event-level result"""
    event_id: str
    symbol: str
    event_date: str
    adjusted_event_date: str
    event_type: str
    industry: Optional[str] = None
    market_cap_group: Optional[str] = None
    car_windows: dict[str, Optional[float]] = {}
    model_alpha: Optional[float] = None
    model_beta: Optional[float] = None
    model_r_squared: Optional[float] = None
    status: str = "success"
    warning: Optional[str] = None


class GroupResult(BaseModel):
    """Group analysis result"""
    group_field: str
    group_value: str
    n_events: int
    mean_car: float
    median_car: float
    std_car: float
    t_stat: float
    p_value: float
    positive_ratio: float


class CARDistribution(BaseModel):
    """CAR distribution statistics"""
    window: str
    mean: float
    std: float
    min: float
    max: float
    median: float
    q25: float
    q75: float
    skew: float
    kurtosis: float
    n_positive: int
    n_negative: int
    positive_ratio: float


class SkippedEvent(BaseModel):
    """Skipped event information"""
    event_id: str
    symbol: str
    event_date: str
    reason: str


class EventStudyResponse(BaseModel):
    """Response from event study"""
    run_id: str
    status: str
    summary: EventSummary
    aar_series: list[AARItem]
    caar_series: list[CAARItem]
    car_summary: list[CARSummaryItem]
    car_distribution: list[CARDistribution]
    event_level_results: list[EventLevelResult]
    group_results: list[GroupResult]
    model_diagnostics: list[dict]
    quality_warnings: list[str]
    skipped_events: list[SkippedEvent]
    report_available: bool = True
