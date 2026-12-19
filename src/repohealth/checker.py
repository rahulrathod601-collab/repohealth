"""Core repository health audit logic."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class CheckResult:
    """Outcome of a single repository health check."""

    key: str
    title: str
    passed: bool
    weight: int
    details: str
    recommendation: str = ""


@dataclass(frozen=True)
class HealthReport:
    """Aggregated audit report for a repository."""

    repo_path: str
    score: int
    max_score: int
    percentage: float
    checks: list[CheckResult]

    def to_dict(self) -> dict:
        return {
            "repo_path": self.repo_path,
            "score": self.score,
            "max_score": self.max_score,
            "percentage": self.percentage,
            "checks": [asdict(c) for c in self.checks],
        }


def _find_first_existing(root: Path, candidates: Iterable[str]) -> Path | None:
    """Return the first existing file path matching any candidate name."""
    for rel in candidates:
        path = root / rel
        if path.exists() and path.is_file():
            return path
    return None


def _has_matching_files(directory: Path, suffixes: tuple[str, ...]) -> list[Path]:
    """Return files directly inside a directory matching given suffixes."""
    if not directory.is_dir():
        return []
    return sorted(
        p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in suffixes
    )


def _check_readme(root: Path) -> CheckResult:
    readme = _find_first_existing(
        root, ("README.md", "README.rst", "README.txt", "README")
    )
    if not readme:
        return CheckResult(
            key="readme",
            title="README documentation",
            passed=False,
            weight=20,
            details="No README file found.",
            recommendation="Add a README.md with project purpose, installation, and usage examples.",
        )

    size = readme.stat().st_size
    if size < 150:
        return CheckResult(
            key="readme",
            title="README documentation",
            passed=False,
            weight=20,
            details=f"Found {readme.name}, but it is very short ({size} bytes).",
            recommendation="Expand README.md with clear setup instructions and usage examples.",
        )

    return CheckResult(
        key="readme",
        title="README documentation",
        passed=True,
        weight=20,
        details=f"Found {readme.name} ({size} bytes).",
    )


def _check_license(root: Path) -> CheckResult:
    lic = _find_first_existing(
        root, ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
    )
    if lic:
        return CheckResult(
            key="license",
            title="Open-source license",
            passed=True,
            weight=15,
            details=f"Found {lic.name}.",
        )
    return CheckResult(
        key="license",
        title="Open-source license",
        passed=False,
        weight=15,
        details="No LICENSE file found.",
        recommendation="Add an OSI-approved license such as MIT or Apache-2.0.",
    )


def _check_contributing(root: Path) -> CheckResult:
    contrib = _find_first_existing(
        root, ("CONTRIBUTING.md", ".github/CONTRIBUTING.md", "docs/CONTRIBUTING.md")
    )
    if contrib:
        return CheckResult(
            key="contributing",
            title="Contributing guide",
            passed=True,
            weight=10,
            details=f"Found {contrib.relative_to(root)}.",
        )
    return CheckResult(
        key="contributing",
        title="Contributing guide",
        passed=False,
        weight=10,
        details="No CONTRIBUTING.md file found.",
        recommendation="Add CONTRIBUTING.md explaining how contributors can run tests and submit PRs.",
    )


def _check_gitignore(root: Path) -> CheckResult:
    gi = root / ".gitignore"
    if gi.is_file() and gi.stat().st_size > 0:
        return CheckResult(
            key="gitignore",
            title=".gitignore rules",
            passed=True,
            weight=10,
            details="Found non-empty .gitignore.",
        )
    return CheckResult(
        key="gitignore",
        title=".gitignore rules",
        passed=False,
        weight=10,
        details="Missing or empty .gitignore.",
        recommendation="Add a .gitignore tailored to your language to keep build artifacts out of Git.",
    )


def _check_ci_workflow(root: Path) -> CheckResult:
    workflows_dir = root / ".github" / "workflows"
    workflows = _has_matching_files(workflows_dir, (".yml", ".yaml"))
    if workflows:
        names = ", ".join(p.name for p in workflows)
        return CheckResult(
            key="ci",
            title="CI/CD workflow",
            passed=True,
            weight=15,
            details=f"Found GitHub Actions workflow(s): {names}.",
        )
    return CheckResult(
        key="ci",
        title="CI/CD workflow",
        passed=False,
        weight=15,
        details="No GitHub Actions workflows found under .github/workflows/.",
        recommendation="Add a CI workflow to automatically run tests and linters on pull requests.",
    )


def _check_tests(root: Path) -> CheckResult:
    test_dirs = [root / "tests", root / "test"]
    for d in test_dirs:
        if d.is_dir():
            test_files = [p for p in d.rglob("*") if p.is_file() and "test" in p.name.lower()]
            if test_files:
                return CheckResult(
                    key="tests",
                    title="Automated test suite",
                    passed=True,
                    weight=15,
                    details=f"Found {len(test_files)} test file(s) in {d.name}/.",
                )

    return CheckResult(
        key="tests",
        title="Automated test suite",
        passed=False,
        weight=15,
        details="No test files found under tests/ or test/.",
        recommendation="Add unit tests in a tests/ directory so contributors can verify changes safely.",
    )


def _check_packaging(root: Path) -> CheckResult:
    pkg = _find_first_existing(
        root,
        (
            "pyproject.toml",
            "setup.py",
            "package.json",
            "Cargo.toml",
            "go.mod",
            "pom.xml",
            "Gemfile",
        ),
    )
    if pkg:
        return CheckResult(
            key="packaging",
            title="Project manifest",
            passed=True,
            weight=10,
            details=f"Found project manifest {pkg.name}.",
        )
    return CheckResult(
        key="packaging",
        title="Project manifest",
        passed=False,
        weight=10,
        details="No standard project manifest found.",
        recommendation="Add pyproject.toml, package.json, Cargo.toml, or go.mod for reproducible installs.",
    )


def _check_security_policy(root: Path) -> CheckResult:
    sec = _find_first_existing(
        root, ("SECURITY.md", ".github/SECURITY.md", "docs/SECURITY.md")
    )
    if sec:
        return CheckResult(
            key="security",
            title="Security policy",
            passed=True,
            weight=5,
            details=f"Found {sec.relative_to(root)}.",
        )
    return CheckResult(
        key="security",
        title="Security policy",
        passed=False,
        weight=5,
        details="No SECURITY.md found.",
        recommendation="Add a SECURITY.md explaining how to report vulnerabilities responsibly.",
    )


def _check_extended_file(root: Path, key: str, title: str,
                         candidates: Iterable[str], recommendation: str) -> CheckResult:
    path = next((root / name for name in candidates
                 if (root / name).is_file() and (root / name).stat().st_size > 0), None)
    return CheckResult(
        key=key, title=title, passed=path is not None, weight=5,
        details=f"Found {path.relative_to(root)}." if path else f"No {title.lower()} found.",
        recommendation="" if path else recommendation,
    )


def _extended_checks(root: Path) -> list[CheckResult]:
    issue_dir = root / ".github" / "ISSUE_TEMPLATE"
    issue_templates = [
        str(p.relative_to(root)) for p in _has_matching_files(issue_dir, (".md", ".yml", ".yaml"))
        if p.name.lower() not in ("config.yml", "config.yaml")
    ]
    pr_dir = root / ".github" / "PULL_REQUEST_TEMPLATE"
    pr_templates = [str(p.relative_to(root)) for p in _has_matching_files(pr_dir, (".md",))]
    return [
        _check_extended_file(root, "changelog", "Changelog",
            ("CHANGELOG.md", "CHANGELOG.rst", "CHANGELOG", "CHANGES.md"),
            "Add a changelog describing releases and noteworthy changes."),
        _check_extended_file(root, "codeowners", "Code owners",
            (".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS"),
            "Document ownership and review responsibilities in CODEOWNERS."),
        _check_extended_file(root, "issue_templates", "Issue templates",
            (".github/ISSUE_TEMPLATE.md", "ISSUE_TEMPLATE.md", "docs/ISSUE_TEMPLATE.md", *issue_templates),
            "Add a bug report or feature request template."),
        _check_extended_file(root, "pr_templates", "Pull request templates",
            (".github/PULL_REQUEST_TEMPLATE.md", "PULL_REQUEST_TEMPLATE.md", "docs/PULL_REQUEST_TEMPLATE.md", *pr_templates),
            "Add a PR template with testing and review guidance."),
        _check_extended_file(root, "dependencies", "Dependency or lock files",
            ("requirements.txt", "requirements-dev.txt", "uv.lock", "poetry.lock", "Pipfile.lock",
             "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "Cargo.lock", "go.sum",
             "Gemfile.lock", "composer.lock"),
            "Document dependencies or commit the appropriate lockfile when applicable."),
    ]


def check_repository(repo_path: str | Path, *, extended: bool = False) -> HealthReport:
    """Run core checks, with optional maintainer-readiness checks."""
    root = Path(repo_path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"Repository directory not found: {root}")

    checks = [
        _check_readme(root),
        _check_license(root),
        _check_contributing(root),
        _check_gitignore(root),
        _check_ci_workflow(root),
        _check_tests(root),
        _check_packaging(root),
        _check_security_policy(root),
    ]

    if extended:
        checks.extend(_extended_checks(root))

    score = sum(c.weight for c in checks if c.passed)
    max_score = sum(c.weight for c in checks)
    percentage = round((score / max_score) * 100, 1) if max_score else 0.0

    return HealthReport(
        repo_path=str(root),
        score=score,
        max_score=max_score,
        percentage=percentage,
        checks=checks,
    )


def format_report(report: HealthReport, fmt: str = "text") -> str:
    """Format a HealthReport as plain text, Markdown, or JSON."""
    fmt = fmt.lower()
    if fmt == "json":
        return json.dumps(report.to_dict(), indent=2)

    if fmt == "markdown":
        lines = [
            f"# Repository Health Report",
            "",
            f"- **Path:** `{report.repo_path}`",
            f"- **Score:** **{report.score}/{report.max_score} ({report.percentage}%)**",
            "",
            "| Status | Check | Weight | Details |",
            "| :---: | :--- | :---: | :--- |",
        ]
        for c in report.checks:
            icon = "PASS" if c.passed else "FAIL"
            detail = c.details if c.passed else f"{c.details} {c.recommendation}".strip()
            lines.append(f"| {icon} | {c.title} | {c.weight} | {detail} |")
        return "\n".join(lines)

    if fmt == "text":
        lines = [
            f"Repository Health Report: {report.repo_path}",
            f"Score: {report.score}/{report.max_score} ({report.percentage}%)",
            "",
        ]
        for c in report.checks:
            badge = "[PASS]" if c.passed else "[FAIL]"
            lines.append(f"{badge} {c.title} ({c.weight} pts) - {c.details}")
            if not c.passed and c.recommendation:
                lines.append(f"       Fix: {c.recommendation}")
        return "\n".join(lines)

    raise ValueError(f"Unsupported format: {fmt!r}. Choose text, markdown, or json.")
