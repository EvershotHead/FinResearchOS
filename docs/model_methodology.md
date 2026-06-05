# Model & Methodology Documentation

## Overview

This document describes the mathematical models and methodologies used in FinResearchOS for asset analysis.

## Return Calculations

### Daily Returns

Simple daily returns are calculated as:

```
r_t = (P_t - P_{t-1}) / P_{t-1}
```

Where:
- `r_t` = return at time t
- `P_t` = price at time t
- `P_{t-1}` = price at time t-1

### Cumulative Returns

Cumulative return over period [0, T]:

```
R_cum = (1 + r_1) × (1 + r_2) × ... × (1 + r_T) - 1
```

Or equivalently:

```
R_cum = P_T / P_0 - 1
```

### Annualized Returns

Annualized return from cumulative return:

```
R_ann = (1 + R_cum)^(252/T) - 1
```

Where:
- `T` = number of trading days
- `252` = trading days per year

## Risk Metrics

### Volatility

Annualized volatility:

```
σ_ann = σ_daily × √252
```

Where `σ_daily` is the standard deviation of daily returns.

### Maximum Drawdown

Maximum peak-to-trough decline:

```
MDD = max((P_peak - P_trough) / P_peak)
```

Calculated as:

1. Compute running maximum: `RM_t = max(P_0, P_1, ..., P_t)`
2. Compute drawdown: `DD_t = (P_t - RM_t) / RM_t`
3. Maximum drawdown: `MDD = min(DD_t)`

### Drawdown Duration

The longest period from peak to recovery (or end of period if not recovered).

## Risk-Adjusted Metrics

### Sharpe Ratio

```
Sharpe = (R_ann - R_f) / σ_ann
```

Where:
- `R_ann` = annualized return
- `R_f` = risk-free rate (default: 3%)
- `σ_ann` = annualized volatility

### Sortino Ratio

Uses downside deviation instead of total volatility:

```
Sortino = (R_ann - R_f) / σ_downside
```

Where:

```
σ_downside = √(E[min(r_t - R_f/252, 0)²]) × √252
```

### Calmar Ratio

```
Calmar = R_ann / |MDD|
```

## Value at Risk (VaR)

### Historical VaR

The 5th percentile of daily returns:

```
VaR_95 = Percentile(r_t, 5)
```

The 1st percentile:

```
VaR_99 = Percentile(r_t, 1)
```

### Conditional VaR (Expected Shortfall)

Average of returns below VaR threshold:

```
CVaR_95 = E[r_t | r_t ≤ VaR_95]
CVaR_99 = E[r_t | r_t ≤ VaR_99]
```

## Assumptions and Limitations

### Assumptions

1. **Stationarity**: Returns are assumed to be stationary over the analysis period
2. **Independence**: Daily returns are assumed to be independent
3. **Normality**: VaR calculations assume returns may not be normally distributed (historical method)
4. **Risk-Free Rate**: Default 3% annual rate (configurable)

### Limitations

1. **Look-Back Bias**: Historical analysis may not predict future performance
2. **Survivorship Bias**: Analysis only includes currently available assets
3. **Data Quality**: Results depend on data accuracy and completeness
4. **Single Period**: Analysis assumes a fixed investment period

## Data Requirements

### Minimum Data

- At least 20 trading days for meaningful volatility calculation
- At least 252 trading days (1 year) for annualized metrics to be reliable

### Recommended Data

- 3+ years of daily data for stable risk estimates
- 5+ years for VaR/CVaR calculations

---

## Event Study Methodology

### Overview

Event study analysis examines the impact of specific events on asset prices by measuring abnormal returns around event dates.

### Key Concepts

#### Estimation Window

The period before the event used to estimate the normal return model:

```
Estimation Window: [T_est_start, T_est_end]
Default: [-120, -20] (120 to 20 days before event)
```

#### Event Window

The period around the event where abnormal returns are measured:

```
Event Window: [T_event_start, T_event_end]
Default: [-5, +5] (5 days before to 5 days after event)
```

#### Relative Day

Trading days relative to the event date:
- `relative_day = 0`: Event date (adjusted to trading day if needed)
- `relative_day < 0`: Days before event
- `relative_day > 0`: Days after event

### Trading Day Alignment

Event dates may fall on non-trading days. Adjustment methods:

