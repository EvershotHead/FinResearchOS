"""Base data provider abstract class"""
from abc import ABC, abstractmethod
from datetime import date
from typing import Optional
import pandas as pd


class BaseDataProvider(ABC):
    """Abstract base class for data providers"""

    def __init__(self, name: str):
        self.name = name
        self._is_available = True

    @abstractmethod
    def get_ohlcv(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        **kwargs
    ) -> pd.DataFrame:
        """
        Get OHLCV data for a symbol

        Args:
            symbol: Asset symbol/ticker
            start_date: Start date
            end_date: End date

        Returns:
            DataFrame with columns: date, open, high, low, close, volume, amount
        """
        pass

    @abstractmethod
    def search_symbol(self, query: str) -> list[dict]:
        """
        Search for symbols

        Args:
            query: Search query

        Returns:
            List of symbol info dicts
        """
        pass

    def is_available(self) -> bool:
        """Check if this data provider is available"""
        return self._is_available

    def validate_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate and clean OHLCV DataFrame"""
        required_cols = ["date", "open", "high", "low", "close", "volume"]

        # Check required columns
        missing = [col for col in required_cols if col not in df.columns]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        # Ensure date is datetime
        df["date"] = pd.to_datetime(df["date"])

        # Sort by date
        df = df.sort_values("date").reset_index(drop=True)

        # Add amount if missing
        if "amount" not in df.columns:
            df["amount"] = df["close"] * df["volume"]

        # Basic data quality checks
        df = df.dropna(subset=["close"])
        df = df[df["close"] > 0]

        return df
