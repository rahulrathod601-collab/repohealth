"""Command-line interface for repohealth."""

from __future__ import annotations

import argparse
import sys

from . import __version__
from .checker import check_repository, format_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repohealth",
        description="Audit an open-source repository for documentation, tests, and CI readiness.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="Path to the repository directory (default: current directory).",
    )
    parser.add_argument(
        "--format",
        choices=("text", "markdown", "json"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=0.0,
        help="Fail with exit code 1 if health percentage is below this threshold.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        report = check_repository(args.path)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    print(format_report(report, fmt=args.format))

    if report.percentage < args.min_score:
        print(
            f"\nHealth check failed: {report.percentage}% is below --min-score {args.min_score}%.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
