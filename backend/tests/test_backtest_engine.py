"""Tests for BacktestLab engine."""
import pytest
from app.services.analytics.backtest_engine import BacktestEngine


class TestBacktestEngine:
    """Test backtest engine end-to-end."""

    def setup_method(self):
        self.engine = BacktestEngine()

    def test_buy_and_hold_sample(self):
        """Test buy and hold with sample data."""
        import os
        sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples", "backtestlab_sample_prices.csv")
        if not os.path.exists(sample_path):
            pytest.skip("Sample data not generated")

        result = self.engine.run({
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2016-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "initial_capital": 1000000,
            "risk_free_rate": 0.02,
            "costs": {"commission_rate": 0.0003, "slippage_rate": 0.0005},
        })

        assert result["status"] == "success"
        assert "run_id" in result
        assert "summary" in result
        assert len(result["nav_series"]) > 0
        assert result["summary"]["total_return"] is not None

    def test_momentum_rotation_sample(self):
        """Test momentum rotation with sample data."""
        import os
        sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples", "backtestlab_sample_prices.csv")
        if not os.path.exists(sample_path):
            pytest.skip("Sample data not generated")

        result = self.engine.run({
            "strategy_type": "momentum_rotation",
            "price_source": "sample",
            "start_date": "2016-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "initial_capital": 1000000,
            "risk_free_rate": 0.02,
            "strategy_params": {
                "lookback": 6,
                "top_n": 2,
                "safe_asset": "CASH",
                "require_positive_momentum": True,
            },
            "constraints": {
                "long_only": True,
                "max_weight": 0.6,
                "cash_asset": "CASH",
            },
            "costs": {"commission_rate": 0.0003, "slippage_rate": 0.0005},
        })

        assert result["status"] == "success"
        assert len(result["nav_series"]) > 0
        assert result["summary"]["strategy_type"] == "momentum_rotation"

    def test_result_has_risk_metrics(self):
        """Test that results include risk metrics."""
        import os
        sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples", "backtestlab_sample_prices.csv")
        if not os.path.exists(sample_path):
            pytest.skip("Sample data not generated")

        result = self.engine.run({
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })

        assert "risk_metrics" in result
        assert "sharpe_ratio" in result["risk_metrics"]
        assert "max_drawdown" in result["risk_metrics"]

    def test_result_has_trades(self):
        """Test that results include trades."""
        import os
        sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples", "backtestlab_sample_prices.csv")
        if not os.path.exists(sample_path):
            pytest.skip("Sample data not generated")

        result = self.engine.run({
            "strategy_type": "momentum_rotation",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "strategy_params": {"lookback": 3, "top_n": 2},
        })

        assert "trades" in result
        assert "turnover_series" in result

    def test_generate_report(self):
        """Test report generation."""
        import os
        sample_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples", "backtestlab_sample_prices.csv")
        if not os.path.exists(sample_path):
            pytest.skip("Sample data not generated")

        result = self.engine.run({
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })

        report = self.engine.generate_report(result)
        assert "策略回测报告" in report
        assert "Sharpe" in report
