#!/usr/bin/env python3
"""Run demo pipeline for FinResearchOS."""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)


def main():
    """Run demo pipeline."""
    mock_mode = "--mock" in sys.argv
    skip_api = "--skip-api" in sys.argv

    print("=" * 60)
    print("FinResearchOS - Demo Pipeline")
    print("=" * 60)

    start = time.time()

    # Step 1: Check sample data
    print("\n[Step 1] Checking sample data...")
    samples_dir = os.path.join(PROJECT_DIR, "backend", "data", "samples")
    if os.path.exists(samples_dir) and len(os.listdir(samples_dir)) > 0:
        print("  [PASS] Sample data exists")
    else:
        print("  [WARN] Sample data missing, generating...")
        os.system(f"python3 {os.path.join(SCRIPT_DIR, 'generate_all_sample_data.py')}")

    # Step 2: Check backend
    if not skip_api:
        print("\n[Step 2] Checking backend...")
        try:
            import httpx
            with httpx.Client(timeout=5.0) as client:
                r = client.get("http://localhost:8000/api/v1/ops/liveness")
                if r.status_code == 200:
                    print("  [PASS] Backend is running")
                else:
                    print("  [WARN] Backend returned unexpected status")
        except Exception:
            print("  [WARN] Backend not available, running in offline mode")
            skip_api = True

    # Step 3: Run backtest
    if not skip_api:
        print("\n[Step 3] Running sample backtest...")
        try:
            import httpx
            with httpx.Client(timeout=30.0) as client:
                r = client.post("http://localhost:8000/api/v1/backtest/run", json={
                    "strategy_type": "momentum_rotation",
                    "price_source": "sample",
                    "start_date": "2020-01-01",
                    "end_date": "2025-12-31",
                    "frequency": "monthly",
                    "initial_capital": 1000000,
                })
                if r.status_code == 200:
                    data = r.json()
                    print(f"  [PASS] Backtest completed: {data.get('run_id', 'unknown')}")
                else:
                    print(f"  [WARN] Backtest returned status {r.status_code}")
        except Exception as e:
            print(f"  [WARN] Backtest failed: {e}")

    # Step 4: Generate report
    if not skip_api:
        print("\n[Step 4] Generating workspace export...")
        try:
            import httpx
            with httpx.Client(timeout=10.0) as client:
                # Get workspace projects
                r = client.get("http://localhost:8000/api/v1/workspace/projects")
                if r.status_code == 200:
                    projects = r.json().get("projects", [])
                    if projects:
                        pid = projects[0]["project_id"]
                        r2 = client.post(f"http://localhost:8000/api/v1/workspace/projects/{pid}/export", json={"format": "markdown"})
                        if r2.status_code == 200:
                            print(f"  [PASS] Workspace export generated for {pid}")
                        else:
                            print(f"  [WARN] Export failed")
                    else:
                        print("  [WARN] No workspace projects found")
        except Exception as e:
            print(f"  [WARN] Export failed: {e}")

    duration = time.time() - start

    print("\n" + "=" * 60)
    print("Demo Pipeline Summary")
    print("=" * 60)
    print(f"  Duration: {duration:.1f}s")
    print(f"  Mode: {'mock' if mock_mode else 'live'}")
    print(f"  API: {'available' if not skip_api else 'skipped'}")
    print("\n  Next steps:")
    print("  1. Open http://localhost:3000/portal")
    print("  2. Open http://localhost:3000/workspace")
    print("  3. Open http://localhost:3000/copilot")
    print("  4. Ask AICopilot: '总结这个 Demo Project'")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    sys.exit(main())
