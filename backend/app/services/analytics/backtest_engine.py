"""Main backtest engine."""
import uuid
import math
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional
from pathlib import Path

from .backtest_calendar import BacktestCalendar
from .backtest_strategies import StrategyFactory
from .backtest_execution import TransactionCostModel, PortfolioSimulator
from .backtest_metrics import BacktestMetricsService
from .backtest_sensitivity import BacktestSensitivityService


def clean_nan_values(obj):
    """Replace NaN/inf values with None for JSON serialization."""
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    elif isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(v) for v in obj]
    elif isinstance(obj, (np.floating, np.integer)):
        val = float(obj)
        if math.isnan(val) or math.isinf(val):
            return None
        return val
    return obj


class BacktestEngine:
    """Main backtest engine orchestrating all components."""

    def __init__(self):
        self.calendar = BacktestCalendar()
        self.metrics_service = BacktestMetricsService()
        self.sensitivity_service = BacktestSensitivityService()

    def run(self, request: dict) -> dict:
        """Run a complete backtest.

        Args:
            request: Backtest request parameters.

        Returns:
            Complete backtest results.
        """
        run_id = f"backtest_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        quality_warnings = []
        skipped_assets = []
        skipped_rebalance_dates = []

        # 1. Load price data
        prices = self._load_prices(request)
        start_date = pd.to_datetime(request["start_date"])
        end_date = pd.to_datetime(request["end_date"])
        prices = prices[(prices["date"] >= start_date) & (prices["date"] <= end_date)]

        if prices.empty:
            raise ValueError("No price data available for the specified date range")

        # Get available symbols
        available_symbols = sorted(prices["symbol"].unique().tolist())
        requested_symbols = request.get("symbols")
        if requested_symbols:
            missing = set(requested_symbols) - set(available_symbols)
            if missing:
                skipped_assets = [{"symbol": s, "reason": "Price data not found"} for s in missing]
                quality_warnings.append(f"以下资产缺少价格数据，已跳过: {', '.join(missing)}")
            available_symbols = [s for s in requested_symbols if s in available_symbols]

        if not available_symbols:
            raise ValueError("No valid assets with price data")

        # 2. Load benchmark data
        benchmark_returns = None
        benchmark_nav = []
        if request.get("benchmark_symbol"):
            benchmark_returns, benchmark_nav = self._load_benchmark(request, start_date, end_date)

        # 3. Generate or load signals
        strategy_type = request.get("strategy_type", "buy_and_hold")
        strategy = StrategyFactory.create(strategy_type)
        strategy_params = request.get("strategy_params", {})

        # Generate signals
        signals = strategy.generate_signals(prices, strategy_params)

        # 4. Build trading calendar
        trading_dates = self.calendar.get_trading_dates(prices)
        rebalance_freq = request.get("rebalance_frequency", request.get("frequency", "monthly"))
        rebalance_dates = self.calendar.get_rebalance_dates(trading_dates, rebalance_freq)

        # 5. Apply signal lag
        signal_lag = request.get("signal_lag", 1)

        # 6. Build target weights for each rebalance date
        constraints = request.get("constraints", {})
        if isinstance(constraints, dict):
            cash_asset = constraints.get("cash_asset", "CASH")
        else:
            cash_asset = constraints.cash_asset if hasattr(constraints, "cash_asset") else "CASH"

        target_weights_by_date = {}
        for rb_date in rebalance_dates:
            # Find the signal date (rb_date - signal_lag trading days)
            try:
                rb_idx = trading_dates.index(rb_date)
                signal_idx = rb_idx - signal_lag
                if signal_idx < 0:
                    skipped_rebalance_dates.append({
                        "date": str(rb_date.date()),
                        "reason": "Signal lag exceeds available history",
                    })
                    continue
                signal_date = trading_dates[signal_idx]
            except ValueError:
                skipped_rebalance_dates.append({
                    "date": str(rb_date.date()),
                    "reason": "Not a valid trading date",
                })
                continue

            # Generate weights from strategy
            weights = strategy.generate_target_weights(
                signals, signal_date, available_symbols,
                constraints if isinstance(constraints, dict) else constraints.__dict__,
            )

            # Apply constraints
            weights = self._apply_constraints(weights, constraints, cash_asset, available_symbols)

            if not weights.empty and weights.sum() > 0:
                target_weights_by_date[rb_date] = weights

        # 7. Simulate portfolio
        cost_model = TransactionCostModel()
        simulator = PortfolioSimulator(cost_model)
        cost_config = request.get("costs", {})
        if hasattr(cost_config, "model_dump"):
            cost_config = cost_config.model_dump()

        sim_result = simulator.simulate(
            prices=prices,
            target_weights_by_date=target_weights_by_date,
            rebalance_dates=rebalance_dates,
            initial_capital=request.get("initial_capital", 1_000_000),
            cost_config=cost_config,
            cash_asset=cash_asset,
        )

        # 8. Calculate metrics
        nav_series = sim_result["nav_series"]
        returns_series = sim_result["returns_series"]

        nav = pd.Series(
            {pd.to_datetime(r["date"]): r["nav"] for r in nav_series}
        )
        returns = pd.Series(
            {pd.to_datetime(r["date"]): r["return"] for r in returns_series}
        )

        risk_free_rate = request.get("risk_free_rate", 0.02)
        freq = request.get("frequency", "monthly")
        periods_per_year = 12 if freq == "monthly" else 252

        risk_metrics = self.metrics_service.calculate_absolute_metrics(
            returns, nav, risk_free_rate, periods_per_year
        )

        # Drawdown
        drawdown_series = self.metrics_service.calculate_drawdown_series(nav)

        # Relative metrics
        relative_metrics = {}
        if benchmark_returns is not None:
            relative_metrics = self.metrics_service.calculate_relative_metrics(
                returns, benchmark_returns, risk_free_rate, periods_per_year
            )

        # Annual and monthly returns
        annual_returns = self.metrics_service.calculate_annual_returns(returns, benchmark_returns)
        monthly_returns = self.metrics_service.calculate_monthly_returns(returns, benchmark_returns)

        # Turnover stats
        turnover_stats = self.metrics_service.calculate_turnover_stats(sim_result["turnover_series"])

        # 9. Attribution (simple asset contribution)
        attribution = self._calculate_attribution(sim_result["positions"], prices)

        # 10. Sensitivity analysis
        sensitivity_results = []
        if request.get("run_sensitivity") and request.get("sensitivity_config"):
            sens_config = request["sensitivity_config"]
            if isinstance(sens_config, dict) and sens_config.get("enabled"):
                try:
                    sensitivity_results = self.sensitivity_service.run_grid(
                        request,
                        sens_config.get("parameters", {}),
                        sens_config.get("max_grid_runs", 20),
                    )
                except Exception as e:
                    quality_warnings.append(f"敏感性分析失败: {str(e)}")

        # 11. Build summary
        strategy_type_name = {
            "buy_and_hold": "买入持有策略",
            "moving_average_timing": "均线择时策略",
            "momentum_rotation": "动量轮动策略",
            "factor_long_only": "因子多头策略",
            "macro_rotation": "宏观轮动策略",
            "event_driven": "事件驱动策略",
        }.get(strategy_type, strategy_type)

        summary = {
            "strategy_type": strategy_type,
            "strategy_type_name": strategy_type_name,
            "start_date": str(request["start_date"]),
            "end_date": str(request["end_date"]),
            "frequency": freq,
            "n_assets": len(available_symbols),
            "n_rebalance_dates": len(rebalance_dates),
            "initial_capital": request.get("initial_capital", 1_000_000),
            "final_nav": round(float(nav.iloc[-1]), 2) if len(nav) > 0 else None,
            "signal_lag": signal_lag,
            **risk_metrics,
            **relative_metrics,
            **turnover_stats,
            "total_transaction_cost": round(sum(t.get("total_cost", 0) for t in sim_result["trades"]), 4),
            "n_trades": len(sim_result["trades"]),
            "n_rebalances": turnover_stats.get("n_rebalances", 0),
        }

        # Build excess nav
        excess_nav = []
        if benchmark_nav and nav_series:
            bench_dict = {r["date"]: r["nav"] for r in benchmark_nav}
            for nav_item in nav_series:
                d = nav_item["date"]
                if d in bench_dict and bench_dict[d] > 0:
                    excess_val = nav_item["nav"] / nav_series[0]["nav"] * 1000 if nav_series else 1000
                    # Simple excess: strategy nav / benchmark nav * initial
                    s_nav = nav_item["nav"]
                    b_nav = bench_dict[d]
                    initial = request.get("initial_capital", 1_000_000)
                    excess_nav.append({
                        "date": d,
                        "nav": round(s_nav / b_nav * initial, 2),
                    })

        result = {
            "run_id": run_id,
            "status": "success",
            "summary": summary,
            "nav_series": nav_series,
            "benchmark_nav_series": benchmark_nav,
            "excess_nav_series": excess_nav,
            "returns_series": returns_series,
            "drawdown_series": drawdown_series,
            "risk_metrics": risk_metrics,
            "relative_metrics": relative_metrics,
            "annual_returns": annual_returns,
            "monthly_returns": monthly_returns,
            "positions": sim_result["positions"][:500],  # Limit for response size
            "trades": sim_result["trades"][:200],
            "turnover_series": sim_result["turnover_series"],
            "weight_history": sim_result["weight_history"],
            "attribution": attribution,
            "sensitivity_results": sensitivity_results,
            "quality_warnings": quality_warnings,
            "skipped_assets": skipped_assets,
            "skipped_rebalance_dates": skipped_rebalance_dates,
            "report_available": True,
        }

        return clean_nan_values(result)

    def _apply_constraints(self, weights: pd.Series, constraints, cash_asset: str, available_symbols: list) -> pd.Series:
        """Apply weight constraints."""
        if weights.empty:
            return weights

        if isinstance(constraints, dict):
            max_weight = constraints.get("max_weight", 0.6)
            min_weight = constraints.get("min_weight", 0.0)
            max_positions = constraints.get("max_positions")
        else:
            max_weight = getattr(constraints, "max_weight", 0.6)
            min_weight = getattr(constraints, "min_weight", 0.0)
            max_positions = getattr(constraints, "max_positions", None)

        # Remove cash from constraint application
        non_cash = weights.drop(cash_asset, errors="ignore")
        cash_w = weights.get(cash_asset, 0.0)

        # Apply max positions
        if max_positions and len(non_cash) > max_positions:
            non_cash = non_cash.nlargest(max_positions)

        # Apply min/max weight
        non_cash = non_cash.clip(lower=min_weight, upper=max_weight)

        # Renormalize non-cash weights
        if non_cash.sum() > 0:
            non_cash = non_cash / non_cash.sum() * (1.0 - cash_w)

        # Combine
        result = non_cash.copy()
        if cash_w > 0:
            result[cash_asset] = cash_w

        return result

    def _load_prices(self, request: dict) -> pd.DataFrame:
        """Load price data."""
        from ...core.config import settings

        if request.get("price_source") == "upload" and request.get("price_upload_id"):
            upload_path = Path(settings.UPLOAD_DIR) / f"{request['price_upload_id']}.csv"
            if upload_path.exists():
                df = pd.read_csv(upload_path)
                df["date"] = pd.to_datetime(df["date"])
                return df

        # Default: sample
        sample_path = Path(settings.SAMPLE_DATA_DIR) / "backtestlab_sample_prices.csv"
        if not sample_path.exists():
            raise ValueError("Sample prices file not found. Run generate_backtestlab_sample_data.py first.")
        df = pd.read_csv(sample_path)
        df["date"] = pd.to_datetime(df["date"])
        return df

    def _load_benchmark(self, request: dict, start_date, end_date) -> tuple:
        """Load benchmark data and compute returns."""
        from ...core.config import settings

        if request.get("benchmark_source") == "upload" and request.get("benchmark_upload_id"):
            upload_path = Path(settings.UPLOAD_DIR) / f"{request['benchmark_upload_id']}.csv"
            if upload_path.exists():
                df = pd.read_csv(upload_path)
                df["date"] = pd.to_datetime(df["date"])
                df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]
                returns = df.set_index("date")["close"].pct_change().dropna()
                nav = (1 + returns).cumprod() * request.get("initial_capital", 1_000_000)
                nav_records = [{"date": str(d.date()), "nav": round(float(v), 2)} for d, v in nav.items()]
                return returns, nav_records

        # Default: sample
        sample_path = Path(settings.SAMPLE_DATA_DIR) / "backtestlab_sample_benchmark.csv"
        if not sample_path.exists():
            return None, []

        df = pd.read_csv(sample_path)
        df["date"] = pd.to_datetime(df["date"])
        df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]

        if df.empty:
            return None, []

        returns = df.set_index("date")["close"].pct_change().dropna()
        nav = (1 + returns).cumprod() * request.get("initial_capital", 1_000_000)
        nav_records = [{"date": str(d.date()), "nav": round(float(v), 2)} for d, v in nav.items()]
        return returns, nav_records

    def _calculate_attribution(self, positions: list, prices: pd.DataFrame) -> list:
        """Calculate simple attribution by asset."""
        if not positions:
            return []

        pos_df = pd.DataFrame(positions)
        if pos_df.empty:
            return []

        # Group by symbol, sum weighted contributions
        attribution = []
        for sym, group in pos_df.groupby("symbol"):
            avg_weight = group["weight"].mean()
            # Calculate total contribution (simplified)
            total_value = group["market_value"].iloc[-1] - group["market_value"].iloc[0] if len(group) > 1 else 0
            attribution.append({
                "symbol": sym,
                "average_weight": round(float(avg_weight), 4),
                "total_contribution": round(float(total_value), 2),
            })

        # Normalize contributions
        total = sum(abs(a["total_contribution"]) for a in attribution)
        if total > 0:
            for a in attribution:
                a["contribution_pct"] = round(a["total_contribution"] / total, 4)

        return attribution

    def generate_report(self, results: dict) -> str:
        """Generate backtest report in Markdown."""
        summary = results.get("summary", {})
        risk = results.get("risk_metrics", {})
        relative = results.get("relative_metrics", {})
        annual = results.get("annual_returns", [])
        turnover = results.get("turnover_series", [])

        def fmt(val, pct=False, default="N/A"):
            if val is None:
                return default
            try:
                return f"{float(val):.2%}" if pct else f"{float(val):.4f}"
            except:
                return default

        report = f"""# 策略回测报告

**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. 研究摘要

策略类型: {summary.get('strategy_type_name', summary.get('strategy_type', 'N/A'))}
研究区间: {summary.get('start_date', 'N/A')} 至 {summary.get('end_date', 'N/A')}
数据频率: {summary.get('frequency', 'monthly')}
资产数量: {summary.get('n_assets', 0)}
调仓次数: {summary.get('n_rebalances', 0)}
信号滞后: {summary.get('signal_lag', 1)} 期
初始资金: {summary.get('initial_capital', 0):,.0f}

| 指标 | 值 |
|------|-----|
| 策略总收益 | {fmt(risk.get('total_return'), True)} |
| 策略年化收益 | {fmt(risk.get('annual_return'), True)} |
| 策略年化波动 | {fmt(risk.get('annual_volatility'), True)} |
| Sharpe | {fmt(risk.get('sharpe_ratio'))} |
| 最大回撤 | {fmt(risk.get('max_drawdown'), True)} |
| 基准总收益 | {fmt(relative.get('benchmark_total_return'), True)} |
| 超额收益 | {fmt(relative.get('excess_total_return'), True)} |
| 信息比率 | {fmt(relative.get('information_ratio'))} |
| 总交易成本 | {fmt(summary.get('total_transaction_cost'))} |
| 年化换手率 | {fmt(summary.get('annualized_turnover'))} |

---

## 2. 数据与参数说明

- **价格数据来源:** sample synthetic data
- **信号来源:** {summary.get('strategy_type', 'generated')}
- **基准:** BENCHMARK (60/40)
- **调仓频率:** {summary.get('frequency', 'monthly')}
- **信号滞后:** {summary.get('signal_lag', 1)} 期
- **交易成本:** commission + slippage

**注意:** 当前数据为 synthetic sample data，仅用于功能演示和模型验证，不能代表真实市场结论。

---

## 3. 策略逻辑说明

策略类型: {summary.get('strategy_type_name', 'N/A')}

该策略基于历史价格信号生成目标权重，并在每个调仓日进行调仓。

信号滞后处理: t 日信号在 t+{summary.get('signal_lag', 1)} 日或下一个调仓日生效，避免未来函数。

---

## 4. 年度收益

| 年份 | 策略收益 | 基准收益 | 超额收益 |
|------|---------|---------|---------|
"""
        for ar in annual:
            report += f"| {ar['year']} | {fmt(ar.get('strategy_return'), True)} | {fmt(ar.get('benchmark_return'), True)} | {fmt(ar.get('excess_return'), True)} |\n"

        report += """
---

## 5. 风险指标

| 指标 | 值 |
|------|-----|
| 年化收益 | {annual_return} |
| 年化波动 | {annual_volatility} |
| Sharpe | {sharpe} |
| Sortino | {sortino} |
| 最大回撤 | {max_drawdown} |
| VaR 95% | {var_95} |
| CVaR 95% | {cvar_95} |

---

## 6. 基准比较

| 指标 | 值 |
|------|-----|
| Alpha | {alpha} |
| Beta | {beta} |
| 信息比率 | {info_ratio} |
| 跟踪误差 | {tracking_error} |
| Up Capture | {up_capture} |
| Down Capture | {down_capture} |

---

## 7. 交易分析

| 指标 | 值 |
|------|-----|
| 总交易次数 | {n_trades} |
| 总交易成本 | {total_cost} |
| 年化换手率 | {annual_turnover} |

---

## 8. 风险与局限

- 历史回测不代表未来
- 可能存在过拟合
- 交易成本假设可能低估真实成本
- 未考虑真实流动性冲击
- 参数敏感性可能较高

---

## 9. 研究结论

基于样本内回测，{strategy_name} 在研究区间内的年化收益为 {annual_return}，最大回撤为 {max_drawdown}，Sharpe 为 {sharpe}。

**注意:** 以上分析仅基于 synthetic sample data，不能作为真实市场投资依据。

---

## 10. 风险声明

本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。
策略回测结果依赖历史数据、策略规则、参数设定和交易成本假设，不能保证未来表现。

---

*报告由 FinResearchOS BacktestLab 生成*
""".format(
            annual_return=fmt(risk.get('annual_return'), True),
            annual_volatility=fmt(risk.get('annual_volatility'), True),
            sharpe=fmt(risk.get('sharpe_ratio')),
            sortino=fmt(risk.get('sortino_ratio')),
            max_drawdown=fmt(risk.get('max_drawdown'), True),
            var_95=fmt(risk.get('var_95'), True),
            cvar_95=fmt(risk.get('cvar_95'), True),
            alpha=fmt(relative.get('alpha')),
            beta=fmt(relative.get('beta')),
            info_ratio=fmt(relative.get('information_ratio')),
            tracking_error=fmt(relative.get('tracking_error'), True),
            up_capture=fmt(relative.get('up_capture')),
            down_capture=fmt(relative.get('down_capture')),
            n_trades=summary.get('n_trades', 0),
            total_cost=fmt(summary.get('total_transaction_cost')),
            annual_turnover=fmt(summary.get('annualized_turnover')),
            strategy_name=summary.get('strategy_type_name', 'N/A'),
        )

        return report
