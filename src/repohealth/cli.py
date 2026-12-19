"""Command-line interface for repohealth."""

from __future__ import annotations

import argparse
import math
import sys

from . import __version__
from .checker import check_repository, format_report


def _score_threshold(value: str) -> float:
    try:
        threshold = float(value)
    except ValueError:
        raise argparse.ArgumentTypeError("score must be a number from 0 to 100") from None
    if not math.isfinite(threshold) or not 0 <= threshold <= 100:
        raise argparse.ArgumentTypeError("score must be a finite number from 0 to 100")
    return threshold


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
        type=_score_threshold,
        default=0.0,
        help="Fail with exit code 1 if health percentage is below this threshold.",
    )
    parser.add_argument(
        "--extended", action="store_true",
        help="Include five additional maintainer-readiness checks.",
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
        report = check_repository(args.path, extended=args.extended)
    except OSError as exc:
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
