"""Tests for BacktestLab transaction cost model."""
import pytest
from app.services.analytics.backtest_execution import TransactionCostModel


class TestTransactionCostModel:
    """Test transaction cost calculations."""

    def setup_method(self):
        self.model = TransactionCostModel()

    def test_buy_costs(self):
        """Test costs for buy trade."""
        costs = self.model.calculate_costs(
            trade_value=100000,
            trade_type="buy",
            commission_rate=0.0003,
            slippage_rate=0.0005,
            stamp_tax_rate=0.001,
        )
        assert costs["commission"] == 30.0
        assert costs["slippage"] == 50.0
        assert costs["stamp_tax"] == 0.0  # No stamp tax on buy
        assert costs["total_cost"] == 80.0

    def test_sell_costs_with_stamp_tax(self):
        """Test costs for sell trade with stamp tax."""
        costs = self.model.calculate_costs(
            trade_value=100000,
            trade_type="sell",
            commission_rate=0.0003,
            slippage_rate=0.0005,
            stamp_tax_rate=0.001,
        )
        assert costs["commission"] == 30.0
        assert costs["slippage"] == 50.0
        assert costs["stamp_tax"] == 100.0  # Stamp tax on sell
        assert costs["total_cost"] == 180.0

    def test_min_commission(self):
        """Test minimum commission."""
        costs = self.model.calculate_costs(
            trade_value=100,
            trade_type="buy",
            commission_rate=0.0003,
            slippage_rate=0.0005,
            min_commission=5.0,
        )
        assert costs["commission"] == 5.0  # Min commission applied

    def test_zero_trade_value(self):
        """Test zero trade value."""
        costs = self.model.calculate_costs(
            trade_value=0,
            trade_type="buy",
            commission_rate=0.0003,
            slippage_rate=0.0005,
        )
        assert costs["total_cost"] == 0.0