1. **Next Trading Day**: Adjust to the first trading day on or after the event date
2. **Previous Trading Day**: Adjust to the last trading day on or before the event date
3. **Nearest Trading Day**: Adjust to the closest trading day
4. **Drop Non-Trading Day**: Remove events that fall on non-trading days

### Event Study Models

#### Mean Adjusted Model

Assumes normal return equals the mean return in the estimation window:

```
E[R_i,t] = μ_i = mean(R_i) over estimation window
AR_i,t = R_i,t - μ_i
```

**Use Case**: Simple model when no benchmark data is available.

#### Market Adjusted Model

Assumes normal return equals the benchmark return:

```
E[R_i,t] = R_m,t
AR_i,t = R_i,t - R_m,t
```

**Use Case**: Removes market-wide movements from stock returns.

#### Market Model

Uses OLS regression to estimate the relationship between stock and benchmark returns:

```
R_i,t = α_i + β_i × R_m,t + ε_i,t

Estimated in estimation window:
E[R_i,t] = α̂_i + β̂_i × R_m,t
AR_i,t = R_i,t - E[R_i,t]
```

**Output**:
- `alpha`: Intercept (stock-specific return)
- `beta`: Sensitivity to market movements
- `R²`: Goodness of fit
- `p_value_beta`: Significance of beta

### Abnormal Return Metrics

#### AR (Abnormal Return)

Single event, single day:

```
AR_i,t = R_i,t - E[R_i,t]
```

#### CAR (Cumulative Abnormal Return)

Single event, specified window:

```
CAR_i[t1, t2] = Σ AR_i,t for t in [t1, t2]
```

#### AAR (Average Abnormal Return)

All events, single day:

```
AAR_t = (1/N) × Σ AR_i,t for i = 1 to N
```

#### CAAR (Cumulative Average Abnormal Return)

All events, cumulative:

```
CAAR[t1, t2] = Σ AAR_t for t in [t1, t2]
```

### Statistical Tests

#### t-test for AAR

Tests if AAR is significantly different from zero:

```
t = AAR_t / (σ_t / √N)
```

Where:
- `σ_t` = standard deviation of AR at day t
- `N` = number of events

#### t-test for CAR

Tests if mean CAR is significantly different from zero:

```
t = mean(CAR) / (σ_CAR / √N)
```

#### Sign Test

Tests if the proportion of positive CARs differs from 50%:

```
H₀: P(CAR > 0) = 0.5
H₁: P(CAR > 0) ≠ 0.5
```

#### Wilcoxon Signed-Rank Test

Non-parametric test for CAR median = 0.

#### Bootstrap Confidence Interval

Resampling method for CAR mean confidence interval:

1. Resample N CARs with replacement
2. Calculate mean CAR for each bootstrap sample
3. Compute confidence interval from bootstrap distribution

### Group Heterogeneity Analysis

Analyze whether abnormal returns differ across event characteristics:

- **Event Type**: Earnings vs. Buyback vs. Penalty
- **Industry**: Different industry sectors
- **Market Cap**: Large vs. Mid vs. Small cap
- **Year**: Temporal variation

### Look-Ahead Bias Prevention

Critical rules to avoid look-ahead bias:

1. **Estimation window must precede event window**: Model parameters estimated using only pre-event data
2. **No future data in factor calculation**: All inputs must be available at time t
3. **Event date adjustment**: Use actual announcement date, not effective date

### Limitations

1. **Sample Size**: Small samples reduce statistical power
2. **Event Overlap**: Overlapping events may bias results
3. **Data Quality**: Missing or incorrect data affects results
4. **Model Assumptions**: Market Model assumes linear relationship
5. **Transaction Costs**: Real trading costs not considered
6. **Announcement Timing**: Intraday announcement effects not captured
7. **Survivorship Bias**: Only surviving stocks analyzed

---

## Macro Strategy Analysis Methodology

### Overview

MacroLab analyzes macroeconomic indicators, identifies economic regimes, and generates asset allocation signals based on historical macro-asset relationships.

### Indicator Transformations

#### Year-over-Year (YoY)

For monthly data:
```
yoy_t = value_t / value_{t-12} - 1
```

#### Month-over-Month (MoM)

```
mom_t = value_t / value_{t-1} - 1
```

#### First Difference

```
diff_t = value_t - value_{t-1}
```

#### Rolling Z-Score

Standardized value using rolling window statistics:
```
z_t = (value_t - mean(value[t-w:t])) / std(value[t-w:t])
```
Default window: 36 months

