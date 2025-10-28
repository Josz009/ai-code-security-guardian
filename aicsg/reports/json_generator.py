"""JSON report generator."""

import json
import logging
from pathlib import Path
from typing import Any

from aicsg.models import ScanResult

logger = logging.getLogger(__name__)


class JSONReportGenerator:
    """Generates JSON reports from scan results."""

    def __init__(self, pretty: bool = True) -> None:
        """Initialize JSON report generator.

        Args:
            pretty: Whether to format JSON with indentation
        """
        self.pretty = pretty

    def generate(self, scan_result: ScanResult) -> str:
        """Generate JSON report.

        Args:
            scan_result: Scan result to report on

        Returns:
            JSON string
        """
        report_data = self._build_report_data(scan_result)

        if self.pretty:
            return json.dumps(report_data, indent=2, default=str)
        else:
            return json.dumps(report_data, default=str)

    def save(self, scan_result: ScanResult, output_path: Path) -> None:
        """Save JSON report to file.

        Args:
            scan_result: Scan result to report on
            output_path: Path to save report
        """
        logger.info(f"Saving JSON report to {output_path}")

        json_content = self.generate(scan_result)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_content)

        logger.info(f"JSON report saved successfully ({len(json_content)} bytes)")

    def _build_report_data(self, scan_result: ScanResult) -> dict[str, Any]:
        """Build report data dictionary.

        Args:
            scan_result: Scan result

        Returns:
            Report data dictionary
        """
        # Convert vulnerabilities to dicts
        vulnerabilities = [
            {
                "id": v.id,
                "name": v.name,
                "severity": v.severity.value,
                "description": v.description,
                "file_path": v.file_path,
                "line_number": v.line_number,
                "column_number": v.column_number,
                "code_snippet": v.code_snippet,
                "ai_likelihood": v.ai_likelihood.value,
                "ai_confidence": v.ai_confidence,
                "cwe_id": v.cwe_id,
                "owasp_category": v.owasp_category,
                "remediation": v.remediation,
                "references": v.references,
                "priority_score": v.priority_score,
            }
            for v in scan_result.vulnerabilities
        ]

        # Convert severity counts
        severity_counts = {
            k.value: v for k, v in scan_result.vulnerability_count_by_severity.items()
        }

        return {
            "scan_metadata": {
                "scan_id": scan_result.scan_id,
                "timestamp": scan_result.timestamp,
                "scanner_version": scan_result.scanner_version,
                "duration_seconds": scan_result.scan_duration_seconds,
            },
            "summary": {
                "total_files_scanned": scan_result.total_files_scanned,
                "total_lines_of_code": scan_result.total_lines_of_code,
                "total_vulnerabilities": len(scan_result.vulnerabilities),
                "risk_score": scan_result.risk_score,
                "ai_code_percentage": scan_result.ai_code_percentage,
            },
            "vulnerability_counts": severity_counts,
            "ai_generated_files": scan_result.ai_generated_files,
            "vulnerabilities": vulnerabilities,
            "config": scan_result.config,
        }
