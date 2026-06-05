"""Main macro analysis engine"""
import uuid
import math
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional
from pathlib import Path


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

from .macro_transform import MacroTransformService
from .macro_score import MacroScoreService
from .macro_regime import MacroRegimeService
from .macro_asset_linkage import MacroAssetLinkageService
from .macro_rotation import MacroRotationService


class MacroAnalysisEngine:
    """Main macro analysis engine"""

    def __init__(self):
        self.transform_service = MacroTransformService()
        self.score_service = MacroScoreService()
        self.regime_service = MacroRegimeService()
        self.linkage_service = MacroAssetLinkageService()
        self.rotation_service = MacroRotationService()

    def run(self, request: dict) -> dict:
        """
        Run complete macro analysis.

        Args:
            request: Analysis request parameters

        Returns:
            Complete analysis results
        """
        run_id = f"macro_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        # Load data
        indicators, metadata, assets = self._load_data(request)

        # Filter indicators if specified
        if request.get("indicators"):
            indicators = indicators[indicators["indicator_code"].isin(request["indicators"])]

        # Filter by date range
        start_date = pd.to_datetime(request["start_date"])
        end_date = pd.to_datetime(request["end_date"])
        indicators = indicators[(indicators["date"] >= start_date) & (indicators["date"] <= end_date)]
        assets = assets[(assets["date"] >= start_date) & (assets["date"] <= end_date)]

        # Apply transforms
        transforms = request.get("transforms", ["zscore", "percentile_rank", "diff"])
        rolling_window = request.get("rolling_window", 36)
        transformed = self.transform_service.transform(indicators, transforms, rolling_window)

        # Calculate category scores
        score_method = request.get("score_method", "percentile")
        category_scores = self.score_service.calculate_category_scores(transformed, metadata, score_method)

        # Calculate macro score
        macro_scores = self.score_service.calculate_macro_score(category_scores)

        # Identify regimes
        regime_method = request.get("regime_method", "growth_inflation")
        if regime_method == "growth_inflation":
            regimes = self.regime_service.classify_growth_inflation_regime(category_scores)
        elif regime_method == "credit_liquidity":
            regimes = self.regime_service.classify_credit_liquidity_regime(category_scores)
        else:  # combined
            regimes = self.regime_service.classify_combined_regime(category_scores)

        # Calculate asset returns
        asset_horizons = request.get("asset_horizons", [1, 3, 6])
        asset_returns = self.linkage_service.calculate_asset_returns(assets, asset_horizons)

        # Calculate correlations
        correlation_method = request.get("correlation_method", "pearson")
        correlations = self.linkage_service.calculate_correlations(
            transformed, asset_returns, correlation_method, rolling_window
        )

        # Analyze asset performance by regime
        asset_perf_by_regime = self.linkage_service.analyze_asset_performance_by_regime(
            asset_returns, regimes
        )

        # Generate rotation signals
        rotation_signals = []
        if request.get("include_rotation_signal", True):
            # Get latest scores
            if not macro_scores.empty:
                latest_scores = macro_scores.iloc[-1].to_dict()
            else:
                latest_scores = {}

            # Get latest regime
            if not regimes.empty:
                latest_regime = regimes.iloc[-1].to_dict()
            else:
                latest_regime = {}

            rotation_signals = self.rotation_service.generate_signals(
                latest_scores, latest_regime, asset_perf_by_regime
            )

        # Quality warnings
        quality_warnings = self._generate_quality_warnings(indicators, metadata, transformed)

        # Summary
        def safe_float(val, default=None):
            """Safely convert to float, handling None and NaN."""
            if val is None:
                return default
            try:
                f = float(val)
                return f if not (f != f) else default  # Check for NaN
            except (TypeError, ValueError):
                return default

        last_score = macro_scores.iloc[-1] if not macro_scores.empty else {}
        last_regime = regimes.iloc[-1] if not regimes.empty else {}

        summary = {
            "start_date": str(request["start_date"]),
            "end_date": str(request["end_date"]),
            "frequency": request.get("frequency", "monthly"),
            "n_indicators": indicators["indicator_code"].nunique(),
            "n_assets": assets["asset_code"].nunique(),
            "n_observations": len(macro_scores),
            "current_macro_score": safe_float(last_score.get("macro_score")),
            "current_growth_score": safe_float(last_score.get("growth_score")),
            "current_inflation_score": safe_float(last_score.get("inflation_score")),
            "current_liquidity_score": safe_float(last_score.get("liquidity_score")),
            "current_credit_score": safe_float(last_score.get("credit_score")),
            "current_regime": last_regime.get("growth_inflation_regime", "unknown"),
            "data_coverage": safe_float(last_score.get("data_coverage"), 0.0),
        }

        # Convert DataFrames to list of dicts
        category_scores_list = category_scores.to_dict(orient="records") if not category_scores.empty else []
        macro_scores_list = macro_scores.to_dict(orient="records") if not macro_scores.empty else []
        regimes_list = regimes.to_dict(orient="records") if not regimes.empty else []
        asset_returns_list = asset_returns.to_dict(orient="records") if not asset_returns.empty else []

        # Limit indicator series for response
        indicator_series = []
        for code in indicators["indicator_code"].unique()[:20]:
            ind_data = indicators[indicators["indicator_code"] == code].tail(120)
            indicator_series.extend(ind_data.to_dict(orient="records"))

        # Limit transformed indicators for response
        transformed_list = []
        for code in transformed["indicator_code"].unique()[:20]:
            ind_data = transformed[transformed["indicator_code"] == code].tail(120)
            transformed_list.extend(ind_data.to_dict(orient="records"))

        result = {
            "run_id": run_id,
            "status": "success",
            "summary": summary,
            "indicator_series": indicator_series,
            "transformed_indicators": transformed_list,
            "category_scores": category_scores_list,
            "macro_score_series": macro_scores_list,
            "regime_series": regimes_list,
            "asset_returns": asset_returns_list,
            "macro_asset_correlations": correlations,
            "asset_performance_by_regime": asset_perf_by_regime,
            "rotation_signals": rotation_signals,
            "quality_warnings": quality_warnings,
            "report_available": True,
        }

        # Clean NaN values for JSON serialization
        return clean_nan_values(result)

    def _load_data(self, request: dict) -> tuple:
        """Load macro indicators, metadata, and asset prices."""
        from ...core.config import settings

        sample_dir = Path(settings.SAMPLE_DATA_DIR)

        # Load indicators
        if request.get("macro_source") == "sample":
            indicators_path = sample_dir / "macrolab_sample_indicators.csv"
            if not indicators_path.exists():
                raise ValueError("Sample macro indicators file not found")
            indicators = pd.read_csv(indicators_path)
        else:
            raise ValueError(f"Macro source {request.get('macro_source')} not supported yet")

        # Load metadata
        metadata_path = sample_dir / "macrolab_sample_indicator_metadata.csv"
        if metadata_path.exists():
            metadata = pd.read_csv(metadata_path)
        else:
            # Create basic metadata
            metadata = pd.DataFrame({
                "indicator_code": indicators["indicator_code"].unique(),
                "direction": "neutral",
            })

        # Load assets
        if request.get("asset_source") == "sample":
            assets_path = sample_dir / "macrolab_sample_assets.csv"
            if not assets_path.exists():
                raise ValueError("Sample asset prices file not found")
            assets = pd.read_csv(assets_path)
        else:
            raise ValueError(f"Asset source {request.get('asset_source')} not supported yet")

        # Parse dates
        indicators["date"] = pd.to_datetime(indicators["date"])
        assets["date"] = pd.to_datetime(assets["date"])

        return indicators, metadata, assets

    def _generate_quality_warnings(
        self,
        indicators: pd.DataFrame,
        metadata: pd.DataFrame,
        transformed: pd.DataFrame,
    ) -> list[str]:
        """Generate quality warnings."""
        warnings = []

        # Check data coverage
        n_indicators = indicators["indicator_code"].nunique()
        if n_indicators < 5:
            warnings.append(f"仅有 {n_indicators} 个宏观指标，分析结果可能不稳定")

        # Check date range
        date_range = indicators["date"].max() - indicators["date"].min()
        if date_range.days < 365 * 3:
            warnings.append("数据时间跨度不足3年，rolling z-score 可能不稳定")

        # Check missing metadata
        indicator_codes = set(indicators["indicator_code"].unique())
        metadata_codes = set(metadata["indicator_code"].unique()) if "indicator_code" in metadata.columns else set()
        missing_meta = indicator_codes - metadata_codes
        if missing_meta:
            warnings.append(f"以下指标缺少元数据，已使用默认 direction: {', '.join(missing_meta)}")

        # Check for NaN in transformed
        nan_ratio = transformed.isna().mean().mean()
        if nan_ratio > 0.1:
            warnings.append(f"转换后数据缺失率 {nan_ratio:.1%}，部分计算可能受影响")

        warnings.append("当前版本按指标日期对齐，未严格处理真实发布时间滞后")
        warnings.append("当前数据为 synthetic sample data，仅用于功能演示和模型验证")

        return warnings

    def generate_report(self, results: dict) -> str:
        """Generate macro analysis report in Markdown."""
        summary = results["summary"]
        regime_series = results.get("regime_series", [])
        rotation_signals = results.get("rotation_signals", [])

        # Get latest scores with formatting
        def format_score(val, default="N/A"):
            if val is None:
                return default
            try:
                return f"{float(val):.1f}"
            except (TypeError, ValueError):
                return default

        macro_score_str = format_score(summary.get("current_macro_score"))
        growth_score_str = format_score(summary.get("current_growth_score"))
        inflation_score_str = format_score(summary.get("current_inflation_score"))
        liquidity_score_str = format_score(summary.get("current_liquidity_score"))
        credit_score_str = format_score(summary.get("current_credit_score"))
        regime = summary.get("current_regime", "unknown")

        report = f"""# 宏观研究报告

**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. 研究摘要

本次宏观研究覆盖 {summary.get('n_indicators', 0)} 个宏观指标和 {summary.get('n_assets', 0)} 类资产，
研究区间为 {summary.get('start_date', 'N/A')} 至 {summary.get('end_date', 'N/A')}，
数据频率为 {summary.get('frequency', 'monthly')}。

当前宏观综合评分为 {macro_score_str}，
增长评分为 {growth_score_str}，
通胀评分为 {inflation_score_str}，
流动性评分为 {liquidity_score_str}，
信用评分为 {credit_score_str}。

模型将当前状态识别为 **{regime}**。

---

## 2. 数据说明

- **宏观数据来源:** sample synthetic data
- **资产数据来源:** sample synthetic data
- **指标数量:** {summary.get('n_indicators', 0)}
- **资产数量:** {summary.get('n_assets', 0)}
- **数据频率:** {summary.get('frequency', 'monthly')}
- **数据覆盖率:** {format_score(summary.get('data_coverage', 0))}%

**注意:** 当前数据为 synthetic sample data，仅用于功能演示和模型验证，不能代表真实市场结论。

---

## 3. 方法说明

### 指标标准化
- **z-score:** 基于全样本均值和标准差的标准化
- **rolling z-score:** 基于滚动窗口的标准化，避免未来函数
- **expanding percentile:** 使用 expanding window 计算历史分位数

### 宏观评分
- **category score:** 同类别指标得分的平均值
- **macro score:** 各类别评分的加权平均

### 周期识别
- **增长-通胀四象限:** 基于增长动能和通胀动能变化
- **信用-流动性状态:** 基于信用和流动性动能变化

---

## 4. 宏观评分与周期状态

| 指标 | 当前值 |
|------|--------|
| 宏观综合评分 | {macro_score_str} |
| 增长评分 | {growth_score_str} |
| 通胀评分 | {inflation_score_str} |
| 流动性评分 | {liquidity_score_str} |
| 信用评分 | {credit_score_str} |
| 当前状态 | {regime} |

---

## 5. 宏观轮动信号

"""

        if rotation_signals:
            for signal in rotation_signals:
                asset_class = signal.get("asset_class", "unknown")
                signal_type = signal.get("signal", "neutral")
                reason = signal.get("reason", "")
                score = signal.get("score", 0)

                signal_text = {"positive": "积极", "neutral": "中性", "negative": "谨慎"}.get(signal_type, "中性")
                report += f"### {asset_class.upper()}: {signal_text}\n\n"
                report += f"**评分:** {score:.1f}\n\n"
                report += f"**研究信号:** {reason}\n\n"
        else:
            report += "未生成轮动信号。\n\n"

        report += """---

## 6. 风险与局限

- 宏观数据发布时间滞后，当前版本未严格处理
- 数据修订问题未考虑
- 样本长度有限，统计结论可能不稳定
- 指标选择存在偏差
- 参数敏感性需要进一步检验
- 历史规律可能失效
- 大类资产指数构造问题
- 未考虑交易成本与实际可投资性

---

## 7. 研究结论

基于样本内宏观指标分析，当前宏观状态为 **{regime}**。
该判断基于增长、通胀、流动性、信用等维度的综合评分与动能分析。

**注意:** 以上分析仅基于 synthetic sample data，不能作为真实市场投资依据。

---

## 8. 风险声明

本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。
宏观模型结果依赖历史数据、指标选择、参数设定和模型假设，不能保证未来表现。

---

*报告由 FinResearchOS MacroLab 生成*
"""

        return report
