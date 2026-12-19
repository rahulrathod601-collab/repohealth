# repohealth

**Zero-dependency CLI tool to audit open-source repository health, documentation, and CI readiness.**

`repohealth` inspects any local repository directory, scores it out of 100 across 8 core maintainer best practices, and outputs human-readable text, Markdown tables, or JSON—making it easy to plug directly into GitHub Actions and release workflows.

## Features

- **Zero dependencies:** Built purely with the Python standard library (Python 3.9+).
- **Weighted health score:** Evaluates README, License, Contributing guide, `.gitignore`, CI workflows, automated tests, project manifest, and security policy.
- **Multiple output formats:** `text`, `markdown`, and `json`.
- **CI-ready exit codes:** Use `--min-score` to fail pull requests that drop below your repository standards.

## Quick Start

Run directly without installing:

```bash
git clone https://github.com/<your-username>/repohealth.git
cd repohealth
PYTHONPATH=src python3 -m repohealth .
```

Or install locally as a CLI command:

```bash
pip install -e .
repohealth .
```

## Usage Examples

```bash
# Audit the current repository
repohealth .

# Export a Markdown summary table (great for PR comments)
repohealth . --format markdown

# Export machine-readable JSON
repohealth . --format json

# Enforce a minimum health score in CI
repohealth . --min-score 80
```

## What It Checks

| Check | Weight | What It Verifies |
| :--- | :---: | :--- |
| README documentation | 20 | Presence of a non-trivial README file |
| Open-source license | 15 | Presence of `LICENSE`, `LICENSE.md`, `LICENSE.txt`, or `COPYING` |
| CI/CD workflow | 15 | GitHub Actions `.yml`/`.yaml` workflow under `.github/workflows/` |
| Automated test suite | 15 | Test files inside `tests/` or `test/` |
| Contributing guide | 10 | `CONTRIBUTING.md` in root, `.github/`, or `docs/` |
| `.gitignore` rules | 10 | Non-empty `.gitignore` file |
| Project manifest | 10 | `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, etc. |
| Security policy | 5 | `SECURITY.md` in root, `.github/`, or `docs/` |

## Running Tests

```bash
python3 -m unittest discover -s tests -v
```

## GitHub Actions Integration

This repository runs both unit tests and `repohealth . --min-score 100` on every push and pull request. See [`.github/workflows/ci.yml`](.github/workflows/ci.yml) for a copy-paste workflow.

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

Licensed under the [MIT License](LICENSE). Copyright (c) 2026 Raahul Raathod.
