"""Tests for factor definitions"""
import pytest
from app.services.analytics.factor_definitions import (
    FACTOR_REGISTRY,
    get_factor_list,
    get_factor_definition,
    FactorDefinition,
)


class TestFactorDefinitions:
    """Test suite for factor definitions"""

    def test_factor_registry_not_empty(self):
        """Factor registry should have factors"""
        assert len(FACTOR_REGISTRY) > 0

    def test_all_factors_have_required_fields(self):
        """All factors should have required fields"""
        for name, factor in FACTOR_REGISTRY.items():
            assert factor.name, f"Factor {name} missing name"
            assert factor.display_name, f"Factor {name} missing display_name"
            assert factor.category, f"Factor {name} missing category"
            assert factor.description, f"Factor {name} missing description"
            assert factor.formula, f"Factor {name} missing formula"
            assert factor.required_fields, f"Factor {name} missing required_fields"
            assert factor.default_direction in ["positive", "negative", "neutral"], \
                f"Factor {name} has invalid direction: {factor.default_direction}"

    def test_get_factor_list_returns_list(self):
        """get_factor_list should return a list of dicts"""
        factors = get_factor_list()
        assert isinstance(factors, list)
        assert len(factors) > 0
        for f in factors:
            assert isinstance(f, dict)
            assert "name" in f
            assert "display_name" in f

    def test_get_factor_definition_existing(self):
        """Should return definition for existing factor"""
        factor = get_factor_definition("momentum_20")
        assert factor is not None
        assert factor.name == "momentum_20"
        assert factor.category == "momentum"

    def test_get_factor_definition_nonexistent(self):
        """Should return None for nonexistent factor"""
        factor = get_factor_definition("nonexistent_factor")
        assert factor is None

    def test_momentum_factors_exist(self):
        """Momentum factors should exist"""
        assert "momentum_20" in FACTOR_REGISTRY
        assert "momentum_60" in FACTOR_REGISTRY
        assert "momentum_120" in FACTOR_REGISTRY

    def test_reversal_factors_exist(self):
        """Reversal factors should exist"""
        assert "reversal_5" in FACTOR_REGISTRY
        assert "reversal_20" in FACTOR_REGISTRY

    def test_volatility_factors_exist(self):
        """Volatility factors should exist"""
        assert "volatility_20" in FACTOR_REGISTRY
        assert "volatility_60" in FACTOR_REGISTRY

    def test_liquidity_factors_exist(self):
        """Liquidity factors should exist"""
        assert "turnover_proxy" in FACTOR_REGISTRY
        assert "amihud_illiquidity" in FACTOR_REGISTRY
        assert "volume_momentum_20" in FACTOR_REGISTRY

    def test_technical_factors_exist(self):
        """Technical factors should exist"""
        assert "ma_gap_20" in FACTOR_REGISTRY
        assert "ma_gap_60" in FACTOR_REGISTRY

    def test_at_least_12_factors(self):
        """Should have at least 12 factors"""
        assert len(FACTOR_REGISTRY) >= 12

    def test_factor_windows(self):
        """Factors with windows should have reasonable values"""
        for name, factor in FACTOR_REGISTRY.items():
            if factor.window is not None:
                assert factor.window > 0, f"Factor {name} has non-positive window"
                assert factor.window <= 252, f"Factor {name} has window > 252"
