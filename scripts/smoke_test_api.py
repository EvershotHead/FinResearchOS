#!/usr/bin/env python3
"""Smoke test API endpoints for FinResearchOS."""
import sys
import time

try:
    import httpx
except ImportError:
    print("httpx not installed. Using urllib fallback.")
    import urllib.request
    import json

    def check_endpoint(base_url, path):
        url = f"{base_url}{path}"
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=10) as response:
                return response.status == 200, response.status
        except Exception as e:
            return False, str(e)

    def run_smoke_tests(base_url):
        endpoints = [
            "/api/v1/ops/liveness",
            "/api/v1/ops/health",
            "/api/v1/portal/dashboard",
            "/api/v1/portal/modules",
            "/api/v1/portal/search?q=backtest",
            "/api/v1/backtest/strategies",
            "/api/v1/ai/providers",
        ]

        passed = 0
        failed = 0
        start = time.time()

        for endpoint in endpoints:
            ok, status = check_endpoint(base_url, endpoint)
            if ok:
                print(f"  [PASS] {endpoint}")
                passed += 1
            else:
                print(f"  [FAIL] {endpoint} - {status}")
                failed += 1

        duration = time.time() - start
        return passed, failed, duration

    def main():
        base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
        print("=" * 60)
        print("FinResearchOS - API Smoke Test")
        print("=" * 60)
        print(f"  Base URL: {base_url}\n")

        passed, failed, duration = run_smoke_tests(base_url)

        print(f"\n  Summary: {passed} passed, {failed} failed, {duration:.1f}s")
        print("=" * 60)
        return 0 if failed == 0 else 1

    if __name__ == "__main__":
        sys.exit(main())