#### Expanding Percentile Rank

Historical percentile using expanding window (no future data):
```
percentile_t = rank(value_t among value[0:t]) / count(value[0:t])
```

### Macro Scoring

#### Category Scores

For each macro category (growth, inflation, liquidity, credit, interest_rate, external):

1. Transform indicators using percentile rank or z-score
2. Adjust for direction:
   - **Positive**: score = percentile × 100
   - **Negative**: score = (1 - percentile) × 100
   - **Neutral**: score = 100 - |percentile - 0.5| × 200
3. Average across indicators in category

#### Composite Macro Score

Weighted average of category scores:
```
macro_score = Σ (weight_i × category_score_i) / Σ weight_i
```

Default weights:
- growth: 25%
- inflation: 20%
- liquidity: 20%
- credit: 20%
- interest_rate: 10%
- external: 5%

### Regime Identification

#### Growth-Inflation Four Quadrant

Based on momentum (change over 3 months):

| Growth Momentum | Inflation Momentum | Regime |
|-----------------|-------------------|--------|
| > 0 | ≤ 0 | Recovery |
| > 0 | > 0 | Overheat |
| ≤ 0 | > 0 | Stagflation |
| ≤ 0 | ≤ 0 | Recession |

#### Credit-Liquidity Regime

| Credit Momentum | Liquidity Momentum | Regime |
|-----------------|-------------------|--------|
| > 0 | > 0 | Credit Expansion + Liquidity Easing |
| > 0 | ≤ 0 | Credit Expansion + Liquidity Tightening |
| ≤ 0 | > 0 | Credit Contraction + Liquidity Easing |
| ≤ 0 | ≤ 0 | Credit Contraction + Liquidity Tightening |

### Macro-Asset Linkage

#### Correlation Analysis

Pearson or Spearman correlation between macro indicators and asset returns:
```
corr(indicator, asset_return) across time
```

#### Asset Performance by Regime

For each regime, calculate:
- Mean return
- Median return
- Volatility
- Positive ratio
- Number of observations

### Rotation Signals

Rule-based signals for 5 asset classes:

#### Equity
- **Positive**: High growth + High liquidity + Recovery regime
- **Negative**: Low growth + Low liquidity + Recession regime

#### Bond
- **Positive**: Low inflation + High liquidity
- **Negative**: High inflation + Low liquidity

#### Commodity
- **Positive**: Rising growth + Rising inflation
- **Negative**: Falling growth + Falling inflation

#### Gold
- **Positive**: Low macro score (uncertainty) + High inflation
- **Neutral**: Stable macro environment

#### Cash
- **Positive**: Low macro score + Recession regime
- **Negative**: High macro score + Recovery regime

### Look-Ahead Bias Prevention

1. **Expanding Percentile**: Uses only data up to time t
2. **Rolling Z-Score**: Window ends at time t
3. **Momentum Calculation**: Based on historical scores only
4. **Forward Returns**: Used only for evaluation, not for signal generation

### Limitations

1. **Publication Lag**: Macro data aligned by date, not actual release date
2. **Data Revisions**: Not accounted for in current version
3. **Sample Length**: Limited history affects regime identification
4. **Parameter Sensitivity**: Results sensitive to window and threshold choices
5. **Synthetic Data**: Current implementation uses sample data only
6. **No Transaction Costs**: Signals do not account for trading costs
7. **Regime Stability**: Regime classification may be noisy

---

## Portfolio Analysis Methodology

### Portfolio Return Calculation

#### Fixed Weight Rebalanced

Each period, the portfolio is rebalanced to target weights:

```
R_p,t = Σ w_i × R_i,t
```

Where:
- `R_p,t` = portfolio return at time t
- `w_i` = target weight of asset i
- `R_i,t` = return of asset i at time t

#### Buy and Hold

Initial weights drift with asset returns:

```
w_i,t = w_i,t-1 × (1 + R_i,t) / Σ (w_j,t-1 × (1 + R_j,t))
R_p,t = Σ w_i,t-1 × R_i,t
```

### Portfolio NAV

```
NAV_t = NAV_0 × Π (1 + R_p,t)
```

Default `NAV_0 = 1.0`.

### Risk Metrics

#### Annualized Return

```
R_ann = (1 + R_total)^(1/Y) - 1
```

Where `Y` = number of years.

#### Annualized Volatility

