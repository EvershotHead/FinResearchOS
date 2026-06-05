#!/usr/bin/env python3
"""Final system check for FinResearchOS."""
import os
import sys
import subprocess
import json
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)


def check_python_deps():
    """Check Python dependencies."""
    print("\n[1/8] Python Dependencies...")
    try:
        import fastapi, pandas, numpy, duckdb, pydantic
        print("  [PASS] Core Python dependencies available")
        return True
    except ImportError as e:
        print(f"  [FAIL] Missing dependency: {e}")
        return False


def check_node_deps():
    """Check Node.js dependencies."""
    print("\n[2/8] Node.js Dependencies...")
    frontend_dir = os.path.join(PROJECT_DIR, "frontend")
    if not os.path.exists(os.path.join(frontend_dir, "node_modules")):
        print("  [WARN] node_modules not found, run: cd frontend && npm install")
        return False
    print("  [PASS] node_modules exists")
    return True


def check_sample_data():
    """Check sample data files."""
    print("\n[3/8] Sample Data...")
    samples_dir = os.path.join(PROJECT_DIR, "backend", "data", "samples")
    if not os.path.exists(samples_dir):
        print("  [FAIL] samples directory not found")
        return False

    files = os.listdir(samples_dir)
    csv_files = [f for f in files if f.endswith(".csv")]
    json_files = [f for f in files if f.endswith(".json")]

    print(f"  [PASS] Found {len(csv_files)} CSV files, {len(json_files)} JSON files")

    # Check key files
    key_files = [
        "backtestlab_sample_prices.csv",
        "backtestlab_sample_benchmark.csv",
        "macrolab_sample_indicators.csv",
    ]
    for kf in key_files:
        if kf in files:
            print(f"  [PASS] {kf} exists")
        else:
            print(f"  [WARN] {kf} missing")

    return True


def check_backend_imports():
    """Check backend imports."""
    print("\n[4/8] Backend Imports...")
    try:
        sys.path.insert(0, os.path.join(PROJECT_DIR, "backend"))
        from app.main import app
        print("  [PASS] FastAPI app imports successfully")
        return True
    except Exception as e:
        print(f"  [FAIL] Import error: {e}")
        return False


def check_docs():
    """Check documentation files."""
    print("\n[5/8] Documentation...")
    docs_dir = os.path.join(PROJECT_DIR, "docs")
    key_docs = [
        "model_methodology.md",
        "operations.md",
        "automation_scheduler.md",
        "research_workspace.md",
    ]
    found = 0
    for doc in key_docs:
        if os.path.exists(os.path.join(docs_dir, doc)):
            found += 1
        else:
            print(f"  [WARN] Missing: {doc}")

    print(f"  [PASS] {found}/{len(key_docs)} key docs found")
    return True


def check_env_example():
    """Check .env.example exists."""
    print("\n[6/8] Environment Config...")
    env_example = os.path.join(PROJECT_DIR, ".env.example")
    if os.path.exists(env_example):
        print("  [PASS] .env.example exists")
        return True
    else:
        print("  [WARN] .env.example not found")
        return False


def check_gitignore():
    """Check .gitignore."""
    print("\n[7/8] .gitignore...")
    gitignore = os.path.join(PROJECT_DIR, ".gitignore")
    if os.path.exists(gitignore):
        with open(gitignore, "r") as f:
            content = f.read()
        checks = [".env", "__pycache__", "node_modules"]
        for c in checks:
            if c in content:
                print(f"  [PASS] {c} in .gitignore")
            else:
                print(f"  [WARN] {c} not in .gitignore")
        return True
    else:
        print("  [WARN] .gitignore not found")
        return False


def check_release_files():
    """Check release files."""
    print("\n[8/8] Release Files...")
    release_files = [
        "CHANGELOG.md",
        "RELEASE_CHECKLIST.md",
        "SECURITY_CHECKLIST.md",
        "LICENSE",
    ]
    found = 0
    for rf in release_files:
        path = os.path.join(PROJECT_DIR, rf)
        if os.path.exists(path):
            found += 1
            print(f"  [PASS] {rf} exists")
        else:
            print(f"  [WARN] {rf} missing")

    return found >= len(release_files) // 2


def main():
    """Run final system check."""
    quick = "--quick" in sys.argv

    print("=" * 60)
    print("FinResearchOS Final System Check")
    print("=" * 60)

    start = time.time()
    results = []

    results.append(("Python Dependencies", check_python_deps()))
    results.append(("Node Dependencies", check_node_deps()))
    results.append(("Sample Data", check_sample_data()))
    results.append(("Backend Imports", check_backend_imports()))
    results.append(("Documentation", check_docs()))
    results.append(("Environment Config", check_env_example()))
    results.append((".gitignore", check_gitignore()))
    results.append(("Release Files", check_release_files()))

    duration = time.time() - start

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    passed = sum(1 for _, r in results if r)
    failed = sum(1 for _, r in results if not r)

    for name, result in results:
        status = "PASS" if result else "FAIL"
        print(f"  [{status}] {name}")

    print(f"\n  Total: {passed} passed, {failed} failed")
    print(f"  Duration: {duration:.1f}s")
    print("=" * 60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
