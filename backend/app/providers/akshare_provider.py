"""AKShare data provider - free alternative to Tushare"""
from datetime import date
from typing import Optional

import pandas as pd

from .base import BaseDataProvider


class AKShareProvider(BaseDataProvider):
    """Data provider using AKShare (free, no token required)"""

    def __init__(self):
        super().__init__("akshare")
        self._init_client()

    def _init_client(self):
        """Initialize AKShare client"""
        try:
            import akshare as ak
            self._ak = ak
            self._is_available = True
        except ImportError:
            self._is_available = False

    def get_ohlcv(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        **kwargs
    ) -> pd.DataFrame:
        """Get OHLCV data from AKShare"""
        if not self._is_available:
            raise RuntimeError("AKShare is not available. Install with: pip install akshare")

        try:
            # Determine market and format symbol
            ak_symbol = self._format_symbol(symbol)

            # Get stock daily data
            df = self._ak.stock_zh_a_hist(
                symbol=ak_symbol,
                period="daily",
                start_date=start_date.strftime("%Y%m%d"),
                end_date=end_date.strftime("%Y%m%d"),
                adjust="qfq"  # Forward adjusted
            )

            if df is None or df.empty:
                raise ValueError(f"No data returned for {symbol}")

            # Rename columns to standard format
            df = df.rename(columns={
                "日期": "date",
                "开盘": "open",
                "收盘": "close",
                "最高": "high",
                "最低": "low",
                "成交量": "volume",
                "成交额": "amount"
            })

            # Select standard columns
            cols = ["date", "open", "high", "low", "close", "volume", "amount"]
            available_cols = [c for c in cols if c in df.columns]
            df = df[available_cols]

            df = self.validate_dataframe(df)
            return df

        except Exception as e:
            raise RuntimeError(f"AKShare API error: {str(e)}")

    def _format_symbol(self, symbol: str) -> str:
        """Format symbol for AKShare"""
        # AKShare uses pure numeric codes like '600000'
        return symbol.split(".")[0] if "." in symbol else symbol

    def search_symbol(self, query: str) -> list[dict]:
        """Search for symbols using AKShare"""
        if not self._is_available:
            return []

        try:
            # Get stock list
            df = self._ak.stock_zh_a_spot_em()

            # Filter by query
            mask = (
                df["代码"].str.contains(query, case=False, na=False) |
                df["名称"].str.contains(query, case=False, na=False)
            )
            results = df[mask].head(20)

            return [
                {
                    "symbol": row["代码"],
                    "name": row["名称"],
                    "price": row.get("最新价", 0),
                    "source": "akshare"
                }
                for _, row in results.iterrows()
            ]
        except Exception:
            return []

    def get_index_data(
        self,
        symbol: str,
        start_date: date,
        end_date: date
    ) -> pd.DataFrame:
        """Get index data"""
        if not self._is_available:
            raise RuntimeError("AKShare is not available")

        try:
            df = self._ak.stock_zh_index_daily(symbol=f"sh{symbol}")

            df = df.rename(columns={
                "date": "date",
                "open": "open",
                "high": "high",
                "low": "low",
                "close": "close",
                "volume": "volume"
            })

            df["date"] = pd.to_datetime(df["date"])
            mask = (df["date"] >= pd.Timestamp(start_date)) & \
                   (df["date"] <= pd.Timestamp(end_date))
            df = df[mask].reset_index(drop=True)

            if "amount" not in df.columns:
                df["amount"] = df["close"] * df["volume"]

            return self.validate_dataframe(df)
        except Exception as e:
            raise RuntimeError(f"AKShare index API error: {str(e)}")
