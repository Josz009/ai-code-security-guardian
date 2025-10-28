# Deployment Guide

This guide covers how to deploy AI Code Security Guardian to production.

## Pre-Deployment Checklist

Before deploying, ensure:

- [ ] All tests pass: `make test`
- [ ] Linting passes: `make lint`
- [ ] Type checking passes: `make typecheck`
- [ ] Version updated in `pyproject.toml`
- [ ] CHANGELOG.md updated with release notes
- [ ] README.md is up to date
- [ ] All examples work correctly
- [ ] Documentation is complete

## Deployment Steps

### 1. Final Testing

Run comprehensive checks:

```bash
# Run all tests with coverage
make test

# Run linters
make lint

# Type check
make typecheck

# Test the package locally
make scan-self
```

### 2. Update Version

Update version in `pyproject.toml`:

```toml
[tool.poetry]
name = "ai-code-security-guardian"
version = "1.0.0"  # Update this
```

### 3. Build Distribution

Build wheel and source distribution:

```bash
make clean  # Clean old builds
make build  # Build new distributions
```

This creates:
- `dist/ai_code_security_guardian-1.0.0-py3-none-any.whl`
- `dist/ai_code_security_guardian-1.0.0.tar.gz`

### 4. Test Distribution Locally

Test the built package:

```bash
# Install in a fresh virtualenv
python -m venv test_env
source test_env/bin/activate  # On Windows: test_env\Scripts\activate
pip install dist/ai_code_security_guardian-1.0.0-py3-none-any.whl

# Test it works
aicsg --version
aicsg scan ./examples/

# Clean up
deactivate
rm -rf test_env
```

### 5. Publish to PyPI

#### Option A: Using Poetry (Recommended)

```bash
# Configure PyPI token (one-time setup)
poetry config pypi-token.pypi your-pypi-token-here

# Publish to PyPI
poetry publish
```

#### Option B: Using Twine

```bash
# Install twine
pip install twine

# Upload to PyPI
twine upload dist/*
```

#### Test PyPI (Optional - for testing first)

```bash
# Publish to Test PyPI first
poetry config repositories.testpypi https://test.pypi.org/legacy/
poetry config pypi-token.testpypi your-test-pypi-token
poetry publish -r testpypi

# Test installation from Test PyPI
pip install --index-url https://test.pypi.org/simple/ ai-code-security-guardian
```

### 6. Create GitHub Release

1. **Tag the release**:
```bash
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0
```

2. **Create release on GitHub**:
   - Go to repository → Releases → "Draft a new release"
   - Choose tag: v1.0.0
   - Release title: "v1.0.0 - Initial Release"
   - Description: Copy from CHANGELOG.md
   - Attach distribution files from `dist/`
   - Publish release

### 7. Post-Deployment

1. **Verify PyPI listing**:
   - Visit https://pypi.org/project/ai-code-security-guardian/
   - Check description renders correctly
   - Verify metadata is correct

2. **Test installation**:
```bash
pip install ai-code-security-guardian
aicsg --version
```

3. **Update documentation**:
   - Update README badges if needed
   - Update installation instructions
   - Announce on social media/blog

## CI/CD Deployment

The project includes GitHub Actions for automated deployment.

### Setup GitHub Secrets

Add these secrets to your repository:

1. `PYPI_TOKEN` - PyPI API token for publishing
2. `CODECOV_TOKEN` - Codecov token for coverage reports (optional)

### Automated Deployment Workflow

The `.github/workflows/ci.yml` automatically:
- Runs tests on push/PR
- Builds distributions
- Publishes to PyPI on release

**To trigger automated deployment:**

1. Update version in `pyproject.toml`
2. Commit and push changes
3. Create a new release on GitHub
4. GitHub Actions will automatically publish to PyPI

## Docker Deployment (Coming Soon)

### Build Docker Image

```bash
docker build -t aicsg:1.0.0 .
```

### Run in Docker

```bash
docker run -v $(pwd):/code aicsg:1.0.0 scan /code
```

### Publish to Docker Hub

```bash
docker tag aicsg:1.0.0 yourusername/aicsg:1.0.0
docker push yourusername/aicsg:1.0.0
```

## Environment-Specific Deployments

### Development
```bash
poetry install
poetry run aicsg scan ./project
```

### Staging
```bash
pip install ai-code-security-guardian==1.0.0rc1
aicsg scan ./project --config staging.yaml
```

### Production
```bash
pip install ai-code-security-guardian==1.0.0
aicsg scan ./project --config production.yaml
```

## Rollback Procedure

If issues are discovered post-deployment:

1. **Yank the bad release from PyPI**:
```bash
# This hides the version but doesn't delete it
poetry run twine upload --repository pypi --yank-version 1.0.0 dist/*
```

2. **Fix the issue** in a new version

3. **Deploy hotfix**:
```bash
# Update to 1.0.1
make build
poetry publish
```

## Monitoring Post-Deployment

Monitor:
- PyPI download statistics
- GitHub issues for bug reports
- User feedback
- Performance metrics

## Troubleshooting Deployment Issues

### Build Fails

```bash
# Clean everything and rebuild
make clean
rm -rf .venv
poetry install
make build
```

### PyPI Upload Fails

Check:
- Token is correct: `poetry config pypi-token.pypi`
- Version doesn't already exist
- Distribution files are valid: `twine check dist/*`

### GitHub Actions Fails

- Check secrets are configured
- Review Actions logs
- Test locally first: `make check`

## Security Considerations

- Never commit PyPI tokens to git
- Use environment variables for sensitive data
- Regularly rotate API tokens
- Review dependencies for vulnerabilities: `poetry audit`
- Sign releases with GPG (optional but recommended)

## Post-Deployment Checklist

- [ ] Package available on PyPI
- [ ] GitHub release created
- [ ] Documentation updated
- [ ] Installation tested from PyPI
- [ ] Announcement posted (Twitter, LinkedIn, etc.)
- [ ] Reddit post on r/Python (optional)
- [ ] Hacker News submission (optional)
- [ ] Monitor for issues/feedback

## Version Numbering

Follow Semantic Versioning (semver.org):

- **Major (1.0.0)**: Breaking changes
- **Minor (1.1.0)**: New features, backward compatible
- **Patch (1.0.1)**: Bug fixes, backward compatible

## Support

For deployment issues:
- Open an issue on GitHub
- Email: your.email@example.com
- Check deployment logs in GitHub Actions

---

**Congratulations on deploying AI Code Security Guardian!**
