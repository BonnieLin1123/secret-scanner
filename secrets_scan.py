#!/usr/bin/env python3
"""
secrets_scan.py

Scan a folder for text that looks like a password, API key, token, or
private key, and print the file, line number, and a masked version of
each match. Never prints the full secret.

Usage:
    python3 secrets_scan.py /path/to/folder
"""

import os
import re
import sys

# Folders we never walk into.
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__"}

# Files bigger than this are skipped (avoids hanging on huge data/binary
# files that slip past the binary check).
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

# (pattern_name, compiled_regex, group_index_of_the_secret_value)
# group_index_of_the_secret_value is None when the whole match should be masked.
PATTERNS = [
    ("password", re.compile(r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"]?([^\s'\"]+)"), 2),
    ("api_key", re.compile(r"(?i)(api[_-]?key)\s*[:=]\s*['\"]?([^\s'\"]+)"), 2),
    ("secret", re.compile(r"(?i)secret\s*[:=]\s*['\"]?([^\s'\"]+)"), 1),
    ("aws_access_key_id", re.compile(r"\bAKIA[0-9A-Z]{16}\b"), None),
    ("private_key_header", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), None),
]


def mask(value: str) -> str:
    """Show at most the first 4 characters of a secret; mask the rest."""
    value = value.strip()
    if len(value) <= 4:
        return "*" * len(value)
    return value[:4] + "*" * (len(value) - 4)


def is_binary(file_path: str) -> bool:
    """Treat a file as binary if its first chunk contains a null byte."""
    try:
        with open(file_path, "rb") as f:
            chunk = f.read(1024)
        return b"\x00" in chunk
    except OSError:
        return True


def iter_candidate_files(root: str):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = os.path.join(dirpath, name)
            try:
                if os.path.getsize(path) > MAX_FILE_SIZE_BYTES:
                    continue
            except OSError:
                continue
            if is_binary(path):
                continue
            yield path


def scan_file(path: str):
    """Yield (line_number, pattern_name, masked_value) for each match in path."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line_number, line in enumerate(f, start=1):
                for pattern_name, pattern, group_index in PATTERNS:
                    match = pattern.search(line)
                    if not match:
                        continue
                    value = match.group(group_index) if group_index else match.group(0)
                    yield line_number, pattern_name, mask(value)
    except OSError:
        return


def main(argv):
    if len(argv) != 2:
        print("Usage: python3 secrets_scan.py /path/to/folder", file=sys.stderr)
        return 2

    root = argv[1]
    if not os.path.isdir(root):
        print(f"Error: '{root}' is not a folder.", file=sys.stderr)
        return 2

    files_with_matches = 0

    for path in sorted(iter_candidate_files(root)):
        matches = list(scan_file(path))
        if not matches:
            continue
        files_with_matches += 1
        rel_path = os.path.relpath(path, root)
        for line_number, pattern_name, masked_value in matches:
            print(f"{rel_path}:{line_number}  [{pattern_name}]  {masked_value}")

    print()
    if files_with_matches:
        print(f"{files_with_matches} file(s) with possible secrets found.")
        return 1
    else:
        print("No possible secrets found.")
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
