"""Pattern database manager."""

import logging
from pathlib import Path

from aicsg.models import PatternDefinition, Severity

from .loader import PatternLoader
from .matcher import PatternMatcher

logger = logging.getLogger(__name__)


class PatternDatabase:
    """Manages vulnerability patterns and provides matching capabilities."""

    def __init__(self, patterns_dir: Path | None = None) -> None:
        """Initialize pattern database.

        Args:
            patterns_dir: Directory containing pattern YAML files
        """
        self.loader = PatternLoader(patterns_dir)
        self.patterns_by_language: dict[str, list[PatternDefinition]] = {}
        self.matchers_by_language: dict[str, PatternMatcher] = {}

    def load(self, languages: list[str] | None = None) -> None:
        """Load patterns for specified languages.

        Args:
            languages: List of languages to load patterns for.
                      If None, loads patterns for all supported languages.
        """
        if languages is None:
            self.patterns_by_language = self.loader.load_all_patterns()
        else:
            for language in languages:
                patterns = self.loader.load_patterns_by_language(language)
                if patterns:
                    self.patterns_by_language[language] = patterns

        # Create matchers for each language
        for language, patterns in self.patterns_by_language.items():
            self.matchers_by_language[language] = PatternMatcher(patterns)

        logger.info(
            f"Loaded patterns for {len(self.patterns_by_language)} "
            f"languages: {', '.join(self.patterns_by_language.keys())}"
        )

    def get_matcher(self, language: str) -> PatternMatcher | None:
        """Get pattern matcher for a specific language.

        Args:
            language: Programming language

        Returns:
            PatternMatcher instance or None if language not loaded
        """
        return self.matchers_by_language.get(language)

    def get_patterns(self, language: str) -> list[PatternDefinition]:
        """Get all patterns for a language.

        Args:
            language: Programming language

        Returns:
            List of pattern definitions
        """
        return self.patterns_by_language.get(language, [])

    def get_pattern_count(self, language: str | None = None) -> int:
        """Get count of loaded patterns.

        Args:
            language: Specific language, or None for total count

        Returns:
            Number of patterns
        """
        if language:
            return len(self.patterns_by_language.get(language, []))
        return sum(len(patterns) for patterns in self.patterns_by_language.values())

    def get_supported_languages(self) -> list[str]:
        """Get list of loaded languages.

        Returns:
            List of language names
        """
        return list(self.patterns_by_language.keys())

    def is_language_supported(self, language: str) -> bool:
        """Check if a language is supported.

        Args:
            language: Programming language

        Returns:
            True if language is supported
        """
        return language in self.patterns_by_language

    def get_statistics(self) -> dict[str, any]:
        """Get comprehensive statistics about loaded patterns.

        Returns:
            Dictionary with pattern statistics
        """
        total_patterns = self.get_pattern_count()
        stats = {
            "total_patterns": total_patterns,
            "supported_languages": list(self.patterns_by_language.keys()),
            "language_count": len(self.patterns_by_language),
            "patterns_by_language": {},
            "patterns_by_severity": {
                "CRITICAL": 0,
                "HIGH": 0,
                "MEDIUM": 0,
                "LOW": 0,
                "INFO": 0,
            },
        }

        # Count by language
        for language, patterns in self.patterns_by_language.items():
            stats["patterns_by_language"][language] = len(patterns)

            # Count by severity across all languages
            for pattern in patterns:
                severity_key = pattern.severity.value
                if severity_key in stats["patterns_by_severity"]:
                    stats["patterns_by_severity"][severity_key] += 1

        return stats

    def filter_patterns(
        self,
        language: str | None = None,
        severity: Severity | None = None,
        ai_likelihood: str | None = None,
        enabled_only: bool = True,
    ) -> list[PatternDefinition]:
        """Filter patterns by various criteria.

        Args:
            language: Filter by programming language
            severity: Filter by severity level
            ai_likelihood: Filter by AI likelihood ('high', 'medium', 'low')
            enabled_only: Only return enabled patterns

        Returns:
            Filtered list of pattern definitions
        """
        patterns = []

        # Get patterns from specified language or all languages
        if language:
            patterns = self.get_patterns(language)
        else:
            for lang_patterns in self.patterns_by_language.values():
                patterns.extend(lang_patterns)

        # Apply filters
        if enabled_only:
            patterns = [p for p in patterns if p.enabled]

        if severity:
            patterns = [p for p in patterns if p.severity == severity]

        if ai_likelihood:
            patterns = [p for p in patterns if p.ai_likelihood.value == ai_likelihood]

        return patterns

    def reload(self) -> None:
        """Reload all patterns from disk."""
        languages = list(self.patterns_by_language.keys())
        self.patterns_by_language.clear()
        self.matchers_by_language.clear()
        self.load(languages if languages else None)
        logger.info("Pattern database reloaded")

    def __repr__(self) -> str:
        """String representation of the database."""
        return (
            f"PatternDatabase("
            f"languages={len(self.patterns_by_language)}, "
            f"patterns={self.get_pattern_count()})"
        )
