# Quick Reference Guide

## Installation

```bash
# From PyPI (after publishing)
pip install ai-code-security-guardian

# From source
git clone https://github.com/yourusername/ai-code-security-guardian.git
cd ai-code-security-guardian
poetry install
```

## Basic Commands

```bash
# Initialize configuration
aicsg init

# Scan a project
aicsg scan ./my-project

# Scan with HTML report
aicsg scan ./my-project --format html --output report.html

# Show statistics
aicsg stats ./my-project
```

## Advanced Options

```bash
# Scan specific languages
aicsg scan ./project --language python --language javascript

# Set severity threshold
aicsg scan ./project --severity high

# Show only AI-generated code issues
aicsg scan ./project --ai-only

# Disable AI detection
aicsg scan ./project --no-ai-detection

# Use custom config
aicsg scan ./project --config my-config.yaml

# JSON output
aicsg scan ./project --format json --output results.json
```

## Pattern Management

```bash
# List all patterns
aicsg patterns list

# Filter patterns
aicsg patterns list --language python --severity critical

# Update pattern database
aicsg patterns update
```

## Development Commands

```bash
# Run all tests
make test

# Run linters
make lint

# Format code
make format

# Clean build artifacts
make clean

# Build distribution
make build

# Run pre-commit checks
make pre-commit

# Scan the project itself
make scan-self
```

## Configuration File (.aicsg.yaml)

```yaml
version: 1.0

scan:
  languages: [python, javascript, java, go]
  exclude_paths:
    - node_modules/
    - venv/
    - .git/
  severity_threshold: medium

ai_detection:
  enabled: true
  confidence_threshold: 0.7

output:
  format: terminal
  verbosity: normal
```

## Exit Codes

- `0` - No issues found
- `1` - Issues found
- `2` - High severity issues found
- `3` - Critical issues found

## Programmatic Usage

```python
from pathlib import Path
from aicsg import SecurityScanner, AICSGConfig

# Create scanner
config = AICSGConfig()
scanner = SecurityScanner(config)

# Scan
result = scanner.scan_directory(Path("./my-project"))

# Access results
print(f"Found {len(result.vulnerabilities)} vulnerabilities")
print(f"Risk Score: {result.risk_score}/100")
print(f"AI Code: {result.ai_code_percentage:.1f}%")
```

## Common Patterns

### CI/CD Integration

```yaml
# GitHub Actions
- name: Security Scan
  run: |
    pip install ai-code-security-guardian
    aicsg scan . --format json --output scan-results.json
```

### Pre-commit Hook

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: aicsg
        name: AI Code Security Guardian
        entry: aicsg scan
        language: system
        pass_filenames: false
```

## Troubleshooting

```bash
# Check version
aicsg --version

# Verbose output for debugging
aicsg scan ./project -v

# Test installation
aicsg scan examples/

# Check pattern files
ls aicsg/patterns/rules/
```

## Getting Help

```bash
# General help
aicsg --help

# Command-specific help
aicsg scan --help
aicsg patterns --help
```

## Quick Tips

1. **Start with init**: Always run `aicsg init` first
2. **Exclude unnecessary paths**: Add `node_modules`, `venv`, etc. to exclude_paths
3. **Use severity thresholds**: Focus on `high` and `critical` issues first
4. **Generate HTML reports**: Great for sharing with team
5. **Run in CI/CD**: Catch issues before they reach production

## Resources

- Full Documentation: `README.md`
- Installation Guide: `INSTALL.md`
- Deployment Guide: `DEPLOYMENT.md`
- Contributing: `CONTRIBUTING.md`
- Changelog: `CHANGELOG.md`
