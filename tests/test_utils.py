"""Tests for utility functions."""

from pathlib import Path

import pytest

from aicsg.models import ScanResult, Severity, Vulnerability
from aicsg.utils import (
    calculate_risk_score,
    count_lines_of_code,
    detect_language,
    format_duration,
    get_risk_level,
)


class TestFileUtils:
    """Test file utility functions."""

    def test_detect_language_python(self):
        """Test Python language detection."""
        assert detect_language(Path("test.py")) == "python"
        assert detect_language(Path("script.pyw")) == "python"

    def test_detect_language_javascript(self):
        """Test JavaScript language detection."""
        assert detect_language(Path("app.js")) == "javascript"
        assert detect_language(Path("component.jsx")) == "javascript"
        assert detect_language(Path("app.ts")) == "javascript"
        assert detect_language(Path("component.tsx")) == "javascript"

    def test_detect_language_java(self):
        """Test Java language detection."""
        assert detect_language(Path("Main.java")) == "java"

    def test_detect_language_go(self):
        """Test Go language detection."""
        assert detect_language(Path("main.go")) == "go"

    def test_detect_language_unsupported(self):
        """Test unsupported file types."""
        assert detect_language(Path("readme.txt")) is None
        assert detect_language(Path("image.png")) is None

    def test_count_lines_of_code(self):
        """Test line counting."""
        code = """
# Comment
def hello():
    print("Hello")

    # Another comment
    return True
"""
        count = count_lines_of_code(code)
        assert count >= 3  # At least the non-comment lines


class TestMetrics:
    """Test metrics utility functions."""

    @pytest.fixture
    def mock_scan_result(self):
        """Create a mock scan result."""
        vulnerabilities = [
            Vulnerability(
                id="TEST-001",
                name="Test Critical",
                severity=Severity.CRITICAL,
                description="Test",
                file_path="test.py",
                line_number=1,
                code_snippet="test",
                ai_likelihood="high",
                ai_confidence=0.9,
                remediation="Fix it",
                priority_score=90.0,
            ),
            Vulnerability(
                id="TEST-002",
                name="Test High",
                severity=Severity.HIGH,
                description="Test",
                file_path="test.py",
                line_number=2,
                code_snippet="test",
                ai_likelihood="medium",
                ai_confidence=0.7,
                remediation="Fix it",
                priority_score=70.0,
            ),
        ]

        return ScanResult(
            scan_id="test-123",
            timestamp="2025-01-01T00:00:00",
            scanner_version="1.0.0",
            config={},
            total_files_scanned=10,
            total_lines_of_code=1000,
            scan_duration_seconds=5.5,
            vulnerabilities=vulnerabilities,
            vulnerability_count_by_severity={
                Severity.CRITICAL: 1,
                Severity.HIGH: 1,
            },
            ai_generated_files=["test.py"],
            ai_code_percentage=10.0,
            risk_score=0.0,
        )

    def test_calculate_risk_score(self, mock_scan_result):
        """Test risk score calculation."""
        score = calculate_risk_score(mock_scan_result)

        assert 0 <= score <= 100
        assert score > 0  # Should have some risk due to vulnerabilities

    def test_get_risk_level(self):
        """Test risk level categorization."""
        assert get_risk_level(80) == "CRITICAL"
        assert get_risk_level(60) == "HIGH"
        assert get_risk_level(40) == "MEDIUM"
        assert get_risk_level(20) == "LOW"
        assert get_risk_level(5) == "MINIMAL"

    def test_format_duration(self):
        """Test duration formatting."""
        assert "s" in format_duration(45.5)
        assert "m" in format_duration(125)
        assert "h" in format_duration(3700)

    def test_scan_result_methods(self, mock_scan_result):
        """Test ScanResult helper methods."""
        assert mock_scan_result.get_critical_count() == 1
        assert mock_scan_result.get_high_count() == 1
        assert mock_scan_result.get_total_vulnerabilities() == 2
        assert mock_scan_result.has_critical_issues() is True


class TestReportGeneration:
    """Test report generation utilities."""

    @pytest.fixture
    def mock_scan_result(self):
        """Create a minimal scan result for testing."""
        return ScanResult(
            scan_id="test-456",
            timestamp="2025-01-01T00:00:00",
            scanner_version="1.0.0",
            config={},
            total_files_scanned=5,
            total_lines_of_code=500,
            scan_duration_seconds=2.5,
            vulnerabilities=[],
            vulnerability_count_by_severity={},
            ai_generated_files=[],
            ai_code_percentage=0.0,
            risk_score=0.0,
        )

    def test_json_report_generation(self, mock_scan_result):
        """Test JSON report generation."""
        from aicsg.reports import JSONReportGenerator

        generator = JSONReportGenerator(pretty=True)
        json_output = generator.generate(mock_scan_result)

        assert isinstance(json_output, str)
        assert "scan_id" in json_output
        assert "test-456" in json_output

    def test_json_report_save(self, mock_scan_result, tmp_path):
        """Test saving JSON report to file."""
        from aicsg.reports import JSONReportGenerator

        generator = JSONReportGenerator(pretty=True)
        output_file = tmp_path / "report.json"

        generator.save(mock_scan_result, output_file)

        assert output_file.exists()
        content = output_file.read_text()
        assert "scan_id" in content

    def test_html_report_generation(self, mock_scan_result):
        """Test HTML report generation."""
        from aicsg.reports import HTMLReportGenerator

        generator = HTMLReportGenerator()
        html_output = generator.generate(mock_scan_result)

        assert isinstance(html_output, str)
        assert "<!DOCTYPE html>" in html_output
        assert "AI Code Security Guardian" in html_output

    def test_html_report_save(self, mock_scan_result, tmp_path):
        """Test saving HTML report to file."""
        from aicsg.reports import HTMLReportGenerator

        generator = HTMLReportGenerator()
        output_file = tmp_path / "report.html"

        generator.save(mock_scan_result, output_file)

        assert output_file.exists()
        content = output_file.read_text()
        assert "<!DOCTYPE html>" in content
