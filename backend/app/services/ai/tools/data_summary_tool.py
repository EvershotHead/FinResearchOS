"""DataSummaryTool - Query DataHub for available data sources and samples."""
import os
from typing import Any

from .base import BaseAITool

SAMPLE_DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "data", "samples")


class DataSummaryTool(BaseAITool):
    """Tool for querying available data sources and sample datasets."""

    name = "data_summary"
    description = "查询系统中可用的数据源、样本数据集和资产覆盖情况"
    input_schema = {
        "type": "object",
        "properties": {
            "query_type": {
                "type": "string",
                "enum": ["data_sources", "sample_data", "uploaded_files", "asset_coverage"],
                "description": "查询类型",
            },
            "symbol": {
                "type": "string",
                "description": "资产代码（用于 asset_coverage 查询）",
            },
        },
    }

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute data summary query."""
        query_type = tool_input.get("query_type", "sample_data")
        symbol = tool_input.get("symbol", "")

        try:
            if query_type == "data_sources":
                return self._list_data_sources()
            elif query_type == "sample_data":
                return self._list_sample_data()
            elif query_type == "uploaded_files":
                return self._list_uploaded_files()
            elif query_type == "asset_coverage":
                return self._get_asset_coverage(symbol)
            else:
                return self._error_result(f"Unknown query type: {query_type}")
        except Exception as e:
            return self._error_result(str(e))

    def _list_data_sources(self) -> dict:
        """List available data sources."""
        sources = [
            {"name": "sample", "type": "built-in", "description": "系统内置样本数据"},
            {"name": "csv", "type": "upload", "description": "用户上传的 CSV 文件"},
            {"name": "tushare", "type": "api", "description": "Tushare 数据接口（需要 API Token）"},
            {"name": "akshare", "type": "api", "description": "AKShare 免费数据接口"},
        ]
        return self._success_result(
            summary={"total_sources": len(sources)},
            data={"available_sources": sources},
            display_type="table",
        )

    def _list_sample_data(self) -> dict:
        """List available sample datasets."""
        datasets = []
        if os.path.exists(SAMPLE_DATA_DIR):
            for f in sorted(os.listdir(SAMPLE_DATA_DIR)):
                if f.endswith(".csv"):
                    filepath = os.path.join(SAMPLE_DATA_DIR, f)
                    size = os.path.getsize(filepath)
                    # Count lines
                    try:
                        with open(filepath, "r") as fh:
                            lines = sum(1 for _ in fh) - 1  # Exclude header
                    except Exception:
                        lines = 0

                    datasets.append({
                        "filename": f,
                        "size_kb": round(size / 1024, 1),
                        "rows": lines,
                    })

        return self._success_result(
            summary={"total_datasets": len(datasets)},
            data={"sample_datasets": datasets},
            display_type="table",
        )

    def _list_uploaded_files(self) -> dict:
        """List uploaded files."""
        upload_dir = os.path.join(os.path.dirname(SAMPLE_DATA_DIR), "uploads")
        files = []
        if os.path.exists(upload_dir):
            for f in sorted(os.listdir(upload_dir)):
                if f.endswith(".csv"):
                    filepath = os.path.join(upload_dir, f)
                    size = os.path.getsize(filepath)
                    files.append({
                        "filename": f,
                        "size_kb": round(size / 1024, 1),
                    })

        return self._success_result(
            summary={"total_files": len(files)},
            data={"uploaded_files": files},
            display_type="table",
        )

    def _get_asset_coverage(self, symbol: str) -> dict:
        """Get asset data coverage."""
        # Check sample data for the symbol
        coverage = {"symbol": symbol, "sources": [], "date_ranges": {}}

        # Check sample prices
        sample_prices = os.path.join(SAMPLE_DATA_DIR, "backtestlab_sample_prices.csv")
        if os.path.exists(sample_prices):
            try:
                import csv
                with open(sample_prices, "r") as f:
                    reader = csv.DictReader(f)
                    dates = set()
                    for row in reader:
                        if row.get("symbol") == symbol or not symbol:
                            dates.add(row.get("date", ""))
                    if dates:
                        coverage["sources"].append("backtestlab_sample_prices")
                        coverage["date_ranges"]["backtestlab_sample_prices"] = {
                            "start": min(dates),
                            "end": max(dates),
                            "count": len(dates),
                        }
            except Exception:
                pass

        return self._success_result(
            summary={"symbol": symbol, "sources_found": len(coverage["sources"])},
            data={"asset_coverage": coverage},
            display_type="text",
        )
