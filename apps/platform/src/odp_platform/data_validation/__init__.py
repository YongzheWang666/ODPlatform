"""data_validation 公共 API。"""

from odp_platform.data_validation.registry import (
    CheckContext,
    CheckEntry,
    CheckResult,
    CheckSeverity,
    check,
    get_all_checks,
    get_check,
    list_check_names,
)
from odp_platform.data_validation.snapshot import (
    DatasetSnapshot,
    SplitStats,
    build_snapshot,
)
from odp_platform.data_validation.service import (
    run_all_checks,
    validate_dataset,
)
from odp_platform.data_validation.report import ValidationReport
from odp_platform.data_validation.render import render_to_logger

__all__ = [
    "CheckContext",
    "CheckEntry",
    "CheckResult",
    "CheckSeverity",
    "check",
    "get_all_checks",
    "get_check",
    "list_check_names",
    "DatasetSnapshot",
    "SplitStats",
    "build_snapshot",
    "run_all_checks",
    "validate_dataset",
    "ValidationReport",
    "render_to_logger",
]