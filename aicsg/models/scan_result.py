"""Data models for scan results."""

from typing import Any

from pydantic import BaseModel, Field

from .vulnerability import Severity, Vulnerability


class ScanResult(BaseModel):
    """Complete result of a security scan."""

    scan_id: str = Field(..., description="Unique scan identifier")
    timestamp: str = Field(..., description="ISO 8601 timestamp of scan")
    scanner_version: str = Field(..., description="Version of scanner used")
    config: dict[str, Any] = Field(default_factory=dict, description="Configuration used")

    # Summary statistics
    total_files_scanned: int = Field(..., description="Number of files scanned")
    total_lines_of_code: int = Field(..., description="Total lines of code analyzed")
    scan_duration_seconds: float = Field(..., description="Duration of scan in seconds")

    # Vulnerabilities
    vulnerabilities: list[Vulnerability] = Field(
        default_factory=list, description="List of vulnerabilities found"
    )
    vulnerability_count_by_severity: dict[Severity, int] = Field(
        default_factory=dict, description="Count of vulnerabilities by severity"
    )

    # AI Detection
    ai_generated_files: list[str] = Field(
        default_factory=list, description="Files identified as AI-generated"
    )
    ai_code_percentage: float = Field(
        0.0, ge=0.0, le=100.0, description="Percentage of code identified as AI-generated"
    )

    # Metrics
    risk_score: float = Field(
        0.0, ge=0.0, le=100.0, description="Overall risk score (0-100)"
    )

    class Config:
        """Pydantic configuration."""

        use_enum_values = False

    def get_critical_count(self) -> int:
        """Get count of critical vulnerabilities."""
        return self.vulnerability_count_by_severity.get(Severity.CRITICAL, 0)

    def get_high_count(self) -> int:
        """Get count of high severity vulnerabilities."""
        return self.vulnerability_count_by_severity.get(Severity.HIGH, 0)

    def get_medium_count(self) -> int:
        """Get count of medium severity vulnerabilities."""
        return self.vulnerability_count_by_severity.get(Severity.MEDIUM, 0)

    def get_low_count(self) -> int:
        """Get count of low severity vulnerabilities."""
        return self.vulnerability_count_by_severity.get(Severity.LOW, 0)

    def get_info_count(self) -> int:
        """Get count of info-level findings."""
        return self.vulnerability_count_by_severity.get(Severity.INFO, 0)

    def get_total_vulnerabilities(self) -> int:
        """Get total count of all vulnerabilities."""
        return len(self.vulnerabilities)

    def has_critical_issues(self) -> bool:
        """Check if scan found any critical issues."""
        return self.get_critical_count() > 0


class ScanStatistics(BaseModel):
    """Statistics about scanned code."""

    total_files: int = Field(0, description="Total files analyzed")
    files_by_language: dict[str, int] = Field(
        default_factory=dict, description="File count by language"
    )
    total_lines: int = Field(0, description="Total lines of code")
    lines_by_language: dict[str, int] = Field(
        default_factory=dict, description="Line count by language"
    )
    ai_generated_count: int = Field(0, description="Number of AI-generated files")
    ai_generated_percentage: float = Field(
        0.0, ge=0.0, le=100.0, description="Percentage of AI-generated files"
    )
