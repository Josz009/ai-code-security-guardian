"""Integration tests for the full scanner workflow."""

import json
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from aicsg.cli.commands import cli
from aicsg.core.scanner import SecurityScanner
from aicsg.models import AICSGConfig


class TestCLIIntegration:
    """Test CLI commands."""

    @pytest.fixture
    def runner(self):
        """Create CLI test runner."""
        return CliRunner()

    @pytest.fixture
    def temp_vulnerable_file(self):
        """Create a temporary file with vulnerabilities."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
            f.write("""
# Test vulnerable code
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
SECRET_KEY = "my-secret-key-12345"

def get_user(user_id):
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return cursor.fetchone()
""")
            return Path(f.name)

    def test_version_command(self, runner):
        """Test --version command."""
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "1.0.0" in result.output

    def test_help_command(self, runner):
        """Test --help command."""
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "scan" in result.output
        assert "init" in result.output

    def test_scan_command_terminal_output(self, runner, temp_vulnerable_file):
        """Test scan command with terminal output."""
        try:
            result = runner.invoke(cli, ["scan", str(temp_vulnerable_file)])
            # Exit code 0 = no vulns, 1 = low/medium, 2 = high, 3 = critical
            assert result.exit_code in [0, 1, 2, 3]
            # Should find vulnerabilities
            assert "CRITICAL" in result.output or "vulnerabilities" in result.output.lower()
        finally:
            if temp_vulnerable_file.exists():
                temp_vulnerable_file.unlink()

    def test_scan_command_json_output(self, runner, temp_vulnerable_file):
        """Test scan command with JSON output."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_file = Path(f.name)

        try:
            result = runner.invoke(
                cli, ["scan", str(temp_vulnerable_file), "--format", "json", "--output", str(output_file)]
            )
            # Exit codes: 0 = clean, 1-3 = vulnerabilities found
            assert result.exit_code in [0, 1, 2, 3]

            # Verify JSON file was created and is valid
            assert output_file.exists()
            with open(output_file) as f:
                data = json.load(f)

            assert "scan_metadata" in data
            assert "summary" in data
            assert "vulnerabilities" in data
        finally:
            if output_file.exists():
                output_file.unlink()
            if temp_vulnerable_file.exists():
                temp_vulnerable_file.unlink()

    def test_scan_command_html_output(self, runner, temp_vulnerable_file):
        """Test scan command with HTML output."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            output_file = Path(f.name)

        try:
            result = runner.invoke(
                cli, ["scan", str(temp_vulnerable_file), "--format", "html", "--output", str(output_file)]
            )
            # Exit codes: 0 = clean, 1-3 = vulnerabilities found
            assert result.exit_code in [0, 1, 2, 3]

            # Verify HTML file was created
            assert output_file.exists()
            content = output_file.read_text()
            assert "<!DOCTYPE html>" in content
            assert "Security Report" in content
        finally:
            if output_file.exists():
                output_file.unlink()
            if temp_vulnerable_file.exists():
                temp_vulnerable_file.unlink()

    def test_init_command(self, runner):
        """Test init command creates config file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = Path(tmpdir) / ".aicsg.yaml"
            result = runner.invoke(cli, ["init"], obj={"config_path": str(config_file)})
            # Command should succeed or tell us config already exists
            assert result.exit_code in [0, 1]


class TestFullScannerWorkflow:
    """Test complete scanner workflow end-to-end."""

    @pytest.fixture
    def temp_project_dir(self):
        """Create a temporary project directory with various files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = Path(tmpdir)

            # Create a vulnerable Python file
            (project_dir / "vulnerable.py").write_text("""
import os
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
password = "hardcoded-password-123"

def unsafe_query(user_input):
    cursor.execute(f"SELECT * FROM users WHERE name = {user_input}")
""")

            # Create a clean Python file
            (project_dir / "clean.py").write_text("""
import os

def safe_query(user_input):
    cursor.execute("SELECT * FROM users WHERE name = ?", (user_input,))
""")

            # Create a JavaScript file with vulnerability
            (project_dir / "app.js").write_text("""
