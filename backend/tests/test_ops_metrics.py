"""Tests for operations metrics."""
import pytest
from app.services.ops.ops_service import OpsService


class TestOpsMetrics:
    """Test metrics functionality."""

    def setup_method(self):
        self.service = OpsService()

    def test_increment_counter(self):
        """Test incrementing counter."""
        self.service.increment_counter("test_counter", 1.0)
        self.service.increment_counter("test_counter", 2.0)
        assert self.service._counters.get("test_counter") == 3.0

    def test_set_gauge(self):
        """Test setting gauge."""
        self.service.set_gauge("test_gauge", 42.0)
        assert self.service._gauges.get("test_gauge") == 42.0

    def test_record_histogram(self):
        """Test recording histogram."""
        self.service.record_histogram("test_hist", 10.0)
        self.service.record_histogram("test_hist", 20.0)
        assert len(self.service._histograms.get("test_hist", [])) == 2

    def test_record_request_metric(self):
        """Test recording request metric."""
        self.service.record_request_metric({
            "request_id": "test_001",
            "method": "GET",
            "path": "/api/test",
            "status_code": 200,
            "latency_ms": 50,
        })
        assert self.service._counters.get("api_requests_total", 0) >= 1

    def test_record_request_metric_error(self):
        """Test recording error request metric."""
        initial_errors = self.service._counters.get("api_errors_total", 0)
        self.service.record_request_metric({
            "request_id": "test_002",
            "method": "GET",
            "path": "/api/test",
            "status_code": 500,
            "latency_ms": 100,
        })
        assert self.service._counters.get("api_errors_total", 0) > initial_errors

    def test_record_request_metric_slow(self):
        """Test recording slow request metric."""
        initial_slow = self.service._counters.get("api_slow_requests_total", 0)
        self.service.record_request_metric({
            "request_id": "test_003",
            "method": "POST",
            "path": "/api/slow",
            "status_code": 200,
            "latency_ms": 2000,
        })
        assert self.service._counters.get("api_slow_requests_total", 0) > initial_slow

    def test_get_metrics_summary(self):
        """Test getting metrics summary."""
        summary = self.service.get_metrics_summary()
        assert "api" in summary
        assert "automation" in summary
        assert "data_quality" in summary
        assert "ai" in summary
        assert "reports" in summary
        assert "analysis" in summary

    def test_metrics_summary_calculates_error_rate(self):
        """Test metrics summary calculates error rate."""
        # Add some requests
        for i in range(10):
            self.service.record_request_metric({
                "request_id": f"test_{i}",
                "method": "GET",
                "path": "/api/test",
                "status_code": 200 if i < 9 else 500,
                "latency_ms": 50,
            })
        summary = self.service.get_metrics_summary()
        assert summary["api"]["error_rate"] > 0

    def test_percentile_calculation(self):
        """Test percentile calculation."""
        data = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
        p50 = self.service._percentile(data, 50)
        p95 = self.service._percentile(data, 95)
        assert p50 == 55.0
        assert p95 == 95.5
