"""Statistical tests for event study"""
import numpy as np
import pandas as pd
from typing import Optional


class EventStatistics:
    """Statistical tests for event study results"""

    def calculate_aar(self, ar_data: list[dict]) -> pd.DataFrame:
        """
        Calculate Average Abnormal Return (AAR) for each relative day.

        Args:
            ar_data: List of dicts with 'relative_day' and 'abnormal_return'

        Returns:
            DataFrame with AAR statistics per relative day
        """
        if not ar_data:
            return pd.DataFrame()

        # Combine all AR data
        rows = []
        for event_ar in ar_data:
            for i, (rel_day, ar) in enumerate(zip(event_ar["relative_days"], event_ar["abnormal_return"])):
                if ar is not None and not np.isnan(ar):
                    rows.append({"relative_day": rel_day, "ar": ar})

        if not rows:
            return pd.DataFrame()

        df = pd.DataFrame(rows)

        # Group by relative day
        results = []
        for rel_day, group in df.groupby("relative_day"):
            ar_values = group["ar"].values
            n = len(ar_values)
            mean_ar = float(np.mean(ar_values))
            std_ar = float(np.std(ar_values, ddof=1)) if n > 1 else 0

            t_stat = mean_ar / (std_ar / np.sqrt(n)) if std_ar > 0 and n > 0 else 0
            p_value = 2 * (1 - self._t_cdf(abs(t_stat), n - 1)) if n > 1 else 1.0

            results.append({
                "relative_day": int(rel_day),
                "aar": mean_ar,
                "n_events": n,
                "std": std_ar,
                "t_stat": float(t_stat),
                "p_value": float(p_value),
                "significant_10pct": p_value < 0.10,
                "significant_5pct": p_value < 0.05,
                "significant_1pct": p_value < 0.01,
            })

        return pd.DataFrame(results).sort_values("relative_day").reset_index(drop=True)

    def calculate_caar(self, aar_df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate Cumulative AAR (CAAR).

        Args:
            aar_df: DataFrame with AAR values

        Returns:
            DataFrame with CAAR values
        """
        if aar_df.empty:
            return pd.DataFrame()

        df = aar_df.copy()
        df = df.sort_values("relative_day")
        df["caar"] = df["aar"].cumsum()

        # Calculate CAAR statistics
        n = df["n_events"].iloc[0] if len(df) > 0 else 0
        results = []
        cumsum = 0
        for _, row in df.iterrows():
            cumsum += row["aar"]
            # Simplified t-stat for CAAR
            t_stat = row["t_stat"]  # Use AAR t-stat as approximation
            p_value = row["p_value"]

            results.append({
                "relative_day": int(row["relative_day"]),
                "caar": float(cumsum),
                "n_events": int(row["n_events"]),
                "t_stat": float(t_stat),
                "p_value": float(p_value),
            })

        return pd.DataFrame(results)

    def calculate_car_windows(
        self,
        ar_data: list[dict],
        car_windows: list[tuple[int, int]],
    ) -> list[dict]:
        """
        Calculate CAR for specified windows.

        Args:
            ar_data: List of event AR data
            car_windows: List of (start, end) tuples

        Returns:
            List of CAR window statistics
        """
        results = []

        for window_start, window_end in car_windows:
            car_values = []

            for event_ar in ar_data:
                rel_days = event_ar["relative_days"]
                ar_values = event_ar["abnormal_return"]

                # Sum AR within window
                car = 0
                count = 0
                for rel_day, ar in zip(rel_days, ar_values):
                    if window_start <= rel_day <= window_end and ar is not None and not np.isnan(ar):
                        car += ar
                        count += 1

                if count > 0:
                    car_values.append(car)

            if not car_values:
                continue

            car_values = np.array(car_values)
            n = len(car_values)
            mean_car = float(np.mean(car_values))
            median_car = float(np.median(car_values))
            std_car = float(np.std(car_values, ddof=1)) if n > 1 else 0

            t_stat = mean_car / (std_car / np.sqrt(n)) if std_car > 0 and n > 0 else 0
            p_value = 2 * (1 - self._t_cdf(abs(t_stat), n - 1)) if n > 1 else 1.0
            positive_ratio = float(np.mean(car_values > 0))

            # Sign test
            sign_test_result = self.sign_test(car_values)

            # Wilcoxon test
            wilcoxon_result = self.wilcoxon_test(car_values)

            results.append({
                "window": f"[{window_start}, {window_end}]",
                "mean_car": mean_car,
                "median_car": median_car,
                "std_car": std_car,
                "t_stat": float(t_stat),
                "p_value": float(p_value),
                "n_events": n,
                "positive_ratio": positive_ratio,
                "sign_test_p_value": sign_test_result.get("p_value"),
                "wilcoxon_p_value": wilcoxon_result.get("p_value"),
            })

        return results

    def calculate_car_distribution(
        self,
        ar_data: list[dict],
        window: tuple[int, int],
    ) -> dict:
        """
        Calculate CAR distribution statistics.

        Args:
            ar_data: List of event AR data
            window: (start, end) tuple

        Returns:
            Dictionary with distribution statistics
        """
        car_values = []

        for event_ar in ar_data:
            rel_days = event_ar["relative_days"]
            ar_values = event_ar["abnormal_return"]

            car = 0
            count = 0
            for rel_day, ar in zip(rel_days, ar_values):
                if window[0] <= rel_day <= window[1] and ar is not None and not np.isnan(ar):
                    car += ar
                    count += 1

            if count > 0:
                car_values.append(car)

        if not car_values:
            return {}

        car_values = np.array(car_values)
        n = len(car_values)

        return {
            "window": f"[{window[0]}, {window[1]}]",
            "mean": float(np.mean(car_values)),
            "std": float(np.std(car_values, ddof=1)) if n > 1 else 0,
            "min": float(np.min(car_values)),
            "max": float(np.max(car_values)),
            "median": float(np.median(car_values)),
            "q25": float(np.percentile(car_values, 25)),
            "q75": float(np.percentile(car_values, 75)),
            "skew": float(pd.Series(car_values).skew()),
            "kurtosis": float(pd.Series(car_values).kurtosis()),
            "n_positive": int(np.sum(car_values > 0)),
            "n_negative": int(np.sum(car_values < 0)),
            "positive_ratio": float(np.mean(car_values > 0)),
        }

    def sign_test(self, values: np.ndarray) -> dict:
        """
        Sign test for CAR values.

        Tests if positive CAR proportion significantly differs from 50%.

        Args:
            values: Array of CAR values

        Returns:
            Dictionary with test results
        """
        n = len(values)
        if n < 5:
            return {"p_value": None, "reason": "Too few observations"}

        n_positive = int(np.sum(values > 0))
        n_negative = int(np.sum(values < 0))
        n_nonzero = n_positive + n_negative

        if n_nonzero == 0:
            return {"p_value": None, "reason": "All values are zero"}

        # Binomial test approximation
        p_hat = n_positive / n_nonzero
        se = np.sqrt(0.25 / n_nonzero)
        z = (p_hat - 0.5) / se if se > 0 else 0
        p_value = 2 * (1 - self._norm_cdf(abs(z)))

        return {
            "positive_count": n_positive,
            "negative_count": n_negative,
            "positive_ratio": float(p_hat),
            "p_value": float(p_value),
        }

    def wilcoxon_test(self, values: np.ndarray) -> dict:
        """
        Wilcoxon signed-rank test for CAR values.

        Args:
            values: Array of CAR values

        Returns:
            Dictionary with test results
        """
        n = len(values)
        if n < 5:
            return {"p_value": None, "reason": "Too few observations"}

        try:
            # Check if scipy is available
            from scipy import stats as sp_stats
            statistic, p_value = sp_stats.wilcoxon(values)
            return {
                "statistic": float(statistic),
                "p_value": float(p_value),
            }
        except ImportError:
            # Fallback: approximate using normal distribution
            # Signed-rank test
            abs_values = np.abs(values)
            signs = np.sign(values)
            ranks = self._rankdata(abs_values)

            # W+ statistic
            w_plus = np.sum(ranks[signs > 0])

            # Expected value and variance under null
            n_nonzero = np.sum(signs != 0)
            if n_nonzero == 0:
                return {"p_value": None, "reason": "All values are zero"}

            e_w = n_nonzero * (n_nonzero + 1) / 4
            var_w = n_nonzero * (n_nonzero + 1) * (2 * n_nonzero + 1) / 24

            z = (w_plus - e_w) / np.sqrt(var_w) if var_w > 0 else 0
            p_value = 2 * (1 - self._norm_cdf(abs(z)))

            return {
                "statistic": float(w_plus),
                "p_value": float(p_value),
            }

    def bootstrap_ci(
        self,
        values: np.ndarray,
        n_bootstrap: int = 1000,
        confidence_level: float = 0.95,
        seed: int = 42,
    ) -> dict:
        """
        Bootstrap confidence interval for mean CAR.

        Args:
            values: Array of CAR values
            n_bootstrap: Number of bootstrap samples
            confidence_level: Confidence level
            seed: Random seed

        Returns:
            Dictionary with bootstrap results
        """
        n = len(values)
        if n < 5:
            return {"ci_lower": None, "ci_upper": None, "reason": "Too few observations"}

        rng = np.random.RandomState(seed)
        bootstrap_means = []

        for _ in range(n_bootstrap):
            sample = rng.choice(values, size=n, replace=True)
            bootstrap_means.append(np.mean(sample))

        bootstrap_means = np.array(bootstrap_means)
        alpha = 1 - confidence_level
        ci_lower = float(np.percentile(bootstrap_means, 100 * alpha / 2))
        ci_upper = float(np.percentile(bootstrap_means, 100 * (1 - alpha / 2)))

        return {
            "bootstrap_mean": float(np.mean(bootstrap_means)),
            "ci_lower": ci_lower,
            "ci_upper": ci_upper,
            "n_bootstrap": n_bootstrap,
            "confidence_level": confidence_level,
        }

    def _t_cdf(self, t: float, df: int) -> float:
        """Approximate t-distribution CDF"""
        # Use normal approximation for large df
        if df > 30:
            return self._norm_cdf(t)

        # Approximation for smaller df
        x = df / (df + t * t)
        if t >= 0:
            return 1 - 0.5 * x ** (df / 2)
        else:
            return 0.5 * x ** (df / 2)

    def _norm_cdf(self, x: float) -> float:
        """Approximate standard normal CDF"""
        return 0.5 * (1 + self._erf(x / np.sqrt(2)))

    def _erf(self, x: float) -> float:
        """Approximate error function"""
        sign = 1 if x >= 0 else -1
        x = abs(x)

        t = 1.0 / (1.0 + 0.3275911 * x)
        y = 1.0 - (
            ((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592
        ) * t * np.exp(-x * x)

        return sign * y

    def _rankdata(self, data: np.ndarray) -> np.ndarray:
        """Simple rank data implementation"""
        n = len(data)
        ranks = np.zeros(n)
        sorted_indices = np.argsort(data)

        for rank, idx in enumerate(sorted_indices, 1):
            ranks[idx] = rank

        return ranks
