#!/usr/bin/env python3
"""Scan for potential secrets in the project."""
import os
import re
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Patterns to detect potential secrets
SECRET_PATTERNS = [
    (r'sk-[a-zA-Z0-9]{20,}', 'OpenAI-style API key'),
    (r'key-[a-zA-Z0-9]{20,}', 'Generic API key'),
    (r'Bearer [a-zA-Z0-9]{20,}', 'Bearer token'),
    (r'api[_-]?key["\']?\s*[:=]\s*["\'][a-zA-Z0-9]{20,}', 'API key assignment'),
    (r'password["\']?\s*[:=]\s*["\'][^"\']{8,}', 'Password assignment'),
    (r'secret["\']?\s*[:=]\s*["\'][a-zA-Z0-9]{16,}', 'Secret assignment'),
]

# Files to scan
SCAN_EXTENSIONS = ['.py', '.ts', '.tsx', '.json', '.md', '.yml', '.yaml']

# Files to ignore
IGNORE_DIRS = ['node_modules', '.next', '__pycache__', '.git', 'venv', '.venv']
IGNORE_FILES = ['.env.example', 'package-lock.json']

# Known safe patterns (examples, not real secrets)
SAFE_PATTERNS = [
    'your_key_here',
    'your_token_here',
    'example_key',
    'sk-abc123',
    'REDACTED',
    '****',
    'not configured',
]


def is_safe_line(line):
    """Check if a line contains known safe patterns."""
    for pattern in SAFE_PATTERNS:
        if pattern.lower() in line.lower():
            return True
    return False


def scan_file(filepath):
    """Scan a file for potential secrets."""
    findings = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line_num, line in enumerate(f, 1):
                if is_safe_line(line):
                    continue
                for pattern, desc in SECRET_PATTERNS:
                    if re.search(pattern, line):
                        findings.append({
                            "file": os.path.relpath(filepath, PROJECT_DIR),
                            "line": line_num,
                            "type": desc,
                            "preview": line.strip()[:80],
                        })
    except Exception:
        pass
    return findings


def main():
    """Scan project for secrets."""
    print("=" * 60)
    print("FinResearchOS - Secret Scanner")
    print("=" * 60)

    all_findings = []

    for root, dirs, files in os.walk(PROJECT_DIR):
        # Skip ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]

        for filename in files:
            if filename in IGNORE_FILES:
                continue

            ext = os.path.splitext(filename)[1].lower()
            if ext not in SCAN_EXTENSIONS:
                continue

            filepath = os.path.join(root, filename)
            findings = scan_file(filepath)
            all_findings.extend(findings)

    print(f"\n  Scanned files with extensions: {', '.join(SCAN_EXTENSIONS)}")

    if all_findings:
        print(f"\n  [WARN] Found {len(all_findings)} potential secret(s):\n")
        for f in all_findings[:20]:
            print(f"  {f['file']}:{f['line']} - {f['type']}")
            print(f"    {f['preview']}")
            print()
        if len(all_findings) > 20:
            print(f"  ... and {len(all_findings) - 20} more")
    else:
        print("\n  [PASS] No high-confidence secrets found.")

    print("=" * 60)
    return 0 if not all_findings else 1


if __name__ == "__main__":
    sys.exit(main())
