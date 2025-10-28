"""AI Code Security Guardian - Security scanner for AI-generated code."""

__version__ = "1.0.0"
__author__ = "Jose Estrada"
__license__ = "MIT"

from .core import AICodeDetector, SecurityScanner
from .models import (
    AICSGConfig,
    AIDetectionResult,
    AILikelihood,
    ScanResult,
    Severity,
    Vulnerability,
)

__all__ = [
    "__version__",
    "__author__",
    "__license__",
    "SecurityScanner",
    "AICodeDetector",
    "AICSGConfig",
    "ScanResult",
    "Vulnerability",
    "Severity",
    "AILikelihood",
    "AIDetectionResult",
]
