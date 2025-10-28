"""CLI commands for AICSG."""

import logging
import sys
from pathlib import Path

import click
import yaml

from aicsg.core import SecurityScanner
from aicsg.models import AICSGConfig, Severity
from aicsg.reports import HTMLReportGenerator, JSONReportGenerator, TerminalReportGenerator

logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version="1.0.0", prog_name="aicsg")
@click.option("-v", "--verbose", is_flag=True, help="Enable verbose logging")
def cli(verbose: bool) -> None:
    """AI Code Security Guardian - Security scanner for AI-generated code."""
    log_level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )


@cli.command()
@click.argument("path", type=click.Path(exists=True))
@click.option(
    "--format",
    "-f",
    type=click.Choice(["terminal", "json", "html"], case_sensitive=False),
    default="terminal",
    help="Output format",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    help="Output file path (required for json/html formats)",
)
@click.option(
    "--severity",
    "-s",
    type=click.Choice(["critical", "high", "medium", "low", "info"], case_sensitive=False),
    default="low",
    help="Minimum severity level to report",
)
@click.option(
    "--language",
    "-l",
    multiple=True,
    type=click.Choice(["python", "javascript", "java", "go"], case_sensitive=False),
    help="Languages to scan (can be specified multiple times)",
)
@click.option(
    "--config",
    "-c",
    type=click.Path(exists=True),
    help="Path to configuration file (.aicsg.yaml)",
)
@click.option(
    "--ai-only",
    is_flag=True,
    help="Only report issues in AI-generated code",
)
@click.option(
    "--no-ai-detection",
    is_flag=True,
    help="Disable AI code detection",
)
def scan(
    path: str,
    format: str,
    output: str | None,
    severity: str,
    language: tuple[str, ...],
    config: str | None,
    ai_only: bool,
    no_ai_detection: bool,
) -> None:
    """Scan a file or directory for security vulnerabilities."""
    try:
        # Load configuration
        scan_config = _load_config(config)

        # Override config with CLI options
        if language:
            scan_config.scan.languages = list(language)

        if severity:
            scan_config.scan.severity_threshold = Severity[severity.upper()]

        if no_ai_detection:
            scan_config.ai_detection.enabled = False

        # Set output format
        scan_config.output.format = format.lower()

        if output:
            scan_config.output.output_file = output

        # Initialize scanner
        click.echo("🛡️  AI Code Security Guardian")
        click.echo(f"Initializing scanner for languages: {', '.join(scan_config.scan.languages)}")

        scanner = SecurityScanner(scan_config)

        # Scan path
        path_obj = Path(path)

        if path_obj.is_file():
            click.echo(f"Scanning file: {path}")
            scan_result = scanner.scan_file(path_obj)
        elif path_obj.is_dir():
            click.echo(f"Scanning directory: {path}")
            scan_result = scanner.scan_directory(path_obj)
        else:
            click.echo(f"Error: {path} is not a valid file or directory", err=True)
            sys.exit(1)

        # Filter AI-only if requested
        if ai_only and scan_config.ai_detection.enabled:
            click.echo("Filtering to show only AI-generated code issues...")
            scan_result.vulnerabilities = [
                v for v in scan_result.vulnerabilities
                if v.ai_confidence >= scan_config.ai_detection.confidence_threshold
            ]

        # Generate report
        _generate_report(scan_result, scan_config)

        # Exit with appropriate code
        if scan_result.get_critical_count() > 0:
            sys.exit(3)  # Critical issues found
        elif scan_result.get_high_count() > 0:
            sys.exit(2)  # High severity issues found
        elif scan_result.get_total_vulnerabilities() > 0:
            sys.exit(1)  # Issues found
        else:
            sys.exit(0)  # Clean scan

    except Exception as e:
        logger.exception("Error during scan")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    default=".aicsg.yaml",
    help="Output path for configuration file",
)
def init(output: str) -> None:
    """Create a default configuration file."""
    try:
        output_path = Path(output)

        if output_path.exists():
            if not click.confirm(f"{output} already exists. Overwrite?"):
                click.echo("Cancelled.")
                return

        # Create default config
        config = AICSGConfig()
        config_dict = {
            "version": config.version,
            "scan": {
                "languages": config.scan.languages,
                "exclude_paths": config.scan.exclude_paths,
                "severity_threshold": config.scan.severity_threshold.value.lower(),
            },
            "ai_detection": {
                "enabled": config.ai_detection.enabled,
                "confidence_threshold": config.ai_detection.confidence_threshold,
            },
            "output": {
                "format": config.output.format,
                "verbosity": config.output.verbosity,
            },
            "integrations": {
                "github_actions": config.integrations.github_actions,
                "pre_commit_hook": config.integrations.pre_commit_hook,
            },
        }

        with open(output_path, "w", encoding="utf-8") as f:
            yaml.dump(config_dict, f, default_flow_style=False, sort_keys=False)

        click.echo(f"✅ Configuration file created: {output}")
        click.echo("\nEdit this file to customize your scan settings.")

    except Exception as e:
        logger.exception("Error creating configuration file")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.group()
def patterns() -> None:
    """Manage vulnerability patterns."""
    pass


