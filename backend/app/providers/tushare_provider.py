"""Tushare data provider"""
from datetime import date
from typing import Optional

import pandas as pd

from .base import BaseDataProvider
from ..core.config import settings


class TushareProvider(BaseDataProvider):
    """Data provider using Tushare API"""

    def __init__(self):
        super().__init__("tushare")
        self._pro = None
        self._init_client()

    def _init_client(self):
        """Initialize Tushare client"""
        if not settings.TUSHARE_TOKEN:
            self._is_available = False
            return

        try:
            import tushare as ts
            ts.set_token(settings.TUSHARE_TOKEN)
            self._pro = ts.pro_api()
            self._is_available = True
        except ImportError:
            self._is_available = False
        except Exception:
            self._is_available = False

    def get_ohlcv(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        **kwargs
    ) -> pd.DataFrame:
        """Get OHLCV data from Tushare"""
        if not self._is_available:
            raise RuntimeError("Tushare is not available. Check TUSHARE_TOKEN.")

        # Format dates for Tushare API
        start_str = start_date.strftime("%Y%m%d")
        end_str = end_date.strftime("%Y%m%d")

        # Determine market and format symbol
        ts_code = self._format_symbol(symbol)

        try:
            # Get daily data
            df = self._pro.daily(
                ts_code=ts_code,
                start_date=start_str,
                end_date=end_str
            )

            if df is None or df.empty:
                raise ValueError(f"No data returned for {symbol}")

            # Rename columns to standard format
            df = df.rename(columns={
                "trade_date": "date",
                "vol": "volume"
            })

            # Select and reorder columns
            cols = ["date", "open", "high", "low", "close", "volume", "amount"]
            df = df[[c for c in cols if c in df.columns]]

            df = self.validate_dataframe(df)
            return df

        except Exception as e:
            raise RuntimeError(f"Tushare API error: {str(e)}")

    def _format_symbol(self, symbol: str) -> str:
        """Format symbol for Tushare API (e.g., '600000' -> '600000.SH')"""
        if "." in symbol:
            return symbol

        # Guess market based on symbol prefix
        if symbol.startswith("6"):
            return f"{symbol}.SH"
        elif symbol.startswith(("0", "3")):
            return f"{symbol}.SZ"
        elif symbol.startswith(("4", "8")):
            return f"{symbol}.BJ"
        else:
            return f"{symbol}.SH"  # Default to Shanghai

    def search_symbol(self, query: str) -> list[dict]:
        """Search for symbols using Tushare"""
        if not self._is_available:
            return []

        try:
            # Get stock basic info
            df = self._pro.stock_basic(
                exchange="",
                list_status="L",
                fields="ts_code,symbol,name,area,industry"
            )

            # Filter by query
            mask = (
                df["symbol"].str.contains(query, case=False, na=False) |
                df["name"].str.contains(query, case=False, na=False)
            )
            results = df[mask].head(20)

            return [
                {
                    "symbol": row["symbol"],
                    "ts_code": row["ts_code"],
                    "name": row["name"],
                    "industry": row.get("industry", ""),
                    "source": "tushare"
                }
                for _, row in results.iterrows()
            ]
        except Exception:
            return []

    def get_stock_list(self) -> pd.DataFrame:
        """Get list of all stocks"""
        if not self._is_available:
            raise RuntimeError("Tushare is not available")

        return self._pro.stock_basic(
            exchange="",
            list_status="L",
            fields="ts_code,symbol,name,area,industry,market,list_date"
        )
