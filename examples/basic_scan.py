"""Example: Basic scan usage."""

from pathlib import Path

from aicsg import AICSGConfig, SecurityScanner

# Create scanner with default configuration
scanner = SecurityScanner()

# Scan a directory
result = scanner.scan_directory(Path("./src"))

# Print results
print(f"Scanned {result.total_files_scanned} files")
print(f"Found {len(result.vulnerabilities)} vulnerabilities")
print(f"Risk Score: {result.risk_score}/100")
print(f"AI-Generated Code: {result.ai_code_percentage:.1f}%")

# Print critical issues
critical_vulns = [v for v in result.vulnerabilities if v.severity.value == "CRITICAL"]
print(f"\nCritical Issues: {len(critical_vulns)}")
for vuln in critical_vulns:
    print(f"  - {vuln.name} in {vuln.file_path}:{vuln.line_number}")
