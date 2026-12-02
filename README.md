# Secrets Scanner

> **Student developers** waste time and risk exposure from **accidentally
> committing passwords, API keys, or tokens to a Git repository**. The
> smallest version is **one command that scans a folder and lists any lines
> that look like secrets**.

## What it does

`secrets_scan.py` walks through every text file in a folder (skipping
`.git/`, `node_modules/`, and binary files) and checks each line against a
short list of patterns for things that look like secrets: generic
`password=`/`api_key=` assignments, common cloud-provider key formats, and
private-key headers (`-----BEGIN ... PRIVATE KEY-----`).

For every match it prints the file name, line number, which pattern
matched, and a **masked** version of the value (for example
`AKIA************`) — it never prints the full secret. If anything is
found, the script exits with status code `1`, so it can be used as a
pre-commit check or in a CI pipeline later.

## Prerequisites

- Python 3.10 or newer
- No third-party packages — standard library only

Check your version:

```bash
python3 --version
```

## How to run it

Without a container:

```bash
python3 secrets_scan.py /path/to/folder
```

Scan the current folder:

```bash
python3 secrets_scan.py .
```

With a container (see `Containerfile`, optional):

```bash
podman build -t secrets-scanner .
podman run --rm -v "$(pwd)":/scan:ro secrets-scanner /scan
```

## Example

Run it against the fake fixtures in `tests/fixtures/` (safe to try — none
of these are real secrets):

```text
$ python3 secrets_scan.py tests/fixtures
fake_private_key.pem:1  [private_key_header]  ----***************************
has_secrets.py:2  [api_key]  AKIA****************
has_secrets.py:2  [aws_access_key_id]  AKIA****************
has_secrets.py:3  [password]  FAKE*********************
has_secrets.py:4  [secret]  FAKE*******************

2 file(s) with possible secrets found.
```

A clean folder with no matches prints `No possible secrets found.` and
exits with status code `0`.

## Running the tests

```bash
python3 -m unittest tests/test_secrets_scan.py -v
```

## Settings

None. This tool makes no network calls and reads no API keys of its own —
it only looks for other people's secrets in local files.

## Scope

**In scope:** scanning a folder of text files for common secret patterns
and reporting masked matches.

**Out of scope (for now):** scanning Git history, automatically removing
or rotating secrets, a web interface, and a config file for custom
ignore paths. See `SPEC.md` for details.
