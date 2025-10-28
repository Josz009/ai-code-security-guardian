"""Utility functions for AICSG."""

from .file_utils import (
    count_lines_of_code,
    detect_language,
    find_source_files,
    get_extensions_for_language,
    get_file_size,
    get_relative_path,
    get_supported_languages,
    is_text_file,
    load_gitignore_patterns,
    read_file_safe,
)
from .metrics import (
    calculate_fix_priority,
    calculate_risk_score,
    calculate_scan_efficiency,
    calculate_security_metrics,
    estimate_fix_time,
    format_duration,
    get_most_vulnerable_files,
    get_risk_level,
    get_top_vulnerabilities,
    group_vulnerabilities_by_file,
    group_vulnerabilities_by_severity,
)

__all__ = [
    # File utilities
    "detect_language",
    "is_text_file",
    "read_file_safe",
    "find_source_files",
    "count_lines_of_code",
    "get_file_size",
    "get_relative_path",
    "load_gitignore_patterns",
    "get_supported_languages",
    "get_extensions_for_language",
    # Metrics utilities
    "calculate_risk_score",
    "get_risk_level",
    "calculate_fix_priority",
    "get_top_vulnerabilities",
    "calculate_security_metrics",
    "estimate_fix_time",
    "group_vulnerabilities_by_file",
    "group_vulnerabilities_by_severity",
    "get_most_vulnerable_files",
    "calculate_scan_efficiency",
    "format_duration",
]
