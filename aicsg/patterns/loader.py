"""Pattern loader for vulnerability definitions."""

import logging
from pathlib import Path
from typing import Any

import yaml

from aicsg.models import PatternDefinition

logger = logging.getLogger(__name__)


class PatternLoader:
    """Loads vulnerability patterns from YAML files."""

    def __init__(self, patterns_dir: Path | None = None) -> None:
        """Initialize pattern loader.

        Args:
            patterns_dir: Directory containing pattern YAML files.
                         If None, uses the default rules directory.
        """
        if patterns_dir is None:
            patterns_dir = Path(__file__).parent / "rules"
        self.patterns_dir = patterns_dir

    def load_patterns_from_file(self, file_path: Path) -> list[PatternDefinition]:
        """Load patterns from a single YAML file.

        Args:
            file_path: Path to YAML file containing patterns

        Returns:
            List of pattern definitions

        Raises:
            FileNotFoundError: If file doesn't exist
            yaml.YAMLError: If file contains invalid YAML
        """
        logger.debug(f"Loading patterns from {file_path}")

        if not file_path.exists():
            raise FileNotFoundError(f"Pattern file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            data: dict[str, Any] = yaml.safe_load(f)

        patterns = []
        for pattern_data in data.get("patterns", []):
            try:
                pattern = PatternDefinition(**pattern_data)
                patterns.append(pattern)
            except Exception as e:
                logger.warning(
                    f"Failed to load pattern {pattern_data.get('id', 'unknown')}: {e}"
                )

        logger.info(f"Loaded {len(patterns)} patterns from {file_path.name}")
        return patterns

    def load_patterns_by_language(self, language: str) -> list[PatternDefinition]:
        """Load patterns for a specific programming language.

        Args:
            language: Programming language (e.g., 'python', 'javascript')

        Returns:
            List of pattern definitions for the language
        """
        file_path = self.patterns_dir / f"{language}.yaml"

        if not file_path.exists():
            logger.warning(f"No patterns file found for language: {language}")
            return []

        return self.load_patterns_from_file(file_path)

    def load_all_patterns(self) -> dict[str, list[PatternDefinition]]:
        """Load patterns for all supported languages.

        Returns:
            Dictionary mapping language names to their pattern lists
        """
        patterns_by_language: dict[str, list[PatternDefinition]] = {}

        if not self.patterns_dir.exists():
            logger.error(f"Patterns directory not found: {self.patterns_dir}")
            return patterns_by_language

        for yaml_file in self.patterns_dir.glob("*.yaml"):
            language = yaml_file.stem
            try:
                patterns = self.load_patterns_from_file(yaml_file)
                patterns_by_language[language] = patterns
            except Exception as e:
                logger.error(f"Failed to load patterns for {language}: {e}")

        total_patterns = sum(len(p) for p in patterns_by_language.values())
        logger.info(
            f"Loaded {total_patterns} total patterns for "
            f"{len(patterns_by_language)} languages"
        )

        return patterns_by_language

    def get_supported_languages(self) -> list[str]:
        """Get list of supported languages based on available pattern files.

        Returns:
            List of supported language names
        """
        if not self.patterns_dir.exists():
            return []

        return [f.stem for f in self.patterns_dir.glob("*.yaml")]
