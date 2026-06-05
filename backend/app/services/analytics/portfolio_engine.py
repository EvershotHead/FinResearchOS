"""Main portfolio analysis engine."""
import uuid
import math
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional
from pathlib import Path

from .portfolio_core import PortfolioCoreService
from .portfolio_risk import PortfolioRiskService
from .portfolio_contribution import PortfolioContributionService
from .portfolio_optimization import PortfolioOptimizationService
from .portfolio_stress import PortfolioStressService
from .portfolio_macro import PortfolioMacroService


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


class PortfolioAnalysisEngine:
    """Main portfolio analysis engine."""

    def __init__(self):
        self.core_service = PortfolioCoreService()
        self.risk_service = PortfolioRiskService()
        self.contribution_service = PortfolioContributionService()
        self.optimization_service = PortfolioOptimizationService()
        self.stress_service = PortfolioStressService()
        self.macro_service = PortfolioMacroService()

    def run(self, request: dict) -> dict:
        """Run complete portfolio analysis."""
        run_id = f"portfolio_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        quality_warnings = []
        skipped_assets = []

        # Load portfolio holdings
        holdings = self._load_portfolio(request)

        # Validate weights
        holdings, validation = self.core_service.validate_weights(
            holdings,
            normalize_weights=request.get("normalize_weights", True),
            allow_short=request.get("allow_short", False),
            min_weight=request.get("min_weight", 0.0),
            max_weight=request.get("max_weight", 1.0),
        )
        quality_warnings.extend(validation.get("warnings", []))

        # Load prices
        prices = self._load_prices(request, holdings)

        # Filter by date range
        start_date = pd.to_datetime(request["start_date"])
        end_date = pd.to_datetime(request["end_date"])
        prices = prices[(prices["date"] >= start_date) & (prices["date"] <= end_date)]

        # Check for missing assets
        available_symbols = set(prices["symbol"].unique())
        requested_symbols = set(holdings["symbol"].tolist())
        missing = requested_symbols - available_symbols
        if missing:
            skipped_assets = [{"symbol": s, "reason": "Price data not found"} for s in missing]
            quality_warnings.append(f"以下资产缺少价格数据，已跳过: {', '.join(missing)}")
            holdings = holdings[holdings["symbol"].isin(available_symbols)]

        if holdings.empty:
            raise ValueError("No assets with valid price data")

        # Calculate asset returns
        return_type = request.get("return_type", "simple")
        asset_returns = self.core_service.calculate_asset_returns(prices, return_type)

        # Align returns
        aligned_returns = self.core_service.align_returns(asset_returns, method="inner_join")

        # Build weights series
        weights = pd.Series(holdings.set_index("symbol")["weight"])

        # Recalculate portfolio returns
        rebalance_method = request.get("rebalance_method", "fixed_weight_rebalanced")
        portfolio_returns = self.core_service.calculate_portfolio_returns(
            aligned_returns, weights, rebalance_method
        )

        # Calculate NAV
        nav = self.core_service.calculate_nav(portfolio_returns)

        # Calculate drawdown
        drawdown_df, drawdown_stats = self.core_service.calculate_drawdown(nav)

        # Risk metrics
        periods_per_year = 12 if request.get("frequency") == "monthly" else 252
        risk_metrics = self.risk_service.calculate_risk_metrics(
            portfolio_returns, nav, drawdown_stats,
            risk_free_rate=request.get("risk_free_rate", 0.02),
            periods_per_year=periods_per_year,
            confidence_levels=request.get("confidence_levels", [0.95, 0.99]),
        )

        # Rolling metrics
        rolling_window = request.get("rolling_window", 12)
        rolling_metrics = self.risk_service.calculate_rolling_metrics(
            portfolio_returns, rolling_window,
            risk_free_rate=request.get("risk_free_rate", 0.02),
            periods_per_year=periods_per_year,
        )

        # Correlation and covariance
        corr_method = request.get("correlation_method", "pearson")
        correlation_matrix = self.risk_service.calculate_correlation_matrix(aligned_returns, corr_method)
        covariance_matrix = self.risk_service.calculate_covariance_matrix(aligned_returns, periods_per_year)

        # Risk contributions
        asset_info = holdings[["symbol", "asset_name", "asset_class"]].copy() if "asset_name" in holdings.columns else None
        risk_contributions = self.contribution_service.calculate_risk_contributions(weights, covariance_matrix, asset_info)
        return_contributions = self.contribution_service.calculate_return_contributions(aligned_returns, weights, asset_info)

        # Optimization
        optimization_results = []
        if request.get("run_optimization", True):
            expected_returns = aligned_returns.mean() * periods_per_year
            opt_methods = request.get("optimization_methods", ["equal_weight", "minimum_variance", "maximum_sharpe", "risk_parity"])
            bounds = (request.get("min_weight", 0.0), request.get("max_weight", 1.0))

            for method in opt_methods:
                if method == "equal_weight":
                    result = self.optimization_service.equal_weight(len(weights))
                    result["weights"] = dict(zip(weights.index, result["weights"].values()))
                elif method == "minimum_variance":
                    result = self.optimization_service.minimum_variance(expected_returns, covariance_matrix, bounds)
                elif method == "maximum_sharpe":
                    result = self.optimization_service.maximum_sharpe(
                        expected_returns, covariance_matrix,
                        risk_free_rate=request.get("risk_free_rate", 0.02),
                        bounds=bounds,
                    )
                elif method == "risk_parity":
                    result = self.optimization_service.risk_parity(covariance_matrix, bounds)
                else:
                    continue
                optimization_results.append(result)

        # Stress tests
        stress_results = []
        if request.get("run_stress_test", True):
            scenario_ids = request.get("stress_scenarios", ["equity_crash", "stagflation_shock", "recession_shock"])
            stress_results = self.stress_service.run_scenarios(holdings, scenario_ids)

        # Macro regime analysis
        macro_regime_performance = []
        if request.get("include_macro_regime_analysis", True):
            macro_regimes = self._load_macro_regimes(request)
            if macro_regimes is not None:
                macro_regime_performance = self.macro_service.analyze_by_regime(portfolio_returns, macro_regimes)

        # Attribution
        attribution_results = self.contribution_service.calculate_asset_class_contributions(
            holdings, risk_contributions, return_contributions
        )

        # Summary
        portfolio_name = "Sample Portfolio"
        if "portfolio" in request and request["portfolio"]:
            portfolio_name = "User Portfolio"
        elif holdings["symbol"].iloc[0] in ["CSI300", "CGB10Y"]:
            portfolio_name = "样例多资产组合"

        summary = {
            "portfolio_name": portfolio_name,
            "start_date": str(request["start_date"]),
            "end_date": str(request["end_date"]),
            "frequency": request.get("frequency", "monthly"),
            "n_assets": len(holdings),
            "n_observations": len(portfolio_returns),
            "total_return": risk_metrics.get("total_return"),
            "annual_return": risk_metrics.get("annual_return"),
            "annual_volatility": risk_metrics.get("annual_volatility"),
            "sharpe_ratio": risk_metrics.get("sharpe_ratio"),
            "max_drawdown": risk_metrics.get("max_drawdown"),
            "var_95": risk_metrics.get("var_95"),
            "cvar_95": risk_metrics.get("cvar_95"),
        }

        # Convert DataFrames to records
        portfolio_nav_records = [{"date": str(d), "nav": float(v)} for d, v in nav.items()]
        portfolio_returns_records = [{"date": str(d), "return": float(v)} for d, v in portfolio_returns.items()]
        drawdown_records = drawdown_df.to_dict(orient="records") if not drawdown_df.empty else []
        rolling_records = rolling_metrics.to_dict(orient="records") if not rolling_metrics.empty else []

        # Correlation matrix
        corr_records = []
        if not correlation_matrix.empty:
            for i, row_name in enumerate(correlation_matrix.index):
                for j, col_name in enumerate(correlation_matrix.columns):
                    corr_records.append({
                        "asset_i": row_name,
                        "asset_j": col_name,
                        "correlation": round(float(correlation_matrix.iloc[i, j]), 4),
                    })

        # Covariance matrix
        cov_records = []
        if not covariance_matrix.empty:
            for i, row_name in enumerate(covariance_matrix.index):
                for j, col_name in enumerate(covariance_matrix.columns):
                    cov_records.append({
                        "asset_i": row_name,
                        "asset_j": col_name,
                        "covariance": round(float(covariance_matrix.iloc[i, j]), 6),
                    })

        # Asset returns summary
        asset_returns_summary = []
        for sym in aligned_returns.columns:
            ret = aligned_returns[sym]
            asset_returns_summary.append({
                "symbol": sym,
                "total_return": round(float((1 + ret).prod() - 1), 6),
                "annual_return": round(float(ret.mean() * periods_per_year), 6),
                "annual_volatility": round(float(ret.std() * np.sqrt(periods_per_year)), 6),
            })

        result = {
            "run_id": run_id,
            "status": "success",
            "summary": summary,
            "portfolio_nav": portfolio_nav_records,
            "portfolio_returns": portfolio_returns_records,
            "drawdown_series": drawdown_records,
            "risk_metrics": risk_metrics,
            "rolling_metrics": rolling_records,
            "asset_returns": asset_returns_summary,
            "correlation_matrix": corr_records,
            "covariance_matrix": cov_records,
            "risk_contributions": risk_contributions,
            "return_contributions": return_contributions,
            "stress_results": stress_results,
            "optimization_results": optimization_results,
            "macro_regime_performance": macro_regime_performance,
            "attribution_results": attribution_results,
            "quality_warnings": quality_warnings,
            "skipped_assets": skipped_assets,
            "report_available": True,
        }

        return clean_nan_values(result)

    def _load_portfolio(self, request: dict) -> pd.DataFrame:
        """Load portfolio holdings."""
        from ...core.config import settings

        if request.get("portfolio_source") == "manual" and request.get("portfolio"):
            records = [h.model_dump() if hasattr(h, 'model_dump') else h for h in request["portfolio"]]
            return pd.DataFrame(records)

        if request.get("portfolio_source") == "upload" and request.get("portfolio_upload_id"):
            upload_path = Path(settings.UPLOAD_DIR) / f"{request['portfolio_upload_id']}.csv"
            if upload_path.exists():
                return pd.read_csv(upload_path)

        # Default: sample
        sample_path = Path(settings.SAMPLE_DATA_DIR) / "portfoliolab_sample_portfolio.csv"
        if not sample_path.exists():
            raise ValueError("Sample portfolio file not found")
        return pd.read_csv(sample_path)

    def _load_prices(self, request: dict, holdings: pd.DataFrame) -> pd.DataFrame:
        """Load asset prices."""
        from ...core.config import settings

        if request.get("price_source") == "upload" and request.get("price_upload_id"):
            upload_path = Path(settings.UPLOAD_DIR) / f"{request['price_upload_id']}.csv"
            if upload_path.exists():
                df = pd.read_csv(upload_path)
                df["date"] = pd.to_datetime(df["date"])
                return df

        # Default: sample
        sample_path = Path(settings.SAMPLE_DATA_DIR) / "portfoliolab_sample_prices.csv"
        if not sample_path.exists():
            raise ValueError("Sample prices file not found")
        df = pd.read_csv(sample_path)
        df["date"] = pd.to_datetime(df["date"])
        return df

    def _load_macro_regimes(self, request: dict) -> Optional[pd.DataFrame]:
        """Load macro regime data."""
        from ...core.config import settings

        sample_path = Path(settings.SAMPLE_DATA_DIR) / "portfoliolab_sample_macro_regimes.csv"
        if sample_path.exists():
            df = pd.read_csv(sample_path)
            df["date"] = pd.to_datetime(df["date"])
            return df
        return None

    def generate_report(self, results: dict) -> str:
        """Generate portfolio analysis report in Markdown."""
        summary = results["summary"]
        risk = results.get("risk_metrics", {})
        contributions = results.get("risk_contributions", [])
        stress = results.get("stress_results", [])
        optimization = results.get("optimization_results", [])
        regime_perf = results.get("macro_regime_performance", [])

        def fmt(val, pct=False, default="N/A"):
            if val is None:
                return default
            try:
                return f"{float(val):.2%}" if pct else f"{float(val):.4f}"
            except:
                return default

        report = f"""# 组合风险分析报告

**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. 研究摘要

组合名称: {summary.get('portfolio_name', 'N/A')}
资产数量: {summary.get('n_assets', 0)}
研究区间: {summary.get('start_date', 'N/A')} 至 {summary.get('end_date', 'N/A')}
数据频率: {summary.get('frequency', 'monthly')}
观测数量: {summary.get('n_observations', 0)}

| 指标 | 值 |
|------|-----|
| 总收益 | {fmt(risk.get('total_return'), True)} |
| 年化收益 | {fmt(risk.get('annual_return'), True)} |
| 年化波动 | {fmt(risk.get('annual_volatility'), True)} |
| Sharpe | {fmt(risk.get('sharpe_ratio'))} |
| Sortino | {fmt(risk.get('sortino_ratio'))} |
| Calmar | {fmt(risk.get('calmar_ratio'))} |
| 最大回撤 | {fmt(risk.get('max_drawdown'), True)} |
| VaR 95% | {fmt(risk.get('var_95'), True)} |
| CVaR 95% | {fmt(risk.get('cvar_95'), True)} |

---

## 2. 组合与数据说明

- **组合来源:** {summary.get('portfolio_name', 'sample')}
- **资产数量:** {summary.get('n_assets', 0)}
- **数据频率:** {summary.get('frequency', 'monthly')}
- **再平衡方式:** fixed_weight_rebalanced

**注意:** 当前数据为 synthetic sample data，仅用于功能演示和模型验证，不能代表真实市场结论。

---

## 3. 方法说明

- 组合收益: 按目标权重每期再平衡
- 年化收益: 基于月度收益年化
- 年化波动: 月度标准差 × √12
- VaR: 历史模拟法
- CVaR: 超过VaR的条件期望损失

---

## 4. 风险贡献分析

| 资产 | 权重 | 风险贡献占比 |
|------|------|-------------|
"""
        for c in contributions:
            report += f"| {c.get('asset_name', c['symbol'])} | {c['weight']:.1%} | {c['risk_contribution_pct']:.1%} |\n"

        report += """
---

## 5. 压力测试

| 场景 | 组合冲击收益 | 最差资产 | 最佳资产 |
|------|-------------|---------|---------|
"""
        for s in stress:
            report += f"| {s['scenario_name']} | {s['portfolio_return']:.2%} | {s.get('worst_asset_contributor', 'N/A')} | {s.get('best_asset_contributor', 'N/A')} |\n"

        report += """
---

## 6. 组合优化结果

| 方法 | 期望收益 | 期望波动 | 期望Sharpe |
|------|---------|---------|-----------|
"""
        for o in optimization:
            report += f"| {o['method']} | {fmt(o.get('expected_return'), True)} | {fmt(o.get('expected_volatility'), True)} | {fmt(o.get('expected_sharpe'))} |\n"

        if regime_perf:
            report += """
---

## 7. 宏观状态下组合表现

| 状态 | 平均收益 | 波动率 | Sharpe | 最大回撤 | 观测数 |
|------|---------|--------|--------|---------|--------|
"""
            for r in regime_perf:
                report += f"| {r['regime']} | {fmt(r.get('mean_return'), True)} | {fmt(r.get('volatility'), True)} | {fmt(r.get('sharpe_like'))} | {fmt(r.get('max_drawdown'), True)} | {r['n_obs']} |\n"

        report += """
---

## 8. 风险与局限

- 历史收益不代表未来
- 协方差估计存在误差
- 优化对参数敏感
- 未考虑交易成本和流动性约束
- 压力测试场景为假设性情景

---

## 9. 研究结论

基于样本内分析，该组合在研究区间内的年化收益为 {annual_return}，最大回撤为 {max_drawdown}。
风险主要集中在 {top_risk_asset} 等资产。

**注意:** 以上分析仅基于 synthetic sample data，不能作为真实市场投资依据。

---

## 10. 风险声明

本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。
组合分析和优化结果依赖历史数据、参数设定和模型假设，不能保证未来表现。

---

*报告由 FinResearchOS PortfolioLab 生成*
""".format(
            annual_return=fmt(risk.get('annual_return'), True),
            max_drawdown=fmt(risk.get('max_drawdown'), True),
            top_risk_asset=contributions[0].get('asset_name', 'N/A') if contributions else 'N/A',
        )

        return report
