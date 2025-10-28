"""Example: Using custom configuration."""

from pathlib import Path

from aicsg import AICSGConfig, SecurityScanner, Severity

# Create custom configuration
config = AICSGConfig()

# Customize scan settings
config.scan.languages = ["python", "javascript"]
config.scan.severity_threshold = Severity.HIGH
config.scan.exclude_paths.extend([
    "migrations/",
    "tests/",
])

# Customize AI detection
config.ai_detection.enabled = True
config.ai_detection.confidence_threshold = 0.8  # More strict

# Create scanner with custom config
scanner = SecurityScanner(config)

# Scan
result = scanner.scan_directory(Path("./my_project"))

# Filter to show only AI-generated code issues
ai_vulns = [
    v for v in result.vulnerabilities
    if v.ai_confidence >= config.ai_detection.confidence_threshold
]

print(f"\nVulnerabilities in AI-Generated Code: {len(ai_vulns)}")
for vuln in ai_vulns:
    print(f"  [{vuln.severity.value}] {vuln.name}")
    print(f"    File: {vuln.file_path}:{vuln.line_number}")
    print(f"    AI Confidence: {vuln.ai_confidence:.2f}")
    print()
