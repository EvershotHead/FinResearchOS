"""CSV file data provider"""
import os
from datetime import date
from pathlib import Path
from typing import Optional

import pandas as pd

from .base import BaseDataProvider
from ..core.config import settings


class CSVProvider(BaseDataProvider):
    """Data provider that reads from CSV files"""

    def __init__(self):
        super().__init__("csv")
        self.data_dir = Path(settings.DATA_DIR)
        self.sample_dir = Path(settings.SAMPLE_DATA_DIR)
        self.upload_dir = Path(settings.UPLOAD_DIR)

        # Create directories if they don't exist
        for d in [self.data_dir, self.sample_dir, self.upload_dir]:
            d.mkdir(parents=True, exist_ok=True)

    def get_ohlcv(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        **kwargs
    ) -> pd.DataFrame:
        """Read OHLCV data from CSV file"""
        csv_path = self._find_csv(symbol)

        if csv_path is None:
            raise FileNotFoundError(f"No CSV file found for symbol: {symbol}")

        df = pd.read_csv(csv_path)
        df = self.validate_dataframe(df)

        # Filter by date range
        mask = (df["date"] >= pd.Timestamp(start_date)) & \
               (df["date"] <= pd.Timestamp(end_date))
        df = df[mask].reset_index(drop=True)

        return df

    def _find_csv(self, symbol: str) -> Optional[Path]:
        """Find CSV file for a symbol, checking multiple locations"""
        # Check various possible filenames and locations
        possible_paths = [
            self.upload_dir / f"{symbol}.csv",
            self.data_dir / f"{symbol}.csv",
            self.sample_dir / f"{symbol}.csv",
            self.upload_dir / f"{symbol.upper()}.csv",
            self.data_dir / f"{symbol.upper()}.csv",
            self.sample_dir / f"{symbol.upper()}.csv",
            # Generic sample file
            self.sample_dir / "sample_ohlcv.csv",
        ]

        for path in possible_paths:
            if path.exists():
                return path
        return None

    def search_symbol(self, query: str) -> list[dict]:
        """Search for available CSV symbols"""
        results = []

        for csv_dir in [self.upload_dir, self.data_dir, self.sample_dir]:
            if not csv_dir.exists():
                continue
            for f in csv_dir.glob("*.csv"):
                symbol = f.stem
                if query.lower() in symbol.lower():
                    results.append({
                        "symbol": symbol,
                        "name": symbol,
                        "source": "csv",
                        "path": str(f)
                    })

        return results

    def save_csv(self, symbol: str, df: pd.DataFrame) -> str:
        """Save a DataFrame as CSV"""
        df = self.validate_dataframe(df)
        output_path = self.upload_dir / f"{symbol}.csv"
        df.to_csv(output_path, index=False)
        return str(output_path)

    def upload_csv(self, file_content: bytes, filename: str) -> dict:
        """Upload and save a CSV file"""
        # Validate filename
        symbol = Path(filename).stem
        output_path = self.upload_dir / f"{symbol}.csv"

        # Save file
        with open(output_path, "wb") as f:
            f.write(file_content)

        # Validate the CSV
        try:
            df = pd.read_csv(output_path)
            df = self.validate_dataframe(df)
            return {
                "success": True,
                "symbol": symbol,
                "rows": len(df),
                "path": str(output_path)
            }
        except Exception as e:
            # Remove invalid file
            output_path.unlink(missing_ok=True)
            return {
                "success": False,
                "error": str(e)
            }

    def get_data_quality(self, symbol: str) -> dict:
        """Check data quality for a CSV file"""
        csv_path = self._find_csv(symbol)
        if csv_path is None:
            return {"error": f"No CSV file found for symbol: {symbol}"}

        df = pd.read_csv(csv_path)

        quality = {
            "symbol": symbol,
            "file": str(csv_path),
            "total_rows": len(df),
            "columns": list(df.columns),
            "missing_values": {k: int(v) for k, v in df.isnull().sum().items()},
            "date_range": None,
            "valid_rows": len(df),
            "issues": []
        }

        # Date range check (if 'date' column exists)
        if "date" in df.columns:
            try:
                df["date"] = pd.to_datetime(df["date"])
                quality["date_range"] = {
                    "start": str(df["date"].min()),
                    "end": str(df["date"].max())
                }
                # Check for gaps in dates
                date_diff = df["date"].diff()
                large_gaps = date_diff[date_diff > pd.Timedelta(days=5)]
                if len(large_gaps) > 0:
                    quality["issues"].append(f"Found {len(large_gaps)} date gaps > 5 days")
            except Exception:
                quality["issues"].append("Could not parse date column")

        # OHLCV-specific checks (only if columns exist)
        ohlcv_cols = ["open", "high", "low", "close"]
        if all(col in df.columns for col in ohlcv_cols):
            try:
                df_clean = self.validate_dataframe(df)
                quality["valid_rows"] = len(df_clean)
                for col in ohlcv_cols:
                    neg_count = int((df[col] < 0).sum())
                    if neg_count > 0:
                        quality["issues"].append(f"Found {neg_count} negative {col} values")
            except Exception as e:
                quality["issues"].append(str(e))

        # Generic null checks
        total_nulls = int(df.isnull().sum().sum())
        if total_nulls > 0:
            null_pct = (total_nulls / (len(df) * len(df.columns))) * 100
            if null_pct > 10:
                quality["issues"].append(f"High null rate: {null_pct:.1f}% of all cells are null")

        return quality
