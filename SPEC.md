# SPEC.md — Secrets Scanner

## Purpose

Find secrets (passwords, API keys, tokens, private keys) that were
accidentally saved in a project's files, before they get committed or
pushed to a public repository.

## What the MVP does

- Takes one argument: a folder path to scan.
- Walks the folder recursively, skipping:
  - `.git/`
  - `node_modules/`
  - `venv/`, `.venv/`, `__pycache__/`
  - binary files (detected by a null byte in the first chunk read)
- Reads each remaining file line by line and checks it against a short
  list of regular-expression patterns, including at least:
  - `password\s*=\s*.+` (and similar for `passwd`, `pwd`)
  - `api[_-]?key\s*=\s*.+`
  - `secret\s*=\s*.+`
  - `AKIA[0-9A-Z]{16}` (AWS access key ID shape)
  - `-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----`
- For each match, prints: file path, line number, pattern name, and a
  **masked** version of the matched value (show at most the first 4
  characters, replace the rest with `*`). The full secret is never
  printed or logged.
- Exit code `0` if no matches are found anywhere; exit code `1` if at
  least one match is found, so the script can be wired into a pre-commit
  hook or CI step later.
- Prints a one-line summary at the end: how many files had matches.

## What it does not do (out of scope for the MVP)

- Does not scan Git history (only the current files on disk).
- Does not automatically remove, redact in place, or rotate secrets.
- Does not provide a web interface or GUI.
- Does not read a config file of custom ignore patterns or paths —
  the skip list above is hard-coded for now.
- Does not scan files larger than a reasonable size limit (to avoid
  hanging on huge binary or data files that slipped past the binary
  check).

## How a user runs it

```bash
python3 secrets_scan.py /path/to/folder
```

No installation step beyond having Python 3.10+ is required.

## Language / framework

Python 3, standard library only (`os`, `re`, `sys`, `pathlib`). No
third-party dependencies, so any classmate with Python installed can run
it immediately without `pip install` anything.

## Testing approach

A `tests/` folder with a small set of **fake** sample files (clearly
labeled, e.g. `FAKE_KEY_FOR_TESTING`) that should and should not trigger
matches, plus a simple test script or `unittest`/`pytest` cases that run
the scanner against them and check the exit code and output.
