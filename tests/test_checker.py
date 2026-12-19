"""Unit tests for repohealth."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from repohealth.checker import check_repository, format_report
from repohealth.cli import main


class TestRepoHealth(unittest.TestCase):
    def _create_complete_repo(self, root: Path) -> None:
        (root / "README.md").write_text("# Sample Project\n\n" + ("A helpful tool. " * 20), encoding="utf-8")
        (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
        (root / "CONTRIBUTING.md").write_text("# Contributing\n", encoding="utf-8")
        (root / "SECURITY.md").write_text("# Security Policy\n", encoding="utf-8")
        (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        (root / "pyproject.toml").write_text("[project]\nname='sample'\n", encoding="utf-8")
        workflows = root / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (workflows / "ci.yml").write_text("name: CI\n", encoding="utf-8")
        tests_dir = root / "tests"
        tests_dir.mkdir()
        (tests_dir / "test_sample.py").write_text("def test_ok(): pass\n", encoding="utf-8")

    def test_complete_repo_scores_100(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_complete_repo(root)
            report = check_repository(root)
            self.assertEqual(report.score, 100)
            self.assertEqual(report.max_score, 100)
            self.assertEqual(report.percentage, 100.0)
            self.assertTrue(all(c.passed for c in report.checks))

    def test_empty_repo_scores_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            report = check_repository(tmp)
            self.assertEqual(report.score, 0)
            self.assertEqual(report.percentage, 0.0)
            self.assertTrue(all(not c.passed for c in report.checks))

    def test_short_readme_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Hi\n", encoding="utf-8")
            report = check_repository(root)
            readme = next(c for c in report.checks if c.key == "readme")
            self.assertFalse(readme.passed)

    def test_json_and_markdown_formats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_complete_repo(root)
            report = check_repository(root)

            parsed = json.loads(format_report(report, fmt="json"))
            self.assertEqual(parsed["percentage"], 100.0)
            self.assertEqual(len(parsed["checks"]), 8)

            md = format_report(report, fmt="markdown")
            self.assertIn("# Repository Health Report", md)
            self.assertIn("100.0%", md)

    def test_missing_directory_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            check_repository("/nonexistent/path/for/repohealth")

    def test_cli_min_score_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code = main([tmp, "--min-score", "80"])
            self.assertEqual(code, 1)

    def test_cli_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._create_complete_repo(root)
            code = main([str(root), "--format", "json", "--min-score", "100"])
            self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
