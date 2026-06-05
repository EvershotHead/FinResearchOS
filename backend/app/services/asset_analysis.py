"""Single asset analysis functions"""
import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import Optional
from datetime import date


@dataclass
class AnalysisResult:
    """Container for asset analysis results"""
    symbol: str
    start_date: date
    end_date: date
    trading_days: int

    # Basic metrics
    total_return: float
    annualized_return: float
    annualized_volatility: float

    # Risk metrics
    max_drawdown: float
    max_drawdown_duration: int  # days

    # Risk-adjusted metrics
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float

    # Value at Risk
    var_95: float
    var_99: float
    cvar_95: float
    cvar_99: float

    # Additional info
    daily_returns: Optional[pd.Series] = None
    cumulative_returns: Optional[pd.Series] = None
    drawdown_series: Optional[pd.Series] = None

    def to_dict(self) -> dict:
        """Convert to dictionary for API response"""
        result = {
            "symbol": self.symbol,
            "start_date": str(self.start_date),
            "end_date": str(self.end_date),
            "trading_days": self.trading_days,
            "total_return": round(self.total_return, 4),
            "annualized_return": round(self.annualized_return, 4),
            "annualized_volatility": round(self.annualized_volatility, 4),
            "max_drawdown": round(self.max_drawdown, 4),
            "max_drawdown_duration": self.max_drawdown_duration,
            "sharpe_ratio": round(self.sharpe_ratio, 4),
            "sortino_ratio": round(self.sortino_ratio, 4),
            "calmar_ratio": round(self.calmar_ratio, 4),
            "var_95": round(self.var_95, 4),
            "var_99": round(self.var_99, 4),
            "cvar_95": round(self.cvar_95, 4),
            "cvar_99": round(self.cvar_99, 4),
        }
        return result


class AssetAnalyzer:
    """Performs single asset analysis"""

    # Risk-free rate (annualized)
    DEFAULT_RISK_FREE_RATE = 0.03  # 3%

    # Trading days per year
    TRADING_DAYS_PER_YEAR = 252

    def __init__(self, risk_free_rate: float = None):
        self.risk_free_rate = risk_free_rate or self.DEFAULT_RISK_FREE_RATE

    def analyze(
        self,
        df: pd.DataFrame,
        symbol: str = "unknown",
        risk_free_rate: float = None
    ) -> AnalysisResult:
        """
        Perform complete asset analysis

        Args:
            df: DataFrame with OHLCV data (must have 'date' and 'close' columns)
            symbol: Asset symbol for labeling
            risk_free_rate: Override default risk-free rate

        Returns:
            AnalysisResult with all computed metrics
        """
        rf = risk_free_rate or self.risk_free_rate

        # Ensure sorted by date
        df = df.sort_values("date").reset_index(drop=True)

        # Calculate daily returns
        daily_returns = df["close"].pct_change().dropna()
        cumulative_returns = (1 + daily_returns).cumprod() - 1

        # Basic info
        start_date = df["date"].iloc[0]
        end_date = df["date"].iloc[-1]
        trading_days = len(df)

        # Total return
        total_return = (df["close"].iloc[-1] / df["close"].iloc[0]) - 1

        # Annualized return
        years = trading_days / self.TRADING_DAYS_PER_YEAR
        annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0

        # Annualized volatility
        annualized_volatility = daily_returns.std() * np.sqrt(self.TRADING_DAYS_PER_YEAR)

        # Max drawdown
        max_drawdown, max_dd_duration = self._calculate_max_drawdown(df["close"])

        # Sharpe ratio
        excess_return = annualized_return - rf
        sharpe_ratio = excess_return / annualized_volatility if annualized_volatility > 0 else 0

        # Sortino ratio (using downside deviation)
        downside_returns = daily_returns[daily_returns < 0]
        downside_std = downside_returns.std() * np.sqrt(self.TRADING_DAYS_PER_YEAR)
        sortino_ratio = excess_return / downside_std if downside_std > 0 else 0

        # Calmar ratio
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0

        # Value at Risk (Historical method)
        var_95 = np.percentile(daily_returns, 5)
        var_99 = np.percentile(daily_returns, 1)

        # Conditional VaR (Expected Shortfall)
        cvar_95 = daily_returns[daily_returns <= var_95].mean()
        cvar_99 = daily_returns[daily_returns <= var_99].mean()

        return AnalysisResult(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            trading_days=trading_days,
            total_return=total_return,
            annualized_return=annualized_return,
            annualized_volatility=annualized_volatility,
            max_drawdown=max_drawdown,
            max_drawdown_duration=max_dd_duration,
            sharpe_ratio=sharpe_ratio,
            sortino_ratio=sortino_ratio,
            calmar_ratio=calmar_ratio,
            var_95=var_95,
            var_99=var_99,
            cvar_95=cvar_95,
            cvar_99=cvar_99,
            daily_returns=daily_returns,
            cumulative_returns=cumulative_returns,
        )

    def _calculate_max_drawdown(
        self,
        prices: pd.Series
    ) -> tuple[float, int]:
        """
        Calculate maximum drawdown and its duration

        Returns:
            Tuple of (max_drawdown, max_drawdown_duration_in_days)
        """
        # Calculate running maximum
        running_max = prices.expanding().max()

        # Calculate drawdown
        drawdown = (prices - running_max) / running_max

        # Find maximum drawdown
        max_drawdown = drawdown.min()

        # Calculate drawdown duration
        # Find periods where we're in drawdown
        in_drawdown = drawdown < 0

        if not in_drawdown.any():
            return 0.0, 0

        # Calculate consecutive drawdown periods
        drawdown_periods = []
        current_duration = 0

        for is_dd in in_drawdown:
            if is_dd:
                current_duration += 1
            else:
                if current_duration > 0:
                    drawdown_periods.append(current_duration)
                current_duration = 0

        # Don't forget the last period
        if current_duration > 0:
            drawdown_periods.append(current_duration)

        max_dd_duration = max(drawdown_periods) if drawdown_periods else 0

        return max_drawdown, max_dd_duration

    def calculate_rolling_metrics(
        self,
        df: pd.DataFrame,
        window: int = 252
    ) -> pd.DataFrame:
        """Calculate rolling metrics"""
        daily_returns = df["close"].pct_change().dropna()

        rolling_df = pd.DataFrame({
            "date": df["date"].iloc[1:],
            "daily_return": daily_returns.values,
            "rolling_return": daily_returns.rolling(window).mean().values * self.TRADING_DAYS_PER_YEAR,
            "rolling_vol": daily_returns.rolling(window).std().values * np.sqrt(self.TRADING_DAYS_PER_YEAR),
            "rolling_sharpe": (
                (daily_returns.rolling(window).mean() * self.TRADING_DAYS_PER_YEAR - self.risk_free_rate) /
                (daily_returns.rolling(window).std() * np.sqrt(self.TRADING_DAYS_PER_YEAR))
            ).values
        })

        return rolling_df.dropna()
