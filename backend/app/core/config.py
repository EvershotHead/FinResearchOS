"""Application configuration using environment variables"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Application
    APP_NAME: str = "FinResearchOS"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    # Database
    DATABASE_URL: str = "duckdb:///./data/finresearch.db"
    DUCKDB_PATH: str = "./data/finresearch.db"

    # Data Sources
    TUSHARE_TOKEN: Optional[str] = None
    DATA_DIR: str = "./data"
    SAMPLE_DATA_DIR: str = "./data/samples"
    UPLOAD_DIR: str = "./data/uploads"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://frontend:3000"]

    # Report
    REPORT_OUTPUT_DIR: str = "./data/reports"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()


def get_settings() -> Settings:
    """Get application settings"""
    return settings
