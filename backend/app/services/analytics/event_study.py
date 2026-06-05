"""Main event study engine"""
import uuid
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional
from pathlib import Path

from .event_alignment import TradingDayAligner
from .event_models import EventStudyModels
from .event_statistics import EventStatistics


class EventStudyEngine:
    """Main event study engine"""

    def __init__(self):
        self.aligner = TradingDayAligner()
        self.models = EventStudyModels()
        self.stats = EventStatistics()

    def run(self, request: dict) -> dict:
        """
        Run complete event study.

        Args:
            request: Event study request parameters

        Returns:
            Complete event study results
        """
        run_id = f"event_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"

        # Load data
        events, prices, benchmark = self._load_data(request)

        # Validate events
        events = self._validate_events(events)

        # Align event dates
        trading_days = pd.to_datetime(benchmark["date"].unique())
        adjustment = request.get("event_date_adjustment", "next_trading_day")
        events = self.aligner.align(events, trading_days, adjustment)

        # Build event panels
        event_window = request.get("event_window", (-5, 5))
        estimation_window = request.get("estimation_window", (-120, -20))
        panels, skipped = self.aligner.build_event_panel(
            events, prices, benchmark, event_window, estimation_window
        )

        # Run model for each event
        model_name = request.get("model", "market_model")
        min_obs = request.get("min_estimation_obs", 30)
        event_results = []
        ar_data = []
        model_diagnostics = []

        for panel in panels:
            result = self._process_event(panel, model_name, min_obs)
            if result["status"] == "success":
                event_results.append(result)
                ar_data.append(result["ar_data"])
                model_diagnostics.append(result["diagnostics"])
            else:
                skipped.append({
                    "event_id": panel["event_id"],
                    "symbol": panel["symbol"],
                    "event_date": panel["event_date"],
                    "reason": result["reason"],
                })

        # Calculate AAR and CAAR
        aar_df = self.stats.calculate_aar(ar_data)
        caar_df = self.stats.calculate_caar(aar_df)

        # Calculate CAR windows
        car_windows = request.get("car_windows", [(-1, 1), (-3, 3), (-5, 5), (0, 1), (0, 3), (0, 5)])
        car_summary = self.stats.calculate_car_windows(ar_data, car_windows)

        # Calculate CAR distribution
        car_distributions = []
        for window in car_windows:
            dist = self.stats.calculate_car_distribution(ar_data, window)
            if dist:
                car_distributions.append(dist)

        # Group analysis
        group_by = request.get("group_by", ["event_type", "industry"])
        group_results = self._analyze_groups(event_results, events, group_by, car_windows)

        # Quality warnings
        quality_warnings = self._generate_quality_warnings(events, skipped, panels)

        # Summary
        symbols_used = list(set(r["symbol"] for r in event_results))
        summary = {
            "model": model_name,
            "benchmark_symbol": request.get("benchmark_symbol", "SAMPLE_INDEX"),
            "estimation_window": list(estimation_window),
            "event_window": list(event_window),
            "n_events_requested": len(panels) + len(skipped),
            "n_events_used": len(event_results),
            "n_events_skipped": len(skipped),
            "n_symbols": len(symbols_used),
            "start_date": str(events["event_date"].min()) if not events.empty else "N/A",
            "end_date": str(events["event_date"].max()) if not events.empty else "N/A",
        }

        # Format event-level results
        event_level_results = []
        for result in event_results:
            event_level_results.append({
                "event_id": result["event_id"],
                "symbol": result["symbol"],
                "event_date": result["event_date"],
                "adjusted_event_date": result["adjusted_event_date"],
                "event_type": result["event_type"],
                "industry": result.get("industry"),
                "market_cap_group": result.get("market_cap_group"),
                "car_windows": result.get("car_windows", {}),
                "model_alpha": result.get("model_alpha"),
                "model_beta": result.get("model_beta"),
                "model_r_squared": result.get("model_r_squared"),
                "status": "success",
            })

        return {
            "run_id": run_id,
            "status": "success",
            "summary": summary,
            "aar_series": aar_df.to_dict(orient="records") if not aar_df.empty else [],
            "caar_series": caar_df.to_dict(orient="records") if not caar_df.empty else [],
            "car_summary": car_summary,
            "car_distribution": car_distributions,
            "event_level_results": event_level_results,
            "group_results": group_results,
            "model_diagnostics": model_diagnostics,
            "quality_warnings": quality_warnings,
            "skipped_events": skipped,
            "report_available": True,
        }

    def _load_data(self, request: dict) -> tuple:
        """Load events, prices, and benchmark data"""
        from ...core.config import settings

        data_source = request.get("data_source", "sample")
        sample_dir = Path(settings.SAMPLE_DATA_DIR)

        if data_source == "sample":
            events_path = sample_dir / "eventlab_sample_events.csv"
            prices_path = sample_dir / "eventlab_sample_prices.csv"
            benchmark_path = sample_dir / "eventlab_sample_benchmark.csv"

            if not all(p.exists() for p in [events_path, prices_path, benchmark_path]):
                raise ValueError("Sample data files not found")

            events = pd.read_csv(events_path)
            prices = pd.read_csv(prices_path)
            benchmark = pd.read_csv(benchmark_path)
        else:
            raise ValueError(f"Data source {data_source} not supported yet")

        # Parse dates
        events["event_date"] = pd.to_datetime(events["event_date"])
        prices["date"] = pd.to_datetime(prices["date"])
        benchmark["date"] = pd.to_datetime(benchmark["date"])

        return events, prices, benchmark

    def _validate_events(self, events: pd.DataFrame) -> pd.DataFrame:
        """Validate and clean events"""
        required_cols = ["symbol", "event_date"]
        missing = [c for c in required_cols if c not in events.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        # Drop duplicates
        if "event_type" in events.columns:
            events = events.drop_duplicates(subset=["symbol", "event_date", "event_type"], keep="first")
        else:
            events = events.drop_duplicates(subset=["symbol", "event_date"], keep="first")

        return events

    def _process_event(self, panel: dict, model_name: str, min_obs: int) -> dict:
        """Process a single event"""
        panel_data = pd.DataFrame(panel["panel_data"])

        if panel_data.empty:
            return {"status": "error", "reason": "No panel data"}

        # Split into estimation and event windows
        estimation_data = panel_data[panel_data["window"] == "estimation"]
        event_data = panel_data[panel_data["window"] == "event"]

        if estimation_data.empty or event_data.empty:
            return {"status": "error", "reason": "Missing estimation or event data"}

        # Run model
        if model_name == "mean_adjusted":
            model_result = self.models.estimate_mean_adjusted(estimation_data, event_data)
        elif model_name == "market_adjusted":
            model_result = self.models.estimate_market_adjusted(estimation_data, event_data)
        elif model_name == "market_model":
            model_result = self.models.estimate_market_model(estimation_data, event_data, min_obs)
        else:
            return {"status": "error", "reason": f"Unknown model: {model_name}"}

        if model_result["status"] != "success":
            return {"status": "error", "reason": model_result["reason"]}

        # Calculate CAR for different windows
        ar_data = {
            "event_id": panel["event_id"],
            "symbol": panel["symbol"],
            "relative_days": model_result["relative_days"],
            "abnormal_return": model_result["abnormal_return"],
        }

        car_windows = {}
        for window in [(-1, 1), (-3, 3), (-5, 5), (0, 1), (0, 3), (0, 5)]:
            car = 0
            count = 0
            for rel_day, ar in zip(model_result["relative_days"], model_result["abnormal_return"]):
                if window[0] <= rel_day <= window[1] and ar is not None and not np.isnan(ar):
                    car += ar
                    count += 1
            car_windows[f"car_{window[0]}_{window[1]}"] = car if count > 0 else None

        return {
            "status": "success",
            "event_id": panel["event_id"],
            "symbol": panel["symbol"],
            "event_date": panel["event_date"],
            "adjusted_event_date": panel["adjusted_event_date"],
            "event_type": panel["event_type"],
            "industry": panel.get("industry"),
            "market_cap_group": panel.get("market_cap_group"),
            "ar_data": ar_data,
            "car_windows": car_windows,
            "model_alpha": model_result.get("alpha"),
            "model_beta": model_result.get("beta"),
            "model_r_squared": model_result.get("r_squared"),
            "diagnostics": {
                "event_id": panel["event_id"],
                "model": model_name,
                "status": "success",
                "n_estimation_obs": model_result.get("n_estimation_obs"),
            },
        }

    def _analyze_groups(
        self,
        event_results: list,
        events: pd.DataFrame,
        group_by: list[str],
        car_windows: list[tuple[int, int]],
    ) -> list[dict]:
        """Analyze groups of events"""
        if not event_results:
            return []

        results = []
        event_df = pd.DataFrame(event_results)

        for group_field in group_by:
            if group_field not in event_df.columns:
                continue

            for group_value, group_data in event_df.groupby(group_field):
                if pd.isna(group_value):
                    continue

                for window in car_windows:
                    window_key = f"car_{window[0]}_{window[1]}"
                    car_values = []
                    for _, row in group_data.iterrows():
                        car = row.get("car_windows", {}).get(window_key)
                        if car is not None:
                            car_values.append(car)

                    if len(car_values) < 2:
                        continue

                    car_values = np.array(car_values)
                    n = len(car_values)
                    mean_car = float(np.mean(car_values))
                    std_car = float(np.std(car_values, ddof=1)) if n > 1 else 0
                    t_stat = mean_car / (std_car / np.sqrt(n)) if std_car > 0 else 0
                    p_value = 2 * (1 - self.stats._t_cdf(abs(t_stat), n - 1)) if n > 1 else 1.0

                    results.append({
                        "group_field": group_field,
                        "group_value": str(group_value),
                        "window": f"[{window[0]}, {window[1]}]",
                        "n_events": n,
                        "mean_car": mean_car,
                        "median_car": float(np.median(car_values)),
                        "std_car": std_car,
                        "t_stat": float(t_stat),
                        "p_value": float(p_value),
                        "positive_ratio": float(np.mean(car_values > 0)),
                    })

        return results

    def _generate_quality_warnings(
        self,
        events: pd.DataFrame,
        skipped: list,
        panels: list,
    ) -> list[str]:
        """Generate quality warnings"""
        warnings = []

        if skipped:
            warnings.append(f"{len(skipped)} events were skipped due to insufficient data")

        # Check for non-trading day adjustments
        if "adjustment_method" in events.columns:
            adjusted = events[events["adjustment_method"] != "none"]
            if len(adjusted) > 0:
                warnings.append(f"{len(adjusted)} event dates were adjusted to trading days")

        # Check for overlapping events
        if len(panels) > 1:
            for i in range(len(panels)):
                for j in range(i + 1, len(panels)):
                    if panels[i]["symbol"] == panels[j]["symbol"]:
                        date_i = pd.to_datetime(panels[i]["adjusted_event_date"])
                        date_j = pd.to_datetime(panels[j]["adjusted_event_date"])
                        if abs((date_i - date_j).days) < 11:
                            warnings.append(
                                f"Overlapping events detected for {panels[i]['symbol']}"
                            )
                            break

        return warnings

    def generate_report(self, results: dict) -> str:
        """Generate event study report in Markdown"""
        summary = results["summary"]
        aar_series = results.get("aar_series", [])
        car_summary = results.get("car_summary", [])
        group_results = results.get("group_results", [])

        report = f"""# 事件研究报告

**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 1. 研究摘要

| 项目 | 值 |
|------|-----|
| 模型 | {summary.get('model', 'N/A')} |
| 基准指数 | {summary.get('benchmark_symbol', 'N/A')} |
| 估计窗口 | {summary.get('estimation_window', 'N/A')} |
| 事件窗口 | {summary.get('event_window', 'N/A')} |
| 事件总数 | {summary.get('n_events_requested', 0)} |
| 有效事件数 | {summary.get('n_events_used', 0)} |
| 跳过事件数 | {summary.get('n_events_skipped', 0)} |
| 股票数量 | {summary.get('n_symbols', 0)} |

---

## 2. 方法说明

本研究采用事件研究法(Event Study)，通过以下步骤分析事件对资产价格的影响：

1. **估计窗口**: 使用事件日前的数据估计正常收益模型
2. **事件窗口**: 计算事件前后的异常收益
3. **异常收益 (AR)**: 实际收益与正常收益之差
4. **累计异常收益 (CAR)**: 事件窗口内AR的累计值
5. **平均异常收益 (AAR)**: 所有事件在各相对交易日的平均AR
6. **累计平均异常收益 (CAAR)**: AAR的累计值

---

## 3. AAR 结果

| 相对交易日 | AAR | t统计量 | p值 | 显著性 |
|-----------|-----|---------|-----|--------|
"""

        for item in aar_series:
            sig = "***" if item.get("significant_1pct") else "**" if item.get("significant_5pct") else "*" if item.get("significant_10pct") else ""
            report += f"| {item['relative_day']} | {item['aar']:.4f} | {item['t_stat']:.2f} | {item['p_value']:.4f} | {sig} |\n"

        report += """
---

## 4. CAR 窗口分析

| 窗口 | 均值 | 中位数 | 标准差 | t统计量 | p值 | 正比例 |
|------|------|--------|--------|---------|-----|--------|
"""

        for item in car_summary:
            report += f"| {item['window']} | {item['mean_car']:.4f} | {item['median_car']:.4f} | {item['std_car']:.4f} | {item['t_stat']:.2f} | {item['p_value']:.4f} | {item['positive_ratio']:.2%} |\n"

        report += """
---

## 5. 分组分析

"""

        if group_results:
            report += "| 分组字段 | 分组值 | 窗口 | 事件数 | 均值CAR | t统计量 | p值 |\n"
            report += "|---------|--------|------|--------|---------|---------|-----|\n"
            for item in group_results:
                report += f"| {item['group_field']} | {item['group_value']} | {item['window']} | {item['n_events']} | {item['mean_car']:.4f} | {item['t_stat']:.2f} | {item['p_value']:.4f} |\n"
        else:
            report += "无分组数据\n"

        report += """
---

## 6. 研究局限

- 样本量可能限制统计检验的效力
- 事件日期精确性可能影响结果
- 模型假设可能不完全成立
- 未考虑交易成本和市场冲击

---

## 7. 风险声明

本系统仅用于金融研究、学习、数据分析和模型实验，不构成任何投资建议。事件研究结果依赖历史样本、事件定义、窗口参数和模型假设，不能保证未来表现。

---

*报告由 FinResearchOS EventLab 生成*
"""

        return report
