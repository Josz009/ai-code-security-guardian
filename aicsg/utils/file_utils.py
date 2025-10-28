"""File handling utilities."""

import logging
from pathlib import Path
from typing import Generator

import pathspec

logger = logging.getLogger(__name__)


# Language detection based on file extensions
LANGUAGE_EXTENSIONS = {
    ".py": "python",
    ".pyw": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "javascript",
    ".tsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".java": "java",
    ".go": "go",
}

# Default exclusion patterns
DEFAULT_EXCLUDE_PATTERNS = [
    ".git/",
    ".git/**",
    "node_modules/",
    "node_modules/**",
    "venv/",
    "venv/**",
    ".venv/",
    ".venv/**",
    "env/",
    "env/**",
    "__pycache__/",
    "__pycache__/**",
    "*.pyc",
    ".pytest_cache/",
    ".pytest_cache/**",
    "build/",
    "build/**",
    "dist/",
    "dist/**",
    ".eggs/",
    ".eggs/**",
    "*.egg-info/",
    "*.egg-info/**",
    ".DS_Store",
    "*.min.js",
    "*.bundle.js",
    "coverage/",
    "coverage/**",
    ".coverage",
    "htmlcov/",
    "htmlcov/**",
    ".tox/",
    ".tox/**",
    "*.log",
    "*.lock",
]


def detect_language(file_path: Path) -> str | None:
    """Detect programming language from file extension.

    Args:
        file_path: Path to source file

    Returns:
        Language name or None if not supported
    """
    extension = file_path.suffix.lower()
    return LANGUAGE_EXTENSIONS.get(extension)


def is_text_file(file_path: Path, sample_size: int = 8192) -> bool:
    """Check if a file is a text file.

    Args:
        file_path: Path to file
        sample_size: Number of bytes to sample

    Returns:
        True if file appears to be text
    """
    try:
        with open(file_path, "rb") as f:
            sample = f.read(sample_size)

        # Check for null bytes (binary file indicator)
        if b"\x00" in sample:
            return False

        # Try to decode as UTF-8
        try:
            sample.decode("utf-8")
            return True
        except UnicodeDecodeError:
            return False

    except Exception as e:
        logger.warning(f"Error checking if {file_path} is text: {e}")
        return False


def read_file_safe(file_path: Path) -> str | None:
    """Safely read a file's contents.

    Args:
        file_path: Path to file

    Returns:
        File contents or None if error
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        # Try with different encoding
        try:
            with open(file_path, "r", encoding="latin-1") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading {file_path} with latin-1: {e}")
            return None
    except Exception as e:
        logger.error(f"Error reading {file_path}: {e}")
        return None


def find_source_files(
    directory: Path,
    languages: list[str] | None = None,
    exclude_patterns: list[str] | None = None,
    follow_symlinks: bool = False,
) -> Generator[Path, None, None]:
    """Find source code files in a directory.

    Args:
        directory: Root directory to search
        languages: List of languages to include (None = all supported)
        exclude_patterns: Additional patterns to exclude
        follow_symlinks: Whether to follow symbolic links

    Yields:
        Path objects for source files
    """
    if not directory.exists():
        logger.error(f"Directory not found: {directory}")
        return

    if not directory.is_dir():
        logger.error(f"Not a directory: {directory}")
        return

    # Build exclusion patterns
    patterns = DEFAULT_EXCLUDE_PATTERNS.copy()
    if exclude_patterns:
        patterns.extend(exclude_patterns)

    spec = pathspec.PathSpec.from_lines("gitwildmatch", patterns)

    # Determine which extensions to include
    if languages:
        allowed_extensions = {
            ext for ext, lang in LANGUAGE_EXTENSIONS.items() if lang in languages
        }
    else:
        allowed_extensions = set(LANGUAGE_EXTENSIONS.keys())

    # Walk directory tree
    for item in directory.rglob("*"):
        # Skip if not following symlinks
        if not follow_symlinks and item.is_symlink():
            continue

        # Skip directories
        if not item.is_file():
            continue

        # Get relative path for pattern matching
        try:
            rel_path = item.relative_to(directory)
        except ValueError:
            continue

        # Check exclusion patterns
        if spec.match_file(str(rel_path)):
            continue

        # Check file extension
        if item.suffix.lower() not in allowed_extensions:
            continue

        # Verify it's a text file
        if not is_text_file(item):
            continue

        yield item


def count_lines_of_code(code: str) -> int:
    """Count non-empty, non-comment lines of code.

    Args:
        code: Source code

    Returns:
        Number of significant lines
    """
    lines = code.split("\n")
    count = 0

    for line in lines:
        stripped = line.strip()
        # Skip empty lines and comment-only lines
        if stripped and not stripped.startswith(("#", "//", "/*", "*", "*/")):
            count += 1

    return count


def get_file_size(file_path: Path) -> int:
    """Get file size in bytes.

    Args:
        file_path: Path to file

    Returns:
        File size in bytes
    """
    try:
        return file_path.stat().st_size
    except Exception as e:
        logger.warning(f"Error getting size of {file_path}: {e}")
        return 0


def get_relative_path(file_path: Path, base_path: Path) -> str:
    """Get relative path from base path.

    Args:
        file_path: Absolute file path
        base_path: Base directory path

    Returns:
        Relative path as string
    """
    try:
        return str(file_path.relative_to(base_path))
    except ValueError:
        return str(file_path)


def load_gitignore_patterns(directory: Path) -> list[str]:
    """Load exclusion patterns from .gitignore file.

    Args:
        directory: Directory to search for .gitignore

    Returns:
        List of gitignore patterns
    """
    gitignore_path = directory / ".gitignore"
    patterns = []

    if gitignore_path.exists():
        try:
            with open(gitignore_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    # Skip empty lines and comments
                    if line and not line.startswith("#"):
                        patterns.append(line)
            logger.debug(f"Loaded {len(patterns)} patterns from .gitignore")
        except Exception as e:
            logger.warning(f"Error reading .gitignore: {e}")

    return patterns


def get_supported_languages() -> list[str]:
    """Get list of all supported programming languages.

    Returns:
        List of supported language names
    """
    return sorted(set(LANGUAGE_EXTENSIONS.values()))


def get_extensions_for_language(language: str) -> list[str]:
    """Get file extensions for a language.

    Args:
        language: Programming language name

    Returns:
        List of file extensions
    """
    return [ext for ext, lang in LANGUAGE_EXTENSIONS.items() if lang == language]
