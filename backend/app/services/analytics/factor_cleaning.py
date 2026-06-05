"""Factor cleaning service

Handles missing values, winsorization, standardization, and neutralization.
All operations are performed cross-sectionally (by date).
"""
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Literal, Optional


@dataclass
class WinsorizeConfig:
    """Winsorization configuration"""
    enabled: bool = True
    method: Literal["quantile", "mad"] = "quantile"
    lower: float = 0.01
    upper: float = 0.99
    mad_n: float = 3.0  # Number of MADs for MAD method


@dataclass
class NeutralizeConfig:
    """Neutralization configuration"""
    enabled: bool = False
    by_industry: bool = False
    by_market_cap: bool = False


@dataclass
class FactorCleaningConfig:
    """Factor cleaning configuration"""
    missing: Literal["drop", "median", "mean"] = "drop"
    winsorize: WinsorizeConfig = field(default_factory=WinsorizeConfig)
    standardize: Literal["zscore", "rank", "none"] = "zscore"
    neutralize: NeutralizeConfig = field(default_factory=NeutralizeConfig)


class FactorCleaner:
    """Cleans factor values cross-sectionally"""

    def clean(
        self,
        factor_df: pd.DataFrame,
        config: FactorCleaningConfig,
        universe_df: Optional[pd.DataFrame] = None,
    ) -> pd.DataFrame:
        """
        Clean factor values cross-sectionally.

        Args:
            factor_df: DataFrame with columns [symbol, date, factor_name, factor_value]
            config: Cleaning configuration
            universe_df: Optional universe data with industry/market_cap for neutralization

        Returns:
            Cleaned DataFrame with same structure
        """
        if factor_df.empty:
            return factor_df

        results = []

        # Process each factor and date combination
        for (factor_name, date), group in factor_df.groupby(["factor_name", "date"]):
            cleaned = self._clean_cross_section(
                group.copy(), config, universe_df, factor_name, date
            )
            results.append(cleaned)

        if not results:
            return factor_df.iloc[0:0]  # Return empty DataFrame with same columns

        return pd.concat(results, ignore_index=True)

    def _clean_cross_section(
        self,
        section: pd.DataFrame,
        config: FactorCleaningConfig,
        universe_df: Optional[pd.DataFrame],
        factor_name: str,
        date,
    ) -> pd.DataFrame:
        """Clean a single cross-section (one factor, one date)"""
        values = section["factor_value"].copy()

        # Step 1: Handle missing values
        if config.missing == "drop":
            # Drop rows with NaN values
            valid_mask = values.notna()
            section = section[valid_mask].copy()
            values = section["factor_value"]
        else:
            values = self._handle_missing(values, config.missing)

        # Step 2: Winsorize
        if config.winsorize.enabled:
            values = self._winsorize(values, config.winsorize)

        # Step 3: Standardize
        if config.standardize != "none":
            values = self._standardize(values, config.standardize)

        # Step 4: Neutralize (if configured and data available)
        if config.neutralize.enabled and universe_df is not None:
            values = self._neutralize(values, section["symbol"], universe_df, config.neutralize)

        section["factor_value"] = values
        return section

    def _handle_missing(
        self,
        values: pd.Series,
        method: Literal["drop", "median", "mean"],
    ) -> pd.Series:
        """Handle missing values"""
        if method == "drop":
            return values  # NaN values will be dropped later
        elif method == "median":
            median_val = values.median()
            return values.fillna(median_val)
        elif method == "mean":
            mean_val = values.mean()
            return values.fillna(mean_val)
        else:
            return values

    def _winsorize(
        self,
        values: pd.Series,
        config: WinsorizeConfig,
    ) -> pd.Series:
        """Winsorize extreme values"""
        valid = values.dropna()
        if len(valid) < 3:
            return values

        if config.method == "quantile":
            lower_bound = valid.quantile(config.lower)
            upper_bound = valid.quantile(config.upper)
        elif config.method == "mad":
            median = valid.median()
            mad = np.median(np.abs(valid - median))
            # 1.4826 converts MAD to std for normal distribution
            lower_bound = median - config.mad_n * 1.4826 * mad
            upper_bound = median + config.mad_n * 1.4826 * mad
        else:
            return values

        return values.clip(lower=lower_bound, upper=upper_bound)

    def _standardize(
        self,
        values: pd.Series,
        method: Literal["zscore", "rank"],
    ) -> pd.Series:
        """Standardize values"""
        valid = values.dropna()
        if len(valid) < 2:
            return values

        if method == "zscore":
            mean = valid.mean()
            std = valid.std()
            if std == 0 or np.isnan(std):
                return values * 0  # All values become 0
            return (values - mean) / std
        elif method == "rank":
            # Rank percentile: rank / count
            ranked = valid.rank(pct=True)
            # Map back to original index
            result = values.copy()
            result[valid.index] = ranked
            return result
        else:
            return values

    def _neutralize(
        self,
        values: pd.Series,
        symbols: pd.Series,
        universe_df: pd.DataFrame,
        config: NeutralizeConfig,
    ) -> pd.Series:
        """Neutralize against industry and/or market cap"""
        # Merge with universe data
        merged = pd.DataFrame({
            "symbol": symbols,
            "factor_value": values,
        }).merge(universe_df, on="symbol", how="left")

        if merged.empty:
            return values

        # Check if we have the required fields
        has_industry = config.by_industry and "industry" in merged.columns and merged["industry"].notna().any()
        has_market_cap = config.by_market_cap and "market_cap" in merged.columns and merged["market_cap"].notna().any()

        if not has_industry and not has_market_cap:
            return values  # Nothing to neutralize

        # Prepare regression
        y = merged["factor_value"].copy()

        # Drop rows with missing factor values
        valid_mask = y.notna()
        if valid_mask.sum() < 3:
            return values

        X_parts = []

        if has_market_cap:
            log_mcap = np.log(merged["market_cap"].replace(0, np.nan))
            X_parts.append(log_mcap.values.reshape(-1, 1))

        if has_industry:
            # Create industry dummies
            industry_dummies = pd.get_dummies(merged["industry"], prefix="ind", drop_first=True)
            X_parts.append(industry_dummies.values)

        if not X_parts:
            return values

        X = np.hstack(X_parts)

        # Add constant
        X = np.column_stack([np.ones(len(X)), X])

        # OLS regression
        try:
            # Use only valid rows
            X_valid = X[valid_mask]
            y_valid = y[valid_mask]

            # Solve least squares
            beta, residuals, rank, sv = np.linalg.lstsq(X_valid, y_valid, rcond=None)

            # Residuals = y - X @ beta
            y_pred = X @ beta
            residual = y - y_pred

            return residual
        except Exception:
            return values
