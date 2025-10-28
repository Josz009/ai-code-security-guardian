"""Terminal report generator with rich formatting."""

import logging
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from aicsg.models import ScanResult, Severity
from aicsg.utils import format_duration, get_risk_level

logger = logging.getLogger(__name__)


class TerminalReportGenerator:
    """Generates formatted terminal reports."""

    SEVERITY_COLORS = {
        Severity.CRITICAL: "red",
        Severity.HIGH: "orange3",
        Severity.MEDIUM: "yellow",
        Severity.LOW: "cyan",
        Severity.INFO: "blue",
    }

    SEVERITY_ICONS = {
        Severity.CRITICAL: "🔴",
        Severity.HIGH: "🟠",
        Severity.MEDIUM: "🟡",
        Severity.LOW: "🔵",
        Severity.INFO: "⚪",
    }

    def __init__(self, verbose: bool = False) -> None:
        """Initialize terminal report generator.

        Args:
            verbose: Whether to show verbose output
        """
        self.verbose = verbose
        self.console = Console()

    def generate(self, scan_result: ScanResult) -> None:
        """Generate and print terminal report.

        Args:
            scan_result: Scan result to report on
        """
        self._print_header()
        self._print_summary(scan_result)
        self._print_vulnerability_counts(scan_result)

        if scan_result.vulnerabilities:
            self._print_top_issues(scan_result)

            if self.verbose:
                self._print_all_vulnerabilities(scan_result)

        self._print_footer(scan_result)

    def _print_header(self) -> None:
        """Print report header."""
        header = Text()
        header.append("🛡️  AI Code Security Guardian\n", style="bold cyan")
        header.append("Security Analysis Report", style="dim")

        self.console.print(Panel(header, border_style="cyan"))
        self.console.print()

    def _print_summary(self, scan_result: ScanResult) -> None:
        """Print scan summary.

        Args:
            scan_result: Scan result
        """
        risk_level = get_risk_level(scan_result.risk_score)
        risk_color = self._get_risk_color(risk_level)

        table = Table(title="📊 Scan Summary", show_header=False, box=None)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")

        table.add_row("Files Scanned", str(scan_result.total_files_scanned))
        table.add_row("Lines of Code", f"{scan_result.total_lines_of_code:,}")
        table.add_row(
            "AI-Generated Code", f"{scan_result.ai_code_percentage:.1f}%"
        )
        table.add_row(
            "Risk Score",
            f"[{risk_color}]{scan_result.risk_score:.1f}/100 ({risk_level})[/{risk_color}]",
        )
        table.add_row(
            "Scan Duration", format_duration(scan_result.scan_duration_seconds)
        )

        self.console.print(table)
        self.console.print()

    def _print_vulnerability_counts(self, scan_result: ScanResult) -> None:
        """Print vulnerability counts by severity.

        Args:
            scan_result: Scan result
        """
        table = Table(title="🚨 Vulnerabilities Found", box=None)
        table.add_column("Severity", style="bold")
        table.add_column("Count", justify="right", style="bold")

        critical_count = scan_result.get_critical_count()
        high_count = scan_result.get_high_count()
        medium_count = scan_result.get_medium_count()
        low_count = scan_result.get_low_count()
        info_count = scan_result.get_info_count()

        if critical_count > 0:
            table.add_row(
                f"{self.SEVERITY_ICONS[Severity.CRITICAL]} CRITICAL",
                f"[red]{critical_count}[/red]",
            )
        if high_count > 0:
            table.add_row(
                f"{self.SEVERITY_ICONS[Severity.HIGH]} HIGH",
                f"[orange3]{high_count}[/orange3]",
            )
        if medium_count > 0:
            table.add_row(
                f"{self.SEVERITY_ICONS[Severity.MEDIUM]} MEDIUM",
                f"[yellow]{medium_count}[/yellow]",
            )
        if low_count > 0:
            table.add_row(
                f"{self.SEVERITY_ICONS[Severity.LOW]} LOW", f"[cyan]{low_count}[/cyan]"
            )
        if info_count > 0:
            table.add_row(
                f"{self.SEVERITY_ICONS[Severity.INFO]} INFO",
                f"[blue]{info_count}[/blue]",
            )

        if scan_result.get_total_vulnerabilities() == 0:
            table.add_row("✅ No vulnerabilities found!", "[green]0[/green]")

        self.console.print(table)
        self.console.print()

    def _print_top_issues(self, scan_result: ScanResult, count: int = 5) -> None:
        """Print top priority issues.

        Args:
            scan_result: Scan result
            count: Number of issues to show
        """
        # Sort by priority score
        sorted_vulns = sorted(
            scan_result.vulnerabilities,
            key=lambda v: v.priority_score,
            reverse=True,
        )[:count]

        self.console.print(f"[bold]Top {min(count, len(sorted_vulns))} Issues:[/bold]")
        self.console.print()

        for i, vuln in enumerate(sorted_vulns, 1):
            severity_color = self.SEVERITY_COLORS[vuln.severity]
            icon = self.SEVERITY_ICONS[vuln.severity]

            title = (
                f"[{severity_color}]{icon} [{vuln.severity.value}] {vuln.name}[/{severity_color}]"
            )

            content = Text()
            content.append(f"📄 File: ", style="dim")
            content.append(f"{vuln.file_path}:{vuln.line_number}\n", style="cyan")

            content.append(f"📝 Issue: ", style="dim")
            content.append(f"{vuln.description}\n\n", style="white")

            if vuln.ai_likelihood.value == "high":
                content.append(
                    f"🤖 AI Code: High likelihood (confidence: {vuln.ai_confidence:.2f})\n",
                    style="magenta",
                )

            content.append(f"✅ Fix: ", style="dim")
            content.append(f"{vuln.remediation}\n", style="green")

            if vuln.cwe_id or vuln.owasp_category:
                content.append(f"🔗 ", style="dim")
                refs = []
                if vuln.cwe_id:
                    refs.append(vuln.cwe_id)
                if vuln.owasp_category:
                    refs.append(vuln.owasp_category)
                content.append(" | ".join(refs), style="blue dim")

            self.console.print(Panel(content, title=title, border_style=severity_color))
            self.console.print()

    def _print_all_vulnerabilities(self, scan_result: ScanResult) -> None:
        """Print all vulnerabilities in verbose mode.

        Args:
            scan_result: Scan result
        """
        self.console.print("[bold]All Vulnerabilities:[/bold]")
        self.console.print()

        # Group by file
        by_file: dict[str, list[Any]] = {}
        for vuln in scan_result.vulnerabilities:
            if vuln.file_path not in by_file:
                by_file[vuln.file_path] = []
            by_file[vuln.file_path].append(vuln)

        for file_path, vulns in sorted(by_file.items()):
            self.console.print(f"[bold cyan]📄 {file_path}[/bold cyan]")

            for vuln in sorted(vulns, key=lambda v: v.line_number):
                severity_color = self.SEVERITY_COLORS[vuln.severity]
                icon = self.SEVERITY_ICONS[vuln.severity]

                self.console.print(
                    f"  {icon} Line {vuln.line_number}: "
                    f"[{severity_color}]{vuln.name}[/{severity_color}]"
                )

            self.console.print()

    def _print_footer(self, scan_result: ScanResult) -> None:
        """Print report footer.

        Args:
            scan_result: Scan result
        """
        footer = Text()
        footer.append(f"Scan ID: {scan_result.scan_id}\n", style="dim")
        footer.append(f"Scanner Version: {scan_result.scanner_version}", style="dim")

        self.console.print(Panel(footer, border_style="dim"))

    def _get_risk_color(self, risk_level: str) -> str:
        """Get color for risk level.

        Args:
            risk_level: Risk level string

        Returns:
            Color name
        """
        colors = {
            "CRITICAL": "red",
            "HIGH": "orange3",
            "MEDIUM": "yellow",
            "LOW": "cyan",
            "MINIMAL": "green",
        }
        return colors.get(risk_level, "white")

    def print_statistics(self, stats: dict[str, Any]) -> None:
        """Print scanner statistics.

        Args:
            stats: Statistics dictionary
        """
        self.console.print("[bold cyan]Scanner Statistics[/bold cyan]")
        self.console.print()

        table = Table(show_header=False, box=None)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")

        table.add_row("Version", stats.get("version", "unknown"))
        table.add_row(
            "Supported Languages", ", ".join(stats.get("supported_languages", []))
        )
        table.add_row(
            "Total Patterns", str(stats.get("pattern_database", {}).get("total_patterns", 0))
        )
        table.add_row(
            "AI Detection", "Enabled" if stats.get("ai_detection_enabled") else "Disabled"
        )

        self.console.print(table)
