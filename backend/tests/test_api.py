"""Tests for API endpoints"""
import pytest
from fastapi.testclient import TestClient
from datetime import date

from app.main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


class TestHealthAPI:
    """Test suite for health API"""

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data

    def test_readiness_check(self, client):
        """Test readiness check endpoint"""
        response = client.get("/api/health/ready")

        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "checks" in data
        assert "database" in data["checks"]


class TestDataAPI:
    """Test suite for data API"""

    def test_list_sources(self, client):
        """Test listing data sources"""
        response = client.get("/api/data/sources")

        assert response.status_code == 200
        data = response.json()
        assert "sources" in data
        assert len(data["sources"]) > 0

    def test_list_samples(self, client):
        """Test listing sample data"""
        response = client.get("/api/data/samples")

        assert response.status_code == 200
        data = response.json()
        assert "samples" in data

    def test_get_ohlcv(self, client):
        """Test getting OHLCV data"""
        response = client.get(
            "/api/data/ohlcv/sample_ohlcv",
            params={
                "start_date": "2023-01-03",
                "end_date": "2024-03-15",
                "source": "csv"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert len(data["data"]) > 0

    def test_get_data_quality(self, client):
        """Test getting data quality"""
        response = client.get("/api/data/quality/sample_ohlcv")

        assert response.status_code == 200
        data = response.json()
        assert "total_rows" in data

    def test_search_symbols(self, client):
        """Test symbol search"""
        response = client.get(
            "/api/data/search",
            params={"query": "sample"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "results" in data


class TestAnalysisAPI:
    """Test suite for analysis API"""

    def test_analyze_asset(self, client):
        """Test asset analysis"""
        response = client.post(
            "/api/analysis/asset",
            params={
                "symbol": "sample_ohlcv",
                "start_date": "2023-01-03",
                "end_date": "2024-03-15",
                "source": "csv"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "result" in data
        assert "total_return" in data["result"]
        assert "sharpe_ratio" in data["result"]

    def test_generate_report(self, client):
        """Test report generation"""
        response = client.post(
            "/api/analysis/report",
            params={
                "symbol": "sample_ohlcv",
                "start_date": "2023-01-03",
                "end_date": "2024-03-15",
                "source": "csv",
                "format": "markdown"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "report" in data
        assert len(data["report"]) > 0

    def test_get_metrics(self, client):
        """Test getting available metrics"""
        response = client.get("/api/analysis/metrics")

        assert response.status_code == 200
        data = response.json()
        assert "metrics" in data
        assert len(data["metrics"]) > 0


class TestRootEndpoint:
    """Test suite for root endpoint"""

    def test_root(self, client):
        """Test root endpoint"""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert data["name"] == "FinResearchOS"
