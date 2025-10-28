"""Pattern matching engine for vulnerability detection."""

import logging
import re
from typing import Any

from aicsg.models import AILikelihood, PatternDefinition, Severity, Vulnerability

logger = logging.getLogger(__name__)


class PatternMatcher:
    """Matches code against vulnerability patterns."""

    def __init__(self, patterns: list[PatternDefinition]) -> None:
        """Initialize pattern matcher.

        Args:
            patterns: List of pattern definitions to match against
        """
        self.patterns = patterns
        self._compiled_regex: dict[str, re.Pattern[str]] = {}
        self._compile_patterns()

    def _compile_patterns(self) -> None:
        """Pre-compile regex patterns for performance."""
        for pattern in self.patterns:
            if pattern.pattern_type == "regex" and pattern.enabled:
                try:
                    self._compiled_regex[pattern.id] = re.compile(
                        pattern.pattern, re.MULTILINE | re.IGNORECASE
                    )
                except re.error as e:
                    logger.warning(f"Failed to compile pattern {pattern.id}: {e}")

    def match_code(
        self,
        code: str,
        file_path: str,
        language: str,
        ai_confidence: float = 0.0,
    ) -> list[Vulnerability]:
        """Match code against all patterns.

        Args:
            code: Source code to analyze
            file_path: Path to the source file
            language: Programming language
            ai_confidence: AI detection confidence score (0-1)

        Returns:
            List of vulnerabilities found
        """
        vulnerabilities = []

        for pattern in self.patterns:
            # Skip if pattern is for different language or disabled
            if pattern.language != language or not pattern.enabled:
                continue

            matches = self._match_pattern(pattern, code)

            for match in matches:
                vuln = self._create_vulnerability(
                    pattern=pattern,
                    match=match,
                    code=code,
                    file_path=file_path,
                    ai_confidence=ai_confidence,
                )
                vulnerabilities.append(vuln)

        return vulnerabilities

    def _match_pattern(
        self, pattern: PatternDefinition, code: str
    ) -> list[dict[str, Any]]:
        """Match a single pattern against code.

        Args:
            pattern: Pattern definition to match
            code: Source code to analyze

        Returns:
            List of match information dictionaries
        """
        matches = []

        if pattern.pattern_type == "regex":
            regex = self._compiled_regex.get(pattern.id)
            if not regex:
                return matches

            for match in regex.finditer(code):
                line_number = code[: match.start()].count("\n") + 1
                column_number = match.start() - code[: match.start()].rfind("\n") - 1

                matches.append(
                    {
                        "line_number": line_number,
                        "column_number": column_number,
                        "matched_text": match.group(0),
                    }
                )

        elif pattern.pattern_type == "ast":
            # AST matching will be implemented when Tree-sitter is integrated
            logger.debug(f"AST pattern matching not yet implemented for {pattern.id}")

        return matches

    def _create_vulnerability(
        self,
        pattern: PatternDefinition,
        match: dict[str, Any],
        code: str,
        file_path: str,
        ai_confidence: float,
    ) -> Vulnerability:
        """Create a vulnerability instance from a pattern match.

        Args:
            pattern: Matched pattern definition
            match: Match information
            code: Full source code
            file_path: Path to source file
            ai_confidence: AI detection confidence

        Returns:
            Vulnerability instance
        """
        line_number = match["line_number"]
        code_snippet = self._extract_code_snippet(code, line_number)
        priority_score = self._calculate_priority_score(pattern, ai_confidence)

        return Vulnerability(
            id=pattern.id,
            name=pattern.name,
            severity=pattern.severity,
            description=pattern.description,
            file_path=file_path,
            line_number=line_number,
            column_number=match.get("column_number"),
            code_snippet=code_snippet,
            ai_likelihood=pattern.ai_likelihood,
            ai_confidence=ai_confidence,
            cwe_id=pattern.cwe_id,
            owasp_category=pattern.owasp_category,
            remediation=pattern.remediation,
            references=pattern.references,
            priority_score=priority_score,
        )

    def _extract_code_snippet(
        self, code: str, line_number: int, context_lines: int = 3
    ) -> str:
        """Extract code snippet around the vulnerability.

        Args:
            code: Full source code
            line_number: Line number of vulnerability
            context_lines: Number of context lines before/after

        Returns:
            Code snippet with line numbers
        """
        lines = code.split("\n")
        start = max(0, line_number - context_lines - 1)
        end = min(len(lines), line_number + context_lines)

        snippet_lines = []
        for i in range(start, end):
            prefix = "→" if i == line_number - 1 else " "
            snippet_lines.append(f"{i + 1:4d} {prefix} {lines[i]}")

        return "\n".join(snippet_lines)

    def _calculate_priority_score(
        self, pattern: PatternDefinition, ai_confidence: float
    ) -> float:
        """Calculate priority score for a vulnerability.

        Score calculation (0-100):
        - Base severity: 40% (CRITICAL=40, HIGH=30, MEDIUM=20, LOW=10, INFO=5)
        - AI likelihood: 20% (high=20, medium=10, low=5)
        - AI confidence bonus: 15% (if ai_confidence > 0.7)
        - CWE criticality: 15% (if in critical CWE list)
        - OWASP Top 10: 10% (if in top 3)

        Args:
            pattern: Pattern definition
            ai_confidence: AI detection confidence score

        Returns:
            Priority score (0-100)
        """
        score = 0.0

        # Base severity (40%)
        severity_scores = {
            Severity.CRITICAL: 40.0,
            Severity.HIGH: 30.0,
            Severity.MEDIUM: 20.0,
            Severity.LOW: 10.0,
            Severity.INFO: 5.0,
        }
        score += severity_scores.get(pattern.severity, 0.0)

        # AI likelihood (20%)
        ai_likelihood_scores = {
            AILikelihood.HIGH: 20.0,
            AILikelihood.MEDIUM: 10.0,
            AILikelihood.LOW: 5.0,
            AILikelihood.UNKNOWN: 0.0,
        }
        score += ai_likelihood_scores.get(pattern.ai_likelihood, 0.0)

        # AI confidence bonus (15%)
        if ai_confidence > 0.7:
            score += 15.0 * ai_confidence

        # CWE criticality (15%)
        critical_cwes = {
            "CWE-78",
            "CWE-79",
            "CWE-89",
            "CWE-502",
            "CWE-798",
        }  # Top 5 dangerous
        if pattern.cwe_id in critical_cwes:
            score += 15.0

        # OWASP Top 10 (10%)
        if pattern.owasp_category:
            top_three = ["A01:2021", "A02:2021", "A03:2021"]
            if any(top in pattern.owasp_category for top in top_three):
                score += 10.0

        return min(score, 100.0)

    def get_pattern_by_id(self, pattern_id: str) -> PatternDefinition | None:
        """Get a pattern by its ID.

        Args:
            pattern_id: Pattern identifier

        Returns:
            Pattern definition or None if not found
        """
        for pattern in self.patterns:
            if pattern.id == pattern_id:
                return pattern
        return None

    def get_patterns_by_severity(self, severity: Severity) -> list[PatternDefinition]:
        """Get all patterns of a specific severity.

        Args:
            severity: Severity level to filter by

        Returns:
            List of patterns matching the severity
        """
        return [p for p in self.patterns if p.severity == severity]

    def get_statistics(self) -> dict[str, int]:
        """Get statistics about loaded patterns.

        Returns:
            Dictionary with pattern statistics
        """
        stats = {
            "total": len(self.patterns),
            "enabled": sum(1 for p in self.patterns if p.enabled),
            "by_severity": {},
            "by_language": {},
            "by_type": {},
        }

        for pattern in self.patterns:
            # Count by severity
            severity_key = pattern.severity.value
            stats["by_severity"][severity_key] = (
                stats["by_severity"].get(severity_key, 0) + 1
            )

            # Count by language
            stats["by_language"][pattern.language] = (
                stats["by_language"].get(pattern.language, 0) + 1
            )

            # Count by type
            stats["by_type"][pattern.pattern_type] = (
                stats["by_type"].get(pattern.pattern_type, 0) + 1
            )

        return stats