```
σ_ann = σ_period × √(periods_per_year)
```

#### Sharpe Ratio

```
Sharpe = (R_ann - R_f) / σ_ann
```

#### Sortino Ratio

```
Sortino = (R_ann - R_f) / σ_downside
```

Where `σ_downside` uses only negative excess returns.

#### VaR (Historical)

```
VaR_α = Percentile(R_t, 1-α)
```

#### CVaR

```
CVaR_α = E[R_t | R_t ≤ VaR_α]
```

### Risk Contribution

#### Marginal Risk Contribution

```
MRC_i = (Σ × w)_i / σ_p
```

Where `Σ` is the covariance matrix.

#### Absolute Risk Contribution

```
RC_i = w_i × MRC_i
```

#### Percentage Risk Contribution

```
RC%_i = RC_i / σ_p
```

Note: `Σ RC%_i = 1`.

### Portfolio Optimization

#### Minimum Variance

```
min w'Σw
s.t. Σw_i = 1, w_min ≤ w_i ≤ w_max
```

#### Maximum Sharpe

```
max (w'μ - R_f) / √(w'Σw)
s.t. Σw_i = 1, w_min ≤ w_i ≤ w_max
```

#### Risk Parity

```
min Σ (RC%_i - 1/n)²
s.t. Σw_i = 1, w_i ≥ 0
```

#### Volatility Target

Scale weights to achieve target volatility:

```
leverage = σ_target / σ_current
w_scaled = w × leverage
w_cash = 1 - leverage
```

### Stress Testing

Apply shocks to asset classes:

```
R_portfolio_shock = Σ w_i × shock(asset_class_i)
```

### Look-Ahead Bias Prevention

1. **Returns use only past prices**: `R_t = P_t / P_{t-1} - 1`
2. **Covariance estimated from historical data only**
3. **Optimization uses in-sample estimates**: Results are research analysis, not predictions
4. **Forward returns not used in portfolio construction**

### Limitations

1. **Historical estimates may not persist**: Past returns and correlations may change
2. **Estimation error**: Covariance matrix estimation is imprecise
3. **No transaction costs**: Real portfolios incur trading costs
4. **No liquidity constraints**: Assumes unlimited liquidity
5. **Static weights**: No dynamic rebalancing based on signals
6. **Optimization sensitivity**: Results sensitive to input parameters
7. **Survivorship bias**: Only analyzes currently available assets

## References

1. Sharpe, W. F. (1966). "Mutual Fund Performance". The Journal of Business.
2. Sortino, F. A. & van der Meer, R. (1991). "Downside Risk". The Journal of Portfolio Management.
3. Calmar Ratio: Developed by Terry W. Young in 1991.
4. Artzner, P. et al. (1999). "Coherent Measures of Risk". Mathematical Finance.
5. MacKinlay, A. C. (1997). "Event Studies in Economics and Finance". Journal of Economic Literature.
6. Fama, E. F. et al. (1969). "The Adjustment of Stock Prices to New Information". International Economic Review.
7. Ang, A. & Bekaert, G. (2004). "How Regimes Affect Asset Allocation". Financial Analysts Journal.
8. Ilmanen, A. (2011). "Expected Returns: An Investor's Guide to Harvesting Market Rewards".
9. Markowitz, H. (1952). "Portfolio Selection". The Journal of Finance.
10. Merton, R. C. (1972). "An Analytic Derivation of the Efficient Frontier". Journal of Financial and Quantitative Analysis.
11. Rockafellar, R. T. & Uryasev, S. (2000). "Optimization of Conditional Value-at-Risk". Journal of Risk.

---

## BacktestLab Methodology

### Overview

BacktestLab is a strategy backtesting platform that simulates historical trading strategies with realistic transaction costs, signal lag, and comprehensive performance analytics.

### Strategy Types

#### Buy and Hold

Equal-weight allocation across selected assets, rebalanced periodically.

```
w_i = 1 / N  for selected assets
```

#### Moving Average Timing

Risk-on/risk-off based on price vs. moving average:

```
signal = 1 if P_t > MA_t else 0
```

When signal = 0, allocate to cash; when signal = 1, allocate to risky assets.

#### Momentum Rotation

Select top-K assets based on N-period momentum:

```
momentum_i = P_t / P_{t-N} - 1
selected = top_K(momentum)
w_i = 1 / K for selected assets
```

#### Factor Long Only

Select assets based on factor scores:

