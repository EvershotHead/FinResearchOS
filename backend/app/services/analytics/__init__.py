"""Analytics services for FinResearchOS"""
# FactorLab imports
from .factor_definitions import FactorDefinition, FACTOR_REGISTRY, get_factor_list
from .factor_engine import FactorEngine
from .factor_cleaning import FactorCleaner, FactorCleaningConfig
from .factor_ic import ICAnalyzer, ICResult
from .factor_group_backtest import GroupBacktester, GroupBacktestResult
from .forward_returns import ForwardReturnCalculator

# EventLab imports
from .event_alignment import TradingDayAligner
from .event_models import EventStudyModels
from .event_statistics import EventStatistics
from .event_study import EventStudyEngine

# MacroLab imports
from .macro_transform import MacroTransformService
from .macro_score import MacroScoreService
from .macro_regime import MacroRegimeService
from .macro_asset_linkage import MacroAssetLinkageService
from .macro_rotation import MacroRotationService
from .macro_engine import MacroAnalysisEngine

# PortfolioLab imports
from .portfolio_core import PortfolioCoreService
from .portfolio_risk import PortfolioRiskService
from .portfolio_contribution import PortfolioContributionService
from .portfolio_optimization import PortfolioOptimizationService
from .portfolio_stress import PortfolioStressService
from .portfolio_macro import PortfolioMacroService
from .portfolio_engine import PortfolioAnalysisEngine

# BacktestLab imports
from .backtest_engine import BacktestEngine
from .backtest_strategies import StrategyFactory
from .backtest_calendar import BacktestCalendar
from .backtest_execution import TransactionCostModel, PortfolioSimulator
from .backtest_metrics import BacktestMetricsService
from .backtest_sensitivity import BacktestSensitivityService

__all__ = [
    # FactorLab
    "FactorDefinition",
    "FACTOR_REGISTRY",
    "get_factor_list",
    "FactorEngine",
    "FactorCleaner",
    "FactorCleaningConfig",
    "ICAnalyzer",
    "ICResult",
    "GroupBacktester",
    "GroupBacktestResult",
    "ForwardReturnCalculator",
    # EventLab
    "TradingDayAligner",
    "EventStudyModels",
    "EventStatistics",
    "EventStudyEngine",
    # MacroLab
    "MacroTransformService",
    "MacroScoreService",
    "MacroRegimeService",
    "MacroAssetLinkageService",
    "MacroRotationService",
    "MacroAnalysisEngine",
    # PortfolioLab
    "PortfolioCoreService",
    "PortfolioRiskService",
    "PortfolioContributionService",
    "PortfolioOptimizationService",
    "PortfolioStressService",
    "PortfolioMacroService",
    "PortfolioAnalysisEngine",
    # BacktestLab
    "BacktestEngine",
    "StrategyFactory",
    "BacktestCalendar",
    "TransactionCostModel",
    "PortfolioSimulator",
    "BacktestMetricsService",
    "BacktestSensitivityService",
]
