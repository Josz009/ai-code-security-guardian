# Contributing to AI Code Security Guardian

Thank you for your interest in contributing to AI Code Security Guardian! This document provides guidelines and instructions for contributing.

## 🤝 How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the bug
- Steps to reproduce
- Expected vs actual behavior
- Your environment (OS, Python version, AICSG version)
- Code samples if applicable

### Suggesting Features

Feature requests are welcome! Please include:
- Clear description of the feature
- Use case and benefits
- Possible implementation approach

### Adding Vulnerability Patterns

We especially welcome contributions of new vulnerability patterns!

1. **Choose a pattern to add** - Look for common security issues in your language of choice

2. **Create or edit the pattern file** - Edit `aicsg/patterns/rules/{language}.yaml`

3. **Follow the schema**:
```yaml
- id: "AICSG-{LANG}-XXX"  # Unique ID
  name: "Vulnerability Name"
  severity: "HIGH"  # CRITICAL, HIGH, MEDIUM, LOW, INFO
  language: "python"
  pattern_type: "regex"  # or "ast"
  pattern: "your_regex_pattern"
  ai_likelihood: "high"  # high, medium, low, unknown
  description: "Clear description of the vulnerability"
  remediation: "How to fix the vulnerability"
  cwe_id: "CWE-XXX"  # Optional
  owasp_category: "A03:2021 - Injection"  # Optional
  references: []  # Optional list of URLs
```

4. **Test your pattern**:
```python
from aicsg.patterns import PatternLoader, PatternMatcher

loader = PatternLoader()
patterns = loader.load_patterns_by_language("python")
matcher = PatternMatcher(patterns)

# Test with vulnerable code sample
result = matcher.match_code(vulnerable_code, "test.py", "python", 0.0)
assert len(result) > 0  # Should detect the vulnerability
```

5. **Submit a pull request** (see below)

## 🔄 Development Workflow

### Setting Up Development Environment

1. **Fork and clone the repository**:
```bash
git clone https://github.com/yourusername/ai-code-security-guardian.git
cd ai-code-security-guardian
```

2. **Install dependencies**:
```bash
# Install Poetry if you haven't
curl -sSL https://install.python-poetry.org | python3 -

# Install project dependencies
poetry install

# Install pre-commit hooks
poetry run pre-commit install
```

3. **Create a branch**:
```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/bug-description
```

### Code Style

We use several tools to maintain code quality:

- **Black** - Code formatting
- **Ruff** - Linting
- **mypy** - Type checking

Run these before committing:

```bash
# Format code
poetry run black aicsg tests

# Lint code
poetry run ruff check aicsg tests

# Type check
poetry run mypy aicsg
```

Or let pre-commit handle it:
```bash
poetry run pre-commit run --all-files
```

### Writing Tests

All new features and bug fixes should include tests.

1. **Write unit tests** in `tests/`:
```python
# tests/test_detector.py
def test_ai_pattern_detection():
    """Test AI code pattern detection."""
    from aicsg.core import AICodeDetector

    detector = AICodeDetector()
    code = """
    def process_data(data):
        result = data.get('value')
        return result
    """
    result = detector.detect(code, 'python')
    assert result.confidence > 0.5
```

2. **Run tests**:
```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=aicsg --cov-report=html

# Run specific test
poetry run pytest tests/test_detector.py::test_ai_pattern_detection
```

3. **Ensure coverage** - Aim for 80%+ coverage for new code

### Submitting a Pull Request

1. **Ensure all tests pass**:
```bash
poetry run pytest
poetry run black aicsg tests --check
poetry run ruff check aicsg tests
poetry run mypy aicsg
```

2. **Commit your changes**:
```bash
git add .
git commit -m "Add feature: brief description"
```

Use conventional commit messages:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Adding tests
- `refactor:` - Code refactoring
- `chore:` - Maintenance tasks

3. **Push to your fork**:
```bash
git push origin feature/your-feature-name
```

4. **Create a Pull Request** on GitHub with:
   - Clear title and description
   - Link to related issues
   - Screenshots/examples if applicable
   - Confirmation that tests pass

## 📋 Code Review Process

1. Maintainers will review your PR within a few days
2. Address any feedback or requested changes
3. Once approved, your PR will be merged
4. Your contribution will be included in the next release!

## 🎯 Areas We Need Help With

- **More vulnerability patterns** - Especially for Java and Go
- **AST-based patterns** - Using Tree-sitter queries instead of regex
- **ML-based AI detection** - Improving AI code detection accuracy
- **Documentation** - Usage guides, tutorials, examples
- **CI/CD** - GitHub Actions, Docker support
- **VS Code extension** - Real-time scanning in editor
- **Performance optimization** - Faster scanning for large codebases

## 📜 Code of Conduct

### Our Standards

- **Be respectful** - Treat everyone with respect
- **Be constructive** - Provide helpful feedback
- **Be inclusive** - Welcome newcomers and help them contribute
- **Be professional** - Keep discussions focused and productive

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Trolling or insulting/derogatory comments
- Publishing others' private information
- Other unethical or unprofessional conduct

## 📧 Questions?

- Open an issue for questions about contributing
- Email: your.email@example.com
- Discussions: Use GitHub Discussions for general questions

## 🙏 Recognition

Contributors will be:
- Listed in CONTRIBUTORS.md
- Credited in release notes
- Recognized in the project README

Thank you for contributing to making AI-generated code more secure!
