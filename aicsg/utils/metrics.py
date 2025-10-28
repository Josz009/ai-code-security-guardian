"""Code metrics and risk scoring utilities."""

import logging
from typing import Any

from aicsg.models import ScanResult, Severity

logger = logging.getLogger(__name__)


def calculate_risk_score(scan_result: ScanResult) -> float:
    """Calculate overall risk score for a scan result.

    Score calculation (0-100):
    - Critical vulnerabilities: 15 points each (max 45)
    - High vulnerabilities: 8 points each (max 32)
    - Medium vulnerabilities: 4 points each (max 16)
    - Low vulnerabilities: 1 point each (max 5)
    - AI-generated code percentage: 0-2 points

    Args:
        scan_result: Scan result to score

    Returns:
        Risk score (0-100)
    """
    score = 0.0

    # Count vulnerabilities by severity
    critical_count = scan_result.vulnerability_count_by_severity.get(Severity.CRITICAL, 0)
    high_count = scan_result.vulnerability_count_by_severity.get(Severity.HIGH, 0)
    medium_count = scan_result.vulnerability_count_by_severity.get(Severity.MEDIUM, 0)
    low_count = scan_result.vulnerability_count_by_severity.get(Severity.LOW, 0)

    # Calculate vulnerability score
    score += min(critical_count * 15, 45)
    score += min(high_count * 8, 32)
    score += min(medium_count * 4, 16)
    score += min(low_count * 1, 5)

    # Add AI code percentage factor (0-2 points)
    ai_factor = (scan_result.ai_code_percentage / 100) * 2
    score += ai_factor

    return min(score, 100.0)


def get_risk_level(risk_score: float) -> str:
    """Get risk level category from score.

    Args:
        risk_score: Risk score (0-100)

    Returns:
        Risk level: 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW', or 'MINIMAL'
    """
    if risk_score >= 70:
        return "CRITICAL"
    elif risk_score >= 50:
        return "HIGH"
    elif risk_score >= 30:
        return "MEDIUM"
    elif risk_score >= 10:
        return "LOW"
    else:
        return "MINIMAL"


def calculate_fix_priority(vulnerabilities: list[Any]) -> list[Any]:
    """Sort vulnerabilities by fix priority.

    Args:
        vulnerabilities: List of Vulnerability objects

    Returns:
        Sorted list of vulnerabilities (highest priority first)
    """
    return sorted(vulnerabilities, key=lambda v: v.priority_score, reverse=True)


def get_top_vulnerabilities(vulnerabilities: list[Any], count: int = 5) -> list[Any]:
    """Get top N most critical vulnerabilities.

    Args:
        vulnerabilities: List of Vulnerability objects
        count: Number of top vulnerabilities to return

    Returns:
        List of top vulnerabilities
    """
    sorted_vulns = calculate_fix_priority(vulnerabilities)
    return sorted_vulns[:count]


def calculate_security_metrics(scan_result: ScanResult) -> dict[str, Any]:
    """Calculate comprehensive security metrics.

    Args:
        scan_result: Scan result

    Returns:
        Dictionary of security metrics
    """
    total_vulns = scan_result.get_total_vulnerabilities()
    critical_count = scan_result.get_critical_count()
    high_count = scan_result.get_high_count()
    medium_count = scan_result.get_medium_count()
    low_count = scan_result.get_low_count()

    # Calculate percentages
    critical_pct = (critical_count / total_vulns * 100) if total_vulns > 0 else 0
    high_pct = (high_count / total_vulns * 100) if total_vulns > 0 else 0

    # Vulnerabilities per file
    files_scanned = scan_result.total_files_scanned
    vulns_per_file = total_vulns / files_scanned if files_scanned > 0 else 0

    # Vulnerabilities per 1000 lines of code
    loc = scan_result.total_lines_of_code
    vulns_per_kloc = (total_vulns / loc * 1000) if loc > 0 else 0

    return {
        "total_vulnerabilities": total_vulns,
        "critical_count": critical_count,
        "high_count": high_count,
        "medium_count": medium_count,
        "low_count": low_count,
        "critical_percentage": round(critical_pct, 1),
        "high_percentage": round(high_pct, 1),
        "vulnerabilities_per_file": round(vulns_per_file, 2),
        "vulnerabilities_per_kloc": round(vulns_per_kloc, 2),
        "risk_score": scan_result.risk_score,
        "risk_level": get_risk_level(scan_result.risk_score),
        "ai_code_percentage": round(scan_result.ai_code_percentage, 1),
    }


