"""Validate report paths and create a separate directory for each run."""
import re
from datetime import UTC, datetime
from uuid import uuid4

from config.settings.framework_config import PROJECT_ROOT


class ReportManager:
    """
    Manages the unified HTML execution report.

    Supports UI, API and AI automation.
    """

    REPORT_ROOT = PROJECT_ROOT / "reports"

    @staticmethod
    def create_execution_id():
        timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S_%f")

        unique_id = uuid4().hex[:8]

        return f"{timestamp}Z_{unique_id}"

    @staticmethod
    def validate_path_component(value):
        if not isinstance(value, str):
            raise TypeError("Report path component must be a string")

        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", value):
            raise ValueError(f"Invalid report path component: {value}")

        reserved_names = {
            "CON",
            "PRN",
            "AUX",
            "NUL",
            *(f"COM{i}" for i in range(1, 10)),
            *(f"LPT{i}" for i in range(1, 10)),
        }

        if value.upper() in reserved_names:
            raise ValueError(f"Reserved directory name: {value}")

        return value

    @classmethod
    def create_report_paths(cls, settings):
        domain = cls.validate_path_component(settings["domain"])

        application = cls.validate_path_component(settings["application"])

        environment = cls.validate_path_component(settings["environment"])

        execution_id = cls.create_execution_id()

        report_root = cls.REPORT_ROOT.resolve()

        execution_path = (report_root / domain / application / environment / execution_id).resolve()

        if not execution_path.is_relative_to(report_root):
            raise ValueError("Unsafe report directory")

        execution_path.mkdir(parents=True, exist_ok=False)

        return {
            "execution_id": execution_id,
            "created_at_utc": datetime.now(UTC).isoformat(),
            "domain": domain,
            "application": application,
            "environment": environment,
            "execution_path": execution_path,
            "html_report": (execution_path / "execution_report.html"),
        }