@patterns.command("list")
@click.option(
    "--language",
    "-l",
    type=click.Choice(["python", "javascript", "java", "go"], case_sensitive=False),
    help="Filter by language",
)
@click.option(
    "--severity",
    "-s",
    type=click.Choice(["critical", "high", "medium", "low", "info"], case_sensitive=False),
    help="Filter by severity",
)
def list_patterns(language: str | None, severity: str | None) -> None:
    """List available vulnerability patterns."""
    try:
        from aicsg.patterns import PatternDatabase

        db = PatternDatabase()
        db.load()

        # Filter patterns
        if language:
            patterns = db.get_patterns(language.lower())
        else:
            patterns = []
            for lang in db.get_supported_languages():
                patterns.extend(db.get_patterns(lang))

        if severity:
            sev = Severity[severity.upper()]
            patterns = [p for p in patterns if p.severity == sev]

        # Display patterns
        click.echo(f"\n📋 Found {len(patterns)} patterns\n")

        for pattern in patterns:
            click.echo(f"[{pattern.severity.value}] {pattern.id}: {pattern.name}")
            click.echo(f"  Language: {pattern.language}")
            click.echo(f"  AI Likelihood: {pattern.ai_likelihood.value}")
            if pattern.cwe_id:
                click.echo(f"  CWE: {pattern.cwe_id}")
            click.echo(f"  Description: {pattern.description}")
            click.echo()

    except Exception as e:
        logger.exception("Error listing patterns")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@patterns.command("update")
def update_patterns() -> None:
    """Update vulnerability pattern database."""
    try:
        from aicsg.patterns import PatternDatabase

        db = PatternDatabase()
        db.load()
        db.reload()

        click.echo("✅ Pattern database updated successfully")
        click.echo(f"   Loaded patterns for {len(db.get_supported_languages())} languages")

    except Exception as e:
        logger.exception("Error updating patterns")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("path", type=click.Path(exists=True))
def stats(path: str) -> None:
    """Show codebase statistics and AI code analysis."""
    try:
        from aicsg.core import AICodeDetector
        from aicsg.utils import detect_language, find_source_files, read_file_safe

        path_obj = Path(path)

        if not path_obj.is_dir():
            click.echo("Error: stats command requires a directory path", err=True)
            sys.exit(1)

        click.echo("📊 Analyzing codebase...\n")

        # Find files
        files = list(find_source_files(path_obj))

        if not files:
            click.echo("No source files found.")
            return

        # Analyze files
        detector = AICodeDetector()
        total_lines = 0
        ai_files = 0
        lang_stats: dict[str, int] = {}

        for file_path in files:
            lang = detect_language(file_path)
            if lang:
                lang_stats[lang] = lang_stats.get(lang, 0) + 1

            code = read_file_safe(file_path)
            if code:
                total_lines += len(code.split("\n"))

                if lang:
                    result = detector.detect(code, lang)
                    if result.is_ai_generated:
                        ai_files += 1

        ai_percentage = (ai_files / len(files) * 100) if files else 0

        # Display results
        click.echo(f"Total Files: {len(files)}")
        click.echo(f"Total Lines: {total_lines:,}")
        click.echo(f"AI-Generated Files: {ai_files} ({ai_percentage:.1f}%)")
        click.echo(f"\nLanguage Breakdown:")
        for lang, count in sorted(lang_stats.items(), key=lambda x: x[1], reverse=True):
            click.echo(f"  {lang.capitalize()}: {count} files")

    except Exception as e:
        logger.exception("Error calculating stats")
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def _load_config(config_path: str | None) -> AICSGConfig:
    """Load configuration from file or use defaults.

    Args:
        config_path: Path to config file

    Returns:
        AICSGConfig instance
    """
    if config_path:
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with open(path, "r", encoding="utf-8") as f:
            config_data = yaml.safe_load(f)

        # Convert severity string to enum
        if "scan" in config_data and "severity_threshold" in config_data["scan"]:
            sev_str = config_data["scan"]["severity_threshold"].upper()
            config_data["scan"]["severity_threshold"] = Severity[sev_str]

        return AICSGConfig(**config_data)

    # Look for .aicsg.yaml in current directory
    default_path = Path(".aicsg.yaml")
    if default_path.exists():
        with open(default_path, "r", encoding="utf-8") as f:
            config_data = yaml.safe_load(f)

        if "scan" in config_data and "severity_threshold" in config_data["scan"]:
            sev_str = config_data["scan"]["severity_threshold"].upper()
            config_data["scan"]["severity_threshold"] = Severity[sev_str]

        return AICSGConfig(**config_data)

    return AICSGConfig()


def _generate_report(scan_result, config: AICSGConfig) -> None:
    """Generate and output report.

    Args:
        scan_result: Scan result
        config: Configuration
    """
    output_format = config.output.format.lower()

    if output_format == "json":
        generator = JSONReportGenerator(pretty=True)
        if config.output.output_file:
            generator.save(scan_result, Path(config.output.output_file))
            click.echo(f"\n✅ JSON report saved to {config.output.output_file}")
        else:
            click.echo(generator.generate(scan_result))

    elif output_format == "html":
        generator = HTMLReportGenerator()
        if config.output.output_file:
            generator.save(scan_result, Path(config.output.output_file))
            click.echo(f"\n✅ HTML report saved to {config.output.output_file}")
        else:
            click.echo("Error: --output is required for HTML format", err=True)
            sys.exit(1)

    else:  # terminal
        verbose = config.output.verbosity == "verbose"
        generator = TerminalReportGenerator(verbose=verbose)
        generator.generate(scan_result)