def estimate_fix_time(vulnerabilities: list[Any]) -> dict[str, int]:
    """Estimate time to fix vulnerabilities.

    Estimates:
    - CRITICAL: 4 hours each
    - HIGH: 2 hours each
    - MEDIUM: 1 hour each
    - LOW: 30 minutes each
    - INFO: 15 minutes each

    Args:
        vulnerabilities: List of Vulnerability objects

    Returns:
        Dictionary with time estimates in minutes
    """
    time_estimates = {
        Severity.CRITICAL: 240,  # 4 hours
        Severity.HIGH: 120,  # 2 hours
        Severity.MEDIUM: 60,  # 1 hour
        Severity.LOW: 30,  # 30 minutes
        Severity.INFO: 15,  # 15 minutes
    }

    total_minutes = 0
    by_severity = {}

    for vuln in vulnerabilities:
        time = time_estimates.get(vuln.severity, 30)
        total_minutes += time
        by_severity[vuln.severity.value] = by_severity.get(vuln.severity.value, 0) + time

    return {
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 1),
        "total_days": round(total_minutes / (60 * 8), 1),  # 8-hour workday
        "by_severity": by_severity,
    }


def group_vulnerabilities_by_file(vulnerabilities: list[Any]) -> dict[str, list[Any]]:
    """Group vulnerabilities by file path.

    Args:
        vulnerabilities: List of Vulnerability objects

    Returns:
        Dictionary mapping file paths to vulnerability lists
    """
    grouped: dict[str, list[Any]] = {}

    for vuln in vulnerabilities:
        if vuln.file_path not in grouped:
            grouped[vuln.file_path] = []
        grouped[vuln.file_path].append(vuln)

    return grouped


def group_vulnerabilities_by_severity(vulnerabilities: list[Any]) -> dict[str, list[Any]]:
    """Group vulnerabilities by severity.

    Args:
        vulnerabilities: List of Vulnerability objects

    Returns:
        Dictionary mapping severity levels to vulnerability lists
    """
    grouped: dict[str, list[Any]] = {
        "CRITICAL": [],
        "HIGH": [],
        "MEDIUM": [],
        "LOW": [],
        "INFO": [],
    }

    for vuln in vulnerabilities:
        severity_key = vuln.severity.value
        if severity_key in grouped:
            grouped[severity_key].append(vuln)

    return grouped


def get_most_vulnerable_files(
    vulnerabilities: list[Any], count: int = 10
) -> list[tuple[str, int]]:
    """Get files with the most vulnerabilities.

    Args:
        vulnerabilities: List of Vulnerability objects
        count: Number of files to return

    Returns:
        List of (file_path, vulnerability_count) tuples
    """
    grouped = group_vulnerabilities_by_file(vulnerabilities)

    # Sort by count
    sorted_files = sorted(grouped.items(), key=lambda x: len(x[1]), reverse=True)

    return [(path, len(vulns)) for path, vulns in sorted_files[:count]]


def calculate_scan_efficiency(scan_result: ScanResult) -> dict[str, Any]:
    """Calculate scan efficiency metrics.

    Args:
        scan_result: Scan result

    Returns:
        Dictionary of efficiency metrics
    """
    duration = scan_result.scan_duration_seconds
    files_scanned = scan_result.total_files_scanned
    loc = scan_result.total_lines_of_code

    return {
        "duration_seconds": duration,
        "duration_formatted": format_duration(duration),
        "files_per_second": round(files_scanned / duration, 2) if duration > 0 else 0,
        "lines_per_second": round(loc / duration, 2) if duration > 0 else 0,
        "average_file_size": round(loc / files_scanned, 0) if files_scanned > 0 else 0,
    }


def format_duration(seconds: float) -> str:
    """Format duration in human-readable form.

    Args:
        seconds: Duration in seconds

    Returns:
        Formatted duration string
    """
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"
