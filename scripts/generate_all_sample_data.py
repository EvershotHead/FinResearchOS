#!/usr/bin/env python3
"""Generate all sample data for FinResearchOS."""
import os
import sys
import subprocess
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SCRIPT_DIR)

SAMPLE_SCRIPTS = [
    "generate_backtestlab_simple.py",
    "generate_workspace_sample_data.py",
    "generate_automation_sample_data.py",
]


def main():
    """Generate all sample data."""
    overwrite = "--overwrite" in sys.argv

    print("=" * 60)
    print("FinResearchOS - Generate All Sample Data")
    print("=" * 60)

    start = time.time()
    generated = []
    skipped = []
    failed = []

    for script in SAMPLE_SCRIPTS:
        script_path = os.path.join(SCRIPT_DIR, script)
        if not os.path.exists(script_path):
            print(f"  [WARN] Script not found: {script}")
            continue

        print(f"\n  Running {script}...")
        try:
            result = subprocess.run(
                ["python3", script_path],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=PROJECT_DIR,
            )
            if result.returncode == 0:
                print(f"  [PASS] {script}")
                generated.append(script)
            else:
                print(f"  [FAIL] {script}: {result.stderr[:200]}")
                failed.append(script)
        except subprocess.TimeoutExpired:
            print(f"  [FAIL] {script}: timeout")
            failed.append(script)
        except Exception as e:
            print(f"  [FAIL] {script}: {e}")
            failed.append(script)

    duration = time.time() - start

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Generated: {len(generated)}")
    print(f"  Failed: {len(failed)}")
    print(f"  Duration: {duration:.1f}s")

    if failed:
        print(f"\n  Failed scripts: {', '.join(failed)}")
        return 1

    print("\n  All sample data generated successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
