"""Shared test fixtures and configuration."""

from pathlib import Path

import pytest

from aicsg.models import Severity, Vulnerability


@pytest.fixture
def sample_vulnerability():
    """Create a sample vulnerability for testing."""
    return Vulnerability(
        id="TEST-001",
        name="Test Vulnerability",
        severity=Severity.HIGH,
        description="This is a test vulnerability",
        file_path="test.py",
        line_number=42,
        code_snippet="vulnerable_code()",
        ai_likelihood="high",
        ai_confidence=0.85,
        cwe_id="CWE-79",
        owasp_category="A03:2021 - Injection",
        remediation="Fix by doing X, Y, and Z",
        references=["https://example.com/fix"],
        priority_score=75.0,
    )


@pytest.fixture
def vulnerable_python_code():
    """Sample Python code with vulnerabilities."""
    return """
import sqlite3

# Hardcoded secret
SECRET_KEY = "my-secret-key-12345"

def get_user(user_id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # SQL injection vulnerability
    query = f"SELECT * FROM users WHERE id = {user_id}"
    cursor.execute(query)

    return cursor.fetchone()

def hash_password(password):
    # Weak hashing
    import hashlib
    return hashlib.md5(password.encode()).hexdigest()
"""


@pytest.fixture
def vulnerable_javascript_code():
    """Sample JavaScript code with vulnerabilities."""
    return """
// Hardcoded JWT secret
const jwt = require('jsonwebtoken');
const JWT_SECRET = 'my-secret-key-12345';

function createToken(userId) {
    return jwt.sign({ userId }, JWT_SECRET);
}

// XSS vulnerability
function displayComment(comment) {
    document.getElementById('comments').innerHTML = comment;
}

// SQL injection
function getUser(userId) {
    const query = `SELECT * FROM users WHERE id = ${userId}`;
    db.query(query);
}
"""


@pytest.fixture
def safe_python_code():
    """Sample safe Python code."""
    return """
def calculate_fibonacci(n):
    if n <= 1:
        return n
    return calculate_fibonacci(n - 1) + calculate_fibonacci(n - 2)

def sort_list(items):
    return sorted(items)

class Calculator:
    def add(self, a, b):
        return a + b

    def multiply(self, a, b):
        return a * b
"""


@pytest.fixture
def temp_vulnerable_file(tmp_path, vulnerable_python_code):
    """Create a temporary file with vulnerable code."""
    file_path = tmp_path / "vulnerable.py"
    file_path.write_text(vulnerable_python_code)
    return file_path


@pytest.fixture
def temp_safe_file(tmp_path, safe_python_code):
    """Create a temporary file with safe code."""
    file_path = tmp_path / "safe.py"
    file_path.write_text(safe_python_code)
    return file_path


@pytest.fixture
def temp_project_dir(tmp_path, vulnerable_python_code, safe_python_code):
    """Create a temporary project directory with multiple files."""
    # Create directory structure
    src_dir = tmp_path / "src"
    src_dir.mkdir()

    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()

    # Create files
    (src_dir / "main.py").write_text(vulnerable_python_code)
    (src_dir / "utils.py").write_text(safe_python_code)
    (tests_dir / "test_main.py").write_text(safe_python_code)

    return tmp_path
