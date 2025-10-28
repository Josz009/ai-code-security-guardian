# Installation Guide

## Prerequisites

- Python 3.10 or higher
- pip or Poetry package manager

## Installation Methods

### Method 1: Using pip (Recommended for Users)

Once published to PyPI:

```bash
pip install ai-code-security-guardian
```

Verify installation:

```bash
aicsg --version
```

### Method 2: From Source (Recommended for Development)

1. **Clone the repository**:

```bash
git clone https://github.com/yourusername/ai-code-security-guardian.git
cd ai-code-security-guardian
```

2. **Install Poetry** (if not already installed):

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

3. **Install dependencies**:

```bash
poetry install
```

4. **Activate virtual environment**:

```bash
poetry shell
```

5. **Verify installation**:

```bash
aicsg --version
```

### Method 3: Using pip with source

```bash
git clone https://github.com/yourusername/ai-code-security-guardian.git
cd ai-code-security-guardian
pip install -e .
```

## Quick Start

1. **Initialize configuration**:

```bash
aicsg init
```

This creates a `.aicsg.yaml` file in your current directory.

2. **Scan your first project**:

```bash
aicsg scan ./my-project
```

3. **Generate HTML report**:

```bash
aicsg scan ./my-project --format html --output report.html
```

## Configuration

Edit `.aicsg.yaml` to customize:

- Languages to scan
- Paths to exclude
- Severity threshold
- AI detection settings
- Output preferences

Example:

```yaml
version: 1.0
scan:
  languages:
    - python
    - javascript
  severity_threshold: medium
ai_detection:
  enabled: true
  confidence_threshold: 0.7
```

## Development Setup

For contributors and developers:

1. **Clone and install**:

```bash
git clone https://github.com/yourusername/ai-code-security-guardian.git
cd ai-code-security-guardian
poetry install
```

2. **Install pre-commit hooks**:

```bash
poetry run pre-commit install
```

3. **Run tests**:

```bash
poetry run pytest
```

4. **Run linters**:

```bash
poetry run black aicsg tests
poetry run ruff check aicsg tests
poetry run mypy aicsg
```

## Troubleshooting

### ImportError: No module named 'aicsg'

Solution: Ensure you're in the Poetry virtual environment:
```bash
poetry shell
```

Or run with Poetry:
```bash
poetry run aicsg scan ./path
```

### Pattern files not found

Solution: Ensure you've installed the package correctly. Pattern files should be in `aicsg/patterns/rules/`.

### Slow scans on large codebases

Solution:
- Exclude unnecessary directories in `.aicsg.yaml`
- Use `--language` flag to scan specific languages only
- Increase severity threshold to reduce false positives

### Permission errors

Solution: Run with appropriate permissions or adjust file ownership:
```bash
sudo chown -R $USER:$USER /path/to/project
```

## Uninstallation

Using pip:
```bash
pip uninstall ai-code-security-guardian
```

Using Poetry (in project directory):
```bash
poetry env remove python
```

## Next Steps

- Read [README.md](README.md) for usage examples
- Check [CONTRIBUTING.md](CONTRIBUTING.md) to contribute
- View [examples/](examples/) for code samples
- Join discussions on GitHub

## Support

- GitHub Issues: https://github.com/yourusername/ai-code-security-guardian/issues
- Email: your.email@example.com