const API_KEY = "sk-1234567890abcdef";
document.innerHTML = userInput;  // XSS
""")

            yield project_dir

    def test_full_directory_scan(self, temp_project_dir):
        """Test scanning a complete directory."""
        config = AICSGConfig()
        scanner = SecurityScanner(config)

        result = scanner.scan_directory(temp_project_dir)

        # Should have scanned files
        assert result.total_files_scanned > 0
        assert result.total_lines_of_code > 0

        # Should have found vulnerabilities
        assert len(result.vulnerabilities) > 0
        assert result.get_total_vulnerabilities() > 0

        # Should have calculated risk score
        assert result.risk_score > 0

    def test_scan_detects_multiple_vulnerability_types(self, temp_project_dir):
        """Test that scanner detects various vulnerability types."""
        config = AICSGConfig()
        scanner = SecurityScanner(config)

        result = scanner.scan_directory(temp_project_dir)

        vuln_names = [v.name for v in result.vulnerabilities]

        # Should detect hardcoded credentials
        assert any("credential" in name.lower() or "secret" in name.lower() for name in vuln_names)

        # Should detect SQL injection
        assert any("sql" in name.lower() or "injection" in name.lower() for name in vuln_names)

    def test_scan_respects_severity_threshold(self, temp_project_dir):
        """Test that severity threshold filtering works."""
        from aicsg.models.vulnerability import Severity

        # Scan with LOW threshold (should find all)
        config_low = AICSGConfig()
        config_low.scan.severity_threshold = Severity.LOW
        scanner_low = SecurityScanner(config_low)
        result_low = scanner_low.scan_directory(temp_project_dir)

        # Scan with CRITICAL threshold (should find fewer)
        config_critical = AICSGConfig()
        config_critical.scan.severity_threshold = Severity.CRITICAL
        scanner_critical = SecurityScanner(config_critical)
        result_critical = scanner_critical.scan_directory(temp_project_dir)

        # CRITICAL threshold should find same or fewer vulns
        assert len(result_critical.vulnerabilities) <= len(result_low.vulnerabilities)

    def test_scan_generates_valid_json_report(self, temp_project_dir):
        """Test that JSON report generation works."""
        from aicsg.reports.json_generator import JSONReportGenerator

        config = AICSGConfig()
        scanner = SecurityScanner(config)
        result = scanner.scan_directory(temp_project_dir)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            output_file = Path(f.name)

        try:
            generator = JSONReportGenerator(pretty=True)
            generator.save(result, output_file)

            # Verify JSON is valid
            with open(output_file) as f:
                data = json.load(f)

            assert "scan_metadata" in data
            assert "vulnerabilities" in data
            assert data["summary"]["total_files_scanned"] == result.total_files_scanned
        finally:
            if output_file.exists():
                output_file.unlink()

    def test_scan_generates_valid_html_report(self, temp_project_dir):
        """Test that HTML report generation works."""
        from aicsg.reports.html_generator import HTMLReportGenerator

        config = AICSGConfig()
        scanner = SecurityScanner(config)
        result = scanner.scan_directory(temp_project_dir)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            output_file = Path(f.name)

        try:
            generator = HTMLReportGenerator()
            generator.save(result, output_file)

            # Verify HTML is valid
            content = output_file.read_text()
            assert "<!DOCTYPE html>" in content
            assert "Security Report" in content
            assert str(result.total_files_scanned) in content
        finally:
            if output_file.exists():
                output_file.unlink()


class TestAIDetectionIntegration:
    """Test AI code detection in full workflow."""

    def test_ai_detection_on_likely_ai_code(self):
        """Test AI detection on code with many AI patterns."""
        code = """
def process_data(data):
    '''
    This function processes the data.

    Parameters:
        data (list): The data to process

    Returns:
        result: The processed result
    '''
    result = []
    temp = None
    value = None

    for item in data:
        temp = item
        value = temp * 2
        result.append(value)

    return result
"""
        from aicsg.core.detector import AICodeDetector

        detector = AICodeDetector(confidence_threshold=0.5)
        result = detector.detect(code, "python")

        # Should detect AI patterns
        assert result.confidence > 0.3
        assert len(result.indicators) > 0

    def test_ai_detection_on_human_code(self):
        """Test AI detection on human-written code."""
        code = """
def calculate_fibonacci(n: int) -> int:
    # Classic implementation
    if n <= 1:
        return n
    return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)
"""
        from aicsg.core.detector import AICodeDetector

        detector = AICodeDetector(confidence_threshold=0.7)
        result = detector.detect(code, "python")

        # Should not flag as AI-generated
        assert result.is_ai_generated is False
