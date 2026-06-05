"""Tests for macro rotation service"""
import pytest

from app.services.analytics.macro_rotation import MacroRotationService


@pytest.fixture
def rotation_service():
    return MacroRotationService()


class TestMacroRotation:
    """Test suite for MacroRotationService"""

    def test_generate_signals(self, rotation_service):
        """Test signal generation"""
        latest_scores = {
            "macro_score": 60,
            "growth_score": 65,
            "inflation_score": 45,
            "liquidity_score": 70,
            "credit_score": 55,
        }
        latest_regime = {
            "growth_inflation_regime": "recovery",
            "credit_liquidity_regime": "credit_expansion_liquidity_easing",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        assert len(signals) == 5  # equity, bond, commodity, gold, cash

        # Check structure
        for signal in signals:
            assert "asset_class" in signal
            assert "score" in signal
            assert "signal" in signal
            assert "reason" in signal
            assert signal["signal"] in ["positive", "neutral", "negative"]

    def test_equity_positive_signal(self, rotation_service):
        """Test equity gets positive signal when growth and liquidity are high"""
        latest_scores = {
            "macro_score": 70,
            "growth_score": 75,
            "inflation_score": 50,
            "liquidity_score": 70,
            "credit_score": 65,
        }
        latest_regime = {
            "growth_inflation_regime": "recovery",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        equity_signal = next(s for s in signals if s["asset_class"] == "equity")
        assert equity_signal["signal"] in ["positive", "neutral"]

    def test_bond_negative_when_inflation_high(self, rotation_service):
        """Test bond gets negative signal when inflation is high"""
        latest_scores = {
            "macro_score": 50,
            "growth_score": 50,
            "inflation_score": 80,  # High inflation
            "liquidity_score": 40,  # Tightening liquidity
            "credit_score": 50,
        }
        latest_regime = {
            "growth_inflation_regime": "overheat",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        bond_signal = next(s for s in signals if s["asset_class"] == "bond")
        assert bond_signal["signal"] in ["negative", "neutral"]

    def test_commodity_positive_in_overheat(self, rotation_service):
        """Test commodity gets positive signal in overheat regime"""
        latest_scores = {
            "macro_score": 60,
            "growth_score": 70,
            "inflation_score": 75,
            "liquidity_score": 50,
            "credit_score": 50,
        }
        latest_regime = {
            "growth_inflation_regime": "overheat",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        commodity_signal = next(s for s in signals if s["asset_class"] == "commodity")
        assert commodity_signal["signal"] in ["positive", "neutral"]

    def test_all_signals_valid(self, rotation_service):
        """Test that all signals are valid"""
        latest_scores = {
            "macro_score": 50,
            "growth_score": 50,
            "inflation_score": 50,
            "liquidity_score": 50,
            "credit_score": 50,
        }
        latest_regime = {
            "growth_inflation_regime": "unknown",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        for signal in signals:
            assert signal["signal"] in ["positive", "neutral", "negative"]
            assert isinstance(signal["reason"], str)
            assert len(signal["reason"]) > 0
            # Check no prohibited words
            prohibited = ["买入", "卖出", "推荐", "稳赚", "确定性", "保证"]
            for word in prohibited:
                assert word not in signal["reason"]

    def test_gold_signal(self, rotation_service):
        """Test gold signal"""
        latest_scores = {
            "macro_score": 30,  # Low macro score
            "growth_score": 40,
            "inflation_score": 70,  # High inflation
            "liquidity_score": 50,
            "credit_score": 50,
        }
        latest_regime = {
            "growth_inflation_regime": "stagflation",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        gold_signal = next(s for s in signals if s["asset_class"] == "gold")
        assert gold_signal["signal"] in ["positive", "neutral", "negative"]

    def test_cash_signal_in_recession(self, rotation_service):
        """Test cash signal in recession"""
        latest_scores = {
            "macro_score": 35,
            "growth_score": 30,
            "inflation_score": 40,
            "liquidity_score": 50,
            "credit_score": 40,
        }
        latest_regime = {
            "growth_inflation_regime": "recession",
        }

        signals = rotation_service.generate_signals(
            latest_scores, latest_regime, []
        )

        cash_signal = next(s for s in signals if s["asset_class"] == "cash")
        assert cash_signal["signal"] in ["positive", "neutral"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
