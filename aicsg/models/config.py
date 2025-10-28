"""Configuration data models."""

from typing import Optional

from pydantic import BaseModel, Field

from .vulnerability import Severity


class ScanConfig(BaseModel):
    """Configuration for scanning operations."""

    languages: list[str] = Field(
        default_factory=lambda: ["python", "javascript", "java", "go"],
        description="Languages to scan",
    )
    exclude_paths: list[str] = Field(
        default_factory=lambda: ["node_modules/", "venv/", ".git/", "*.test.js"],
        description="Paths to exclude from scanning",
    )
    severity_threshold: Severity = Field(
        Severity.LOW, description="Minimum severity to report"
    )


class AIDetectionConfig(BaseModel):
    """Configuration for AI detection."""

    enabled: bool = Field(True, description="Enable AI detection")
    confidence_threshold: float = Field(
        0.7, ge=0.0, le=1.0, description="Minimum confidence to flag as AI"
    )


class OutputConfig(BaseModel):
    """Configuration for output formatting."""

    format: str = Field("terminal", description="Output format: terminal, json, or html")
    verbosity: str = Field("normal", description="Verbosity: quiet, normal, or verbose")
    output_file: Optional[str] = Field(None, description="Output file path (optional)")


class IntegrationsConfig(BaseModel):
    """Configuration for integrations."""

    github_actions: bool = Field(False, description="Enable GitHub Actions integration")
    pre_commit_hook: bool = Field(False, description="Enable pre-commit hook")


class AICSGConfig(BaseModel):
    """Complete AICSG configuration."""

    version: str = Field("1.0", description="Config file version")
    scan: ScanConfig = Field(default_factory=ScanConfig)
    ai_detection: AIDetectionConfig = Field(default_factory=AIDetectionConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    integrations: IntegrationsConfig = Field(default_factory=IntegrationsConfig)

    class Config:
        """Pydantic configuration."""

        use_enum_values = False
