# AGENTS.md — Instructions for the AI coding agent

These are the constraints I gave my AI coding agent while building this
project, and the ones it should keep following for any future changes.

## Language and dependencies

- Use Python 3.10 or newer.
- Standard library only. Do not add any third-party dependency
  (no `pip install` packages) without asking me first.

## Scope

- Keep it small: one main script (`secrets_scan.py`) plus one test file.
  Do not add a web UI, a config-file system, or Git-history scanning —
  those are explicitly out of scope (see `SPEC.md`).
- If a change would grow the project past "one command that scans a
  folder and prints matches," stop and ask me before continuing.

## Security rules

- Never print a full secret value anywhere (console output, logs, test
  fixtures, commit messages). Always mask it, showing at most the first
  4 characters.
- Never commit a real secret, `.env` file, or private key to this repo,
  even as a "test" value.
- All test fixtures must use obviously fake values, such as
  `FAKE_KEY_FOR_TESTING` or `AKIAFAKEFAKEFAKEFAKE`. Never copy a real key
  from any of my other projects or accounts.
- Add a `.gitignore` that excludes `.env`, `__pycache__/`, `venv/`, and
  other generated files (already in place — do not remove entries from
  it without asking).
- Commit a `.env.example` with placeholder values only, if the project
  ever needs environment variables (it currently does not).

## Workflow

- Make every change on a branch, and open a pull request into `main`
  rather than committing straight to `main`.
- Write descriptive commit messages (what changed and why, not just
  "update").
- Before marking a feature done, run the test suite and show me the
  output.

## Style

- Favor clear, readable code over clever one-liners — this is a teaching
  project and I need to be able to explain every part of it.
- Keep functions short and give the regex patterns descriptive names
  (e.g. `AWS_KEY_PATTERN`) rather than inlining unnamed regular
  expressions.
