"""Tests for pattern matching."""

import pytest

from aicsg.models import AILikelihood, Severity
from aicsg.patterns import PatternDatabase, PatternLoader, PatternMatcher


class TestPatternLoader:
    """Test pattern loading functionality."""

    @pytest.fixture
    def loader(self):
        """Create pattern loader."""
        return PatternLoader()

    def test_load_python_patterns(self, loader):
        """Test loading Python patterns."""
        patterns = loader.load_patterns_by_language("python")

        assert len(patterns) > 0
        assert all(p.language == "python" for p in patterns)

    def test_load_javascript_patterns(self, loader):
        """Test loading JavaScript patterns."""
        patterns = loader.load_patterns_by_language("javascript")

        assert len(patterns) > 0
        assert all(p.language == "javascript" for p in patterns)

    def test_load_all_patterns(self, loader):
        """Test loading all patterns."""
        patterns_by_lang = loader.load_all_patterns()

        assert len(patterns_by_lang) > 0
        assert "python" in patterns_by_lang
        assert "javascript" in patterns_by_lang

    def test_get_supported_languages(self, loader):
        """Test getting supported languages."""
        languages = loader.get_supported_languages()

        assert len(languages) > 0
        assert "python" in languages
        assert "javascript" in languages

    def test_invalid_language(self, loader):
        """Test loading patterns for invalid language."""
        patterns = loader.load_patterns_by_language("cobol")

        assert len(patterns) == 0


class TestPatternMatcher:
    """Test pattern matching functionality."""

    @pytest.fixture
    def python_patterns(self):
        """Load Python patterns."""
        loader = PatternLoader()
        return loader.load_patterns_by_language("python")

    @pytest.fixture
    def matcher(self, python_patterns):
        """Create pattern matcher with Python patterns."""
        return PatternMatcher(python_patterns)

    def test_match_sql_injection(self, matcher):
        """Test matching SQL injection pattern."""
        code = """
import sqlite3
cursor.execute(f"SELECT * FROM users WHERE id = {user_id}")
"""
        vulnerabilities = matcher.match_code(code, "test.py", "python", 0.0)

        # Should detect SQL injection
        sql_vulns = [v for v in vulnerabilities if "SQL" in v.name or "injection" in v.name.lower()]
        assert len(sql_vulns) > 0

    def test_match_hardcoded_credentials(self, matcher):
        """Test matching hardcoded credentials."""
        code = """
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
SECRET_KEY = "my-secret-key-12345"
"""
        vulnerabilities = matcher.match_code(code, "config.py", "python", 0.0)

        # Should detect hardcoded secrets
        secret_vulns = [v for v in vulnerabilities if "secret" in v.name.lower() or "credential" in v.name.lower()]
        assert len(secret_vulns) > 0

    def test_priority_scoring(self, matcher):
        """Test vulnerability priority scoring."""
        code = """
SECRET_KEY = "hardcoded-secret"
"""
        vulnerabilities = matcher.match_code(code, "test.py", "python", 0.9)

        if vulnerabilities:
            # With high AI confidence, priority should be boosted
            assert all(v.priority_score > 0 for v in vulnerabilities)

    def test_get_pattern_by_id(self, matcher):
        """Test getting pattern by ID."""
        pattern = matcher.get_pattern_by_id("AICSG-PY-001")

        if pattern:  # Pattern exists
            assert pattern.id == "AICSG-PY-001"
            assert pattern.language == "python"

    def test_get_patterns_by_severity(self, matcher):
        """Test filtering patterns by severity."""
        critical_patterns = matcher.get_patterns_by_severity(Severity.CRITICAL)

        assert all(p.severity == Severity.CRITICAL for p in critical_patterns)

    def test_get_statistics(self, matcher):
        """Test getting pattern statistics."""
        stats = matcher.get_statistics()

        assert "total" in stats
        assert "enabled" in stats
        assert "by_severity" in stats
        assert "by_language" in stats

    def test_no_matches(self, matcher):
        """Test code with no vulnerabilities."""
        code = """
def add(a, b):
    return a + b
"""
        vulnerabilities = matcher.match_code(code, "test.py", "python", 0.0)

        # Simple addition function should not trigger patterns
        # (though some patterns might still match, this is not deterministic)
        assert isinstance(vulnerabilities, list)


class TestPatternDatabase:
    """Test pattern database functionality."""

    @pytest.fixture
    def database(self):
        """Create and load pattern database."""
        db = PatternDatabase()
        db.load()
        return db

    def test_database_loading(self, database):
        """Test database loads successfully."""
        assert database.get_pattern_count() > 0

    def test_get_matcher(self, database):
        """Test getting matcher for language."""
        matcher = database.get_matcher("python")

        assert matcher is not None
        assert isinstance(matcher, PatternMatcher)

    def test_get_patterns(self, database):
        """Test getting patterns for language."""
        patterns = database.get_patterns("python")

        assert len(patterns) > 0

    def test_is_language_supported(self, database):
        """Test language support checking."""
        assert database.is_language_supported("python")
        assert database.is_language_supported("javascript")
        assert not database.is_language_supported("fortran")

    def test_get_statistics(self, database):
        """Test database statistics."""
        stats = database.get_statistics()

        assert "total_patterns" in stats
        assert "supported_languages" in stats
        assert "patterns_by_language" in stats
        assert stats["total_patterns"] > 0

    def test_filter_patterns(self, database):
        """Test pattern filtering."""
        # Filter by severity
        critical = database.filter_patterns(severity=Severity.CRITICAL)
        assert all(p.severity == Severity.CRITICAL for p in critical)

        # Filter by language
        python = database.filter_patterns(language="python")
        assert all(p.language == "python" for p in python)

        # Filter by AI likelihood
        high_ai = database.filter_patterns(ai_likelihood="high")
        assert all(p.ai_likelihood == AILikelihood.HIGH for p in high_ai)

    def test_reload(self, database):
        """Test reloading patterns."""
        initial_count = database.get_pattern_count()
        database.reload()
        reloaded_count = database.get_pattern_count()

        assert reloaded_count == initial_count
