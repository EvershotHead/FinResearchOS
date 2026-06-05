#!/usr/bin/env python3
"""Verify sample data integrity for FinResearchOS."""
import csv
import json
import os
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES_DIR = os.path.join(PROJECT_DIR, "backend", "data", "samples")


def verify_csv(filepath, required_fields=None):
    """Verify a CSV file."""
    if not os.path.exists(filepath):
        return False, "File not found"

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        if len(rows) == 0:
            return False, "Empty file"

        if required_fields:
            missing = [f for f in required_fields if f not in rows[0]]
            if missing:
                return False, f"Missing fields: {missing}"

        return True, f"{len(rows)} rows, {len(rows[0])} columns"
    except Exception as e:
        return False, str(e)


def verify_json(filepath, required_keys=None):
    """Verify a JSON file."""
    if not os.path.exists(filepath):
        return False, "File not found"

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, list):
            if len(data) == 0:
                return False, "Empty list"
            return True, f"{len(data)} items"
        elif isinstance(data, dict):
            if required_keys:
                missing = [k for k in required_keys if k not in data]
                if missing:
                    return False, f"Missing keys: {missing}"
            return True, f"{len(data)} keys"
        return True, "Valid JSON"
    except Exception as e:
        return False, str(e)


def main():
    """Verify all sample data files."""
    print("=" * 60)
    print("FinResearchOS - Verify Sample Data")
    print("=" * 60)

    checks = [
        # CSV files
        ("backtestlab_sample_prices.csv", "csv", ["symbol", "date", "close"]),
        ("backtestlab_sample_benchmark.csv", "csv", ["date", "close"]),
        ("backtestlab_sample_signals.csv", "csv", ["date", "symbol", "signal"]),
        ("macrolab_sample_indicators.csv", "csv", ["date"]),
        ("macrolab_sample_assets.csv", "csv", ["date"]),
        ("eventlab_sample_events.csv", "csv", []),
        ("eventlab_sample_prices.csv", "csv", []),
        # JSON files
        ("workspace_sample_projects.json", "json", None),
        ("automation_sample_tasks.json", "json", None),
        ("automation_sample_workflows.json", "json", None),
    ]

    passed = 0
    failed = 0
    warnings = 0

    for filename, file_type, required in checks:
        filepath = os.path.join(SAMPLES_DIR, filename)
        if file_type == "csv":
            ok, msg = verify_csv(filepath, required)
        else:
            ok, msg = verify_json(filepath, required)

        if ok:
            print(f"  [PASS] {filename}: {msg}")
            passed += 1
        elif os.path.exists(filepath):
            print(f"  [WARN] {filename}: {msg}")
            warnings += 1
        else:
            print(f"  [FAIL] {filename}: {msg}")
            failed += 1

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Passed: {passed}")
    print(f"  Warnings: {warnings}")
    print(f"  Failed: {failed}")
    print("=" * 60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
