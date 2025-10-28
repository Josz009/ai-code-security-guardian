"""Core security scanner orchestrator."""

import logging
import time
import uuid
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from aicsg.models import AICSGConfig, ScanResult, Severity, Vulnerability
from aicsg.patterns import PatternDatabase
from aicsg.utils import (
    calculate_risk_score,
    count_lines_of_code,
    detect_language,
    find_source_files,
    get_relative_path,
    read_file_safe,
)

from .detector import AICodeDetector

logger = logging.getLogger(__name__)


class SecurityScanner:
    """Main security scanner for AI-generated code."""

    VERSION = "1.0.0"

    def __init__(self, config: AICSGConfig | None = None) -> None:
        """Initialize security scanner.

        Args:
            config: Scanner configuration
        """
        self.config = config or AICSGConfig()
        self.pattern_db = PatternDatabase()
        self.ai_detector = AICodeDetector(
            confidence_threshold=self.config.ai_detection.confidence_threshold
        )

        # Load patterns for configured languages
        logger.info(f"Initializing scanner for languages: {self.config.scan.languages}")
        self.pattern_db.load(self.config.scan.languages)

    def scan_directory(self, directory: Path) -> ScanResult:
        """Scan a directory for security vulnerabilities.

        Args:
            directory: Directory to scan

        Returns:
            ScanResult with findings
        """
        logger.info(f"Starting scan of directory: {directory}")
        start_time = time.time()

        scan_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().isoformat()

        # Find source files
        logger.info("Finding source files...")
        source_files = list(
            find_source_files(
                directory=directory,
                languages=self.config.scan.languages,
                exclude_patterns=self.config.scan.exclude_paths,
            )
        )

        if not source_files:
            logger.warning("No source files found to scan")
            return self._create_empty_result(scan_id, timestamp, directory, start_time)

        logger.info(f"Found {len(source_files)} source files to scan")

        # Scan files
        all_vulnerabilities: list[Vulnerability] = []
        ai_generated_files: list[str] = []
        total_lines = 0
        files_by_language: dict[str, int] = {}

        for i, file_path in enumerate(source_files, 1):
            if i % 10 == 0 or i == len(source_files):
                logger.info(f"Scanning file {i}/{len(source_files)}: {file_path.name}")

            result = self._scan_file(file_path, directory)

            if result:
                all_vulnerabilities.extend(result["vulnerabilities"])
                total_lines += result["lines_of_code"]

                language = result["language"]
                files_by_language[language] = files_by_language.get(language, 0) + 1

                if result["is_ai_generated"]:
                    rel_path = get_relative_path(file_path, directory)
                    ai_generated_files.append(rel_path)

        # Calculate statistics
        scan_duration = time.time() - start_time

        # Count vulnerabilities by severity
        vuln_count_by_severity = Counter(v.severity for v in all_vulnerabilities)

        # Calculate AI code percentage
        ai_percentage = (
            (len(ai_generated_files) / len(source_files) * 100)
            if source_files
            else 0.0
        )

        # Create scan result
        scan_result = ScanResult(
            scan_id=scan_id,
            timestamp=timestamp,
            scanner_version=self.VERSION,
            config=self.config.model_dump(),
            total_files_scanned=len(source_files),
            total_lines_of_code=total_lines,
            scan_duration_seconds=scan_duration,
            vulnerabilities=all_vulnerabilities,
            vulnerability_count_by_severity=dict(vuln_count_by_severity),
            ai_generated_files=ai_generated_files,
            ai_code_percentage=ai_percentage,
            risk_score=0.0,  # Will be calculated next
        )

        # Calculate risk score
        scan_result.risk_score = calculate_risk_score(scan_result)

        logger.info(
            f"Scan complete: {len(all_vulnerabilities)} vulnerabilities found "
            f"in {len(source_files)} files ({scan_duration:.1f}s)"
        )

        return scan_result

    def scan_file(self, file_path: Path) -> ScanResult:
        """Scan a single file for security vulnerabilities.

        Args:
            file_path: Path to file to scan

        Returns:
            ScanResult with findings
        """
        logger.info(f"Scanning single file: {file_path}")
        start_time = time.time()

        scan_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().isoformat()

        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return self._create_empty_result(
                scan_id, timestamp, file_path.parent, start_time
            )

        result = self._scan_file(file_path, file_path.parent)

        if not result:
            return self._create_empty_result(
                scan_id, timestamp, file_path.parent, start_time
            )

        scan_duration = time.time() - start_time

        vulnerabilities = result["vulnerabilities"]
        vuln_count_by_severity = Counter(v.severity for v in vulnerabilities)

        ai_generated_files = []
        if result["is_ai_generated"]:
            ai_generated_files.append(str(file_path))

        scan_result = ScanResult(
            scan_id=scan_id,
            timestamp=timestamp,
            scanner_version=self.VERSION,
            config=self.config.model_dump(),
            total_files_scanned=1,
            total_lines_of_code=result["lines_of_code"],
            scan_duration_seconds=scan_duration,
            vulnerabilities=vulnerabilities,
            vulnerability_count_by_severity=dict(vuln_count_by_severity),
            ai_generated_files=ai_generated_files,
            ai_code_percentage=100.0 if result["is_ai_generated"] else 0.0,
            risk_score=0.0,
        )

        scan_result.risk_score = calculate_risk_score(scan_result)

        return scan_result

    def _scan_file(
        self, file_path: Path, base_path: Path
    ) -> dict[str, Any] | None:
        """Scan a single file.

        Args:
            file_path: Path to file
            base_path: Base directory for relative paths

        Returns:
            Dictionary with scan results or None if error
        """
        # Detect language
        language = detect_language(file_path)
        if not language:
            logger.debug(f"Unsupported file type: {file_path}")
            return None

        # Check if language is supported
        if not self.pattern_db.is_language_supported(language):
            logger.debug(f"Language {language} not loaded: {file_path}")
            return None

        # Read file
        code = read_file_safe(file_path)
        if code is None:
            logger.warning(f"Failed to read file: {file_path}")
            return None

        # Count lines of code
        loc = count_lines_of_code(code)

        # AI detection (if enabled)
        ai_confidence = 0.0
        is_ai_generated = False

        if self.config.ai_detection.enabled:
            ai_result = self.ai_detector.detect(code, language)
            ai_confidence = ai_result.confidence
            is_ai_generated = ai_result.is_ai_generated

            if is_ai_generated:
                logger.debug(
                    f"AI-generated code detected in {file_path.name} "
                    f"(confidence: {ai_confidence:.2f})"
                )

        # Pattern matching
        matcher = self.pattern_db.get_matcher(language)
        if not matcher:
            logger.warning(f"No matcher available for {language}")
            return None

        rel_path = get_relative_path(file_path, base_path)
        vulnerabilities = matcher.match_code(
            code=code,
            file_path=rel_path,
            language=language,
            ai_confidence=ai_confidence,
        )

        # Filter by severity threshold
        min_severity = self.config.scan.severity_threshold
        vulnerabilities = self._filter_by_severity(vulnerabilities, min_severity)

        return {
            "language": language,
            "lines_of_code": loc,
            "is_ai_generated": is_ai_generated,
            "ai_confidence": ai_confidence,
            "vulnerabilities": vulnerabilities,
        }

    def _filter_by_severity(
        self, vulnerabilities: list[Vulnerability], min_severity: Severity
    ) -> list[Vulnerability]:
        """Filter vulnerabilities by minimum severity.

        Args:
            vulnerabilities: List of vulnerabilities
            min_severity: Minimum severity to include

        Returns:
            Filtered list
        """
        severity_order = {
            Severity.CRITICAL: 5,
            Severity.HIGH: 4,
            Severity.MEDIUM: 3,
            Severity.LOW: 2,
            Severity.INFO: 1,
        }

        min_level = severity_order.get(min_severity, 1)

        return [
            v
            for v in vulnerabilities
            if severity_order.get(v.severity, 0) >= min_level
        ]

    def _create_empty_result(
        self, scan_id: str, timestamp: str, base_path: Path, start_time: float
    ) -> ScanResult:
        """Create an empty scan result.

        Args:
            scan_id: Scan identifier
            timestamp: Timestamp
            base_path: Base directory
            start_time: Scan start time

        Returns:
            Empty ScanResult
        """
        scan_duration = time.time() - start_time

        return ScanResult(
            scan_id=scan_id,
            timestamp=timestamp,
            scanner_version=self.VERSION,
            config=self.config.model_dump(),
            total_files_scanned=0,
            total_lines_of_code=0,
            scan_duration_seconds=scan_duration,
            vulnerabilities=[],
            vulnerability_count_by_severity={},
            ai_generated_files=[],
            ai_code_percentage=0.0,
            risk_score=0.0,
        )

    def get_statistics(self) -> dict[str, Any]:
        """Get scanner statistics.

        Returns:
            Dictionary with scanner stats
        """
        return {
            "version": self.VERSION,
            "pattern_database": self.pattern_db.get_statistics(),
            "ai_detection_enabled": self.config.ai_detection.enabled,
            "ai_confidence_threshold": self.config.ai_detection.confidence_threshold,
            "supported_languages": self.pattern_db.get_supported_languages(),
        }
