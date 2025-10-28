"""Data models for AI Code Security Guardian."""

from .config import (
    AICSGConfig,
    AIDetectionConfig,
    IntegrationsConfig,
    OutputConfig,
    ScanConfig,
)
from .scan_result import ScanResult, ScanStatistics
from .vulnerability import (
    AIDetectionResult,
    AILikelihood,
    PatternDefinition,
    Severity,
    Vulnerability,
)

__all__ = [
    # Vulnerability models
    "Vulnerability",
    "Severity",
    "AILikelihood",
    "AIDetectionResult",
    "PatternDefinition",
    # Scan result models
    "ScanResult",
    "ScanStatistics",
    # Configuration models
    "AICSGConfig",
    "ScanConfig",
    "AIDetectionConfig",
    "OutputConfig",
    "IntegrationsConfig",
]
