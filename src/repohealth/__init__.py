"""repohealth: Zero-dependency open-source repository health checker."""

from .checker import CheckResult, HealthReport, check_repository, format_report

__all__ = ["CheckResult", "HealthReport", "check_repository", "format_report"]
__version__ = "0.1.0"
