# Contributing to repohealth

Thank you for your interest in contributing to **repohealth**!

## Local Setup

No external packages are required. Make sure you have Python 3.9 or newer installed.

```bash
git clone https://github.com/<your-username>/repohealth.git
cd repohealth
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Running the CLI Locally

```bash
PYTHONPATH=src python -m repohealth . --min-score 100
```

## Pull Request Guidelines

1. Keep changes focused and well-scoped.
2. Add or update unit tests in `tests/` for any new check or behavior.
3. Ensure all tests and the self-check pass before opening a PR.
4. Keep the core package dependency-free (Python standard library only).