```
selected = assets where factor_score > threshold
w_i = score_i / Σ score_j for selected assets
```

#### Macro Rotation

Regime-based asset allocation using macro indicators:

```
regime = f(macro_indicators)
weights = regime_weights[regime]
```

### Transaction Cost Model

#### Commission

```
cost_commission = trade_value × commission_rate
```

Default: 0.03% (3 basis points)

#### Slippage

```
cost_slippage = trade_value × slippage_rate
```

Default: 0.05% (5 basis points)

#### Stamp Tax (China A-shares)

Applied only to sell transactions:

```
cost_stamp_tax = sell_value × stamp_tax_rate
```

Default: 0.1% (10 basis points)

#### Minimum Commission

```
cost = max(calculated_cost, min_commission)
```

Default minimum: 5 CNY

### Signal Lag

To prevent look-ahead bias, signals are delayed by a configurable number of periods:

```
effective_signal_t = signal_{t - lag_periods}
```

Default lag: 1 period

### Rebalance Calendar

Supported frequencies:
- **Daily**: Every trading day
- **Weekly**: First trading day of each week
- **Monthly**: First trading day of each month
- **Quarterly**: First trading day of each quarter

### Position Tracking

#### Position Update

On each rebalance:

```
shares_i = (target_weight × portfolio_value) / price_i
```

#### Trade Generation

```
trade_shares_i = new_shares_i - old_shares_i
trade_value_i = trade_shares_i × price_i
```

### Performance Metrics

#### Absolute Metrics

| Metric | Formula | Description |
|--------|---------|-------------|
| Total Return | `NAV_T / NAV_0 - 1` | Cumulative return |
| Annual Return | `(1 + R_total)^(252/T) - 1` | Annualized return |
| Annual Volatility | `σ × √252` | Annualized standard deviation |
| Sharpe Ratio | `(R_ann - R_f) / σ_ann` | Risk-adjusted return |
| Sortino Ratio | `(R_ann - R_f) / σ_downside` | Downside risk-adjusted |
| Max Drawdown | `min((NAV - cummax(NAV)) / cummax(NAV))` | Worst peak-to-trough |
| Calmar Ratio | `R_ann / |MDD|` | Return per unit drawdown |
| VaR (95%) | `Percentile(returns, 5)` | 5th percentile return |
| CVaR (95%) | `E[returns | returns ≤ VaR]` | Expected shortfall |

#### Relative Metrics (vs Benchmark)

| Metric | Formula | Description |
|--------|---------|-------------|
| Alpha | `(R_p - R_f) - β × (R_b - R_f)` | CAPM alpha |
| Beta | `Cov(R_p, R_b) / Var(R_b)` | Market sensitivity |
| Tracking Error | `σ(R_p - R_b) × √252` | Active risk |
| Information Ratio | `(R_p - R_b) / TE` | Active return per unit risk |
| Up Capture | `mean(R_p when R_b > 0) / mean(R_b when R_b > 0)` | Upside participation |
| Down Capture | `mean(R_p when R_b < 0) / mean(R_b when R_b < 0)` | Downside participation |

### Turnover Analysis

```
turnover_t = Σ |w_new_i - w_old_i| / 2
annualized_turnover = mean(turnover) × rebalances_per_year
```

### Sensitivity Analysis

Grid search over parameter combinations:

```
For each (param1, param2, ...) in grid:
    Run backtest with parameters
    Record Sharpe, Return, MaxDD
```

Maximum grid runs: 50 (configurable)

### Limitations

1. **No market impact**: Assumes unlimited liquidity at displayed prices
2. **Point-in-time data**: Does not account for data revisions
3. **Survivorship bias**: Only analyzes currently available assets
4. **Single strategy**: No multi-strategy or portfolio-of-strategies
5. **No short selling**: Long-only constraints by default
6. **Rebalance timing**: Fixed calendar, not adaptive
7. **Cost model**: Simplified; real costs vary by broker and market conditions

### References

1. Bailey, D. H. & de Prado, M. L. (2014). "The Deflated Sharpe Ratio". Journal of Portfolio Management.
2. Harvey, C. R. et al. (2016). "... and the Cross-Section of Expected Returns". Review of Financial Studies.
3. Kakushadze, Z. (2016). "101 Formulaic Alphas". Wilmott.
4. Pardo, R. (2008). "The Evaluation and Optimization of Trading Strategies". Wiley.
