#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Open Source Privacy Check Script
"""

import os
import sys
import re

# Sensitive data patterns
SENSITIVE_PATTERNS = [
    (r'sk-[\w]{32,}', 'API Key'),
    (r'AKIA[0-9A-Z]{16}', 'AWS Access Key'),
]

# Path markers for detection
WIN_PATH = 'Users' + chr(92)
LINUX_PATH = '/home/'
MAC_PATH = '/Users/'


def check_file(file_path):
    """Check file for sensitive information"""
    issues = []
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line_num, line in enumerate(f, 1):
                if line.strip().startswith('#'):
                    continue
                for pattern, desc in SENSITIVE_PATTERNS:
                    if re.search(pattern, line, re.IGNORECASE):
                        issues.append((line_num, desc, line.strip()[:50]))
                if WIN_PATH in line and 'example' not in line.lower():
                    issues.append((line_num, 'Windows user path', line.strip()[:50]))
                if LINUX_PATH in line and 'example' not in line.lower():
                    issues.append((line_num, 'Linux/Mac user path', line.strip()[:50]))
                if MAC_PATH in line and 'example' not in line.lower() and MAC_PATH != WIN_PATH:
                    issues.append((line_num, 'macOS user path', line.strip()[:50]))
    except Exception:
        pass
    return issues


def main():
    print("=" * 60)
    print("Open Source Privacy Check")
    print("=" * 60)

    extensions = ['.py', '.md', '.txt', '.json']
    skip_dirs = ['venv', '.git', '__pycache__', '.claude']
    skip_files = ['.env', '.env.local']
    all_issues = []

    print("")
    print("Scanning...")
    print("")

    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for file in files:
            if file in skip_files:
                continue
            if any(file.endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                issues = check_file(file_path)
                if issues:
                    all_issues.append((file_path, issues))
                    print(f"[FOUND] {file_path}")
                    for line_num, desc, preview in issues:
                        print(f"  Line {line_num}: {desc}")

    print("=" * 60)

    if all_issues:
        print("")
        print(f"Found {len(all_issues)} files with potential issues")
        print("")
        print("Please fix these before open sourcing!")
        return 1
    else:
        print("")
        print("No obvious sensitive information found!")
        print("")
        print("Project is ready for open source!")
        return 0


if __name__ == '__main__':
    sys.exit(main())
