"""DuckDB database connection and management"""
import duckdb
from pathlib import Path
from contextlib import contextmanager
from typing import Generator

from .config import settings


class DatabaseManager:
    """Manages DuckDB connections"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DUCKDB_PATH
        self._connection = None

    def get_connection(self) -> duckdb.DuckDBPyConnection:
        """Get or create a DuckDB connection"""
        if self._connection is None:
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
            self._connection = duckdb.connect(self.db_path)
            self._init_tables()
        return self._connection

    def _init_tables(self):
        """Initialize database tables"""
        conn = self._connection

        # OHLCV data table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ohlcv (
                symbol VARCHAR,
                date DATE,
                open DOUBLE,
                high DOUBLE,
                low DOUBLE,
                close DOUBLE,
                volume BIGINT,
                amount DOUBLE,
                source VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (symbol, date)
            )
        """)

        # Data source configuration
        conn.execute("""
            CREATE TABLE IF NOT EXISTS data_sources (
                name VARCHAR PRIMARY KEY,
                type VARCHAR,
                enabled BOOLEAN DEFAULT true,
                config JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Analysis results cache
        conn.execute("""
            CREATE TABLE IF NOT EXISTS analysis_cache (
                cache_key VARCHAR PRIMARY KEY,
                result JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP
            )
        """)

    @contextmanager
    def transaction(self) -> Generator[duckdb.DuckDBPyConnection, None, None]:
        """Context manager for database transactions"""
        conn = self.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise

    def close(self):
        """Close the database connection"""
        if self._connection:
            self._connection.close()
            self._connection = None


# Global database instance
db_manager = DatabaseManager()


def get_db() -> duckdb.DuckDBPyConnection:
    """Get database connection (dependency injection)"""
    return db_manager.get_connection()
