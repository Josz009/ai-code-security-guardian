"""Tests for the security scanner."""

from pathlib import Path

import pytest

from aicsg.core import SecurityScanner
from aicsg.models import AICSGConfig, Severity


class TestSecurityScanner:
    """Test security scanner functionality."""

    @pytest.fixture
    def scanner(self):
        """Create scanner instance."""
        config = AICSGConfig()
        return SecurityScanner(config)

    @pytest.fixture
    def vulnerable_python_file(self, tmp_path):
        """Create a temporary Python file with vulnerabilities."""
        file_path = tmp_path / "test.py"
        code = """
import sqlite3

def get_user(user_id):
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    # SQL injection vulnerability
    cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
    return cursor.fetchone()

# Hardcoded secret
SECRET_KEY = "my-secret-key-12345"
"""
        file_path.write_text(code)
        return file_path

    def test_scan_file(self, scanner, vulnerable_python_file):
        """Test scanning a single file."""
        result = scanner.scan_file(vulnerable_python_file)

        assert result.total_files_scanned == 1
        assert result.total_lines_of_code > 0
        assert len(result.vulnerabilities) > 0

    def test_scan_directory(self, scanner, tmp_path, vulnerable_python_file):
        """Test scanning a directory."""
        # vulnerable_python_file is already in tmp_path
        result = scanner.scan_directory(tmp_path)

        assert result.total_files_scanned >= 1
        assert isinstance(result.vulnerabilities, list)

    def test_severity_filtering(self, scanner, vulnerable_python_file):
        """Test severity threshold filtering."""
        # Set high severity threshold
        scanner.config.scan.severity_threshold = Severity.HIGH

        result = scanner.scan_file(vulnerable_python_file)

        # All returned vulnerabilities should be HIGH or CRITICAL
        for vuln in result.vulnerabilities:
            assert vuln.severity in [Severity.CRITICAL, Severity.HIGH]

    def test_language_support(self, scanner):
        """Test supported language detection."""
        stats = scanner.get_statistics()

        assert "supported_languages" in stats
        assert len(stats["supported_languages"]) > 0
        assert "python" in stats["supported_languages"]

    def test_empty_directory(self, scanner, tmp_path):
        """Test scanning an empty directory."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()

        result = scanner.scan_directory(empty_dir)

        assert result.total_files_scanned == 0
        assert len(result.vulnerabilities) == 0
        assert result.risk_score == 0.0

    def test_nonexistent_file(self, scanner):
        """Test scanning a non-existent file."""
        fake_path = Path("/nonexistent/file.py")
        result = scanner.scan_file(fake_path)

        assert result.total_files_scanned == 0

    def test_ai_detection_disabled(self, tmp_path):
        """Test scanner with AI detection disabled."""
        config = AICSGConfig()
        config.ai_detection.enabled = False

        scanner = SecurityScanner(config)

        file_path = tmp_path / "test.py"
        file_path.write_text("def process_data(data):\n    return data")

        result = scanner.scan_file(file_path)

        assert result.ai_code_percentage == 0.0
        assert len(result.ai_generated_files) == 0

    def test_scan_result_methods(self, scanner, vulnerable_python_file):
        """Test ScanResult helper methods."""
        result = scanner.scan_file(vulnerable_python_file)

        assert isinstance(result.get_total_vulnerabilities(), int)
        assert isinstance(result.has_critical_issues(), bool)
        assert result.get_critical_count() >= 0
        assert result.get_high_count() >= 0

    def test_unsupported_file_type(self, scanner, tmp_path):
        """Test scanning unsupported file types."""
        txt_file = tmp_path / "readme.txt"
        txt_file.write_text("This is a text file")

        result = scanner.scan_file(txt_file)

        # Should complete without errors but find no vulnerabilities
        assert result.total_files_scanned == 0
