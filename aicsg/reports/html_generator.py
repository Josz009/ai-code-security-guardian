"""HTML report generator."""

import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Template

from aicsg.models import ScanResult, Severity
from aicsg.utils import (
    calculate_security_metrics,
    estimate_fix_time,
    format_duration,
    get_most_vulnerable_files,
    get_risk_level,
    group_vulnerabilities_by_severity,
)

logger = logging.getLogger(__name__)


class HTMLReportGenerator:
    """Generates HTML reports from scan results."""

    def generate(self, scan_result: ScanResult) -> str:
        """Generate HTML report.

        Args:
            scan_result: Scan result to report on

        Returns:
            HTML string
        """
        template_path = Path(__file__).parent / "templates" / "report.html.jinja2"

        if not template_path.exists():
            # Use inline template if file doesn't exist
            template_str = self._get_inline_template()
            template = Template(template_str)
        else:
            with open(template_path, "r", encoding="utf-8") as f:
                template = Template(f.read())

        # Prepare data
        metrics = calculate_security_metrics(scan_result)
        fix_time = estimate_fix_time(scan_result.vulnerabilities)
        grouped_vulns = group_vulnerabilities_by_severity(scan_result.vulnerabilities)
        top_files = get_most_vulnerable_files(scan_result.vulnerabilities, count=10)

        # Render template
        html_content = template.render(
            scan_result=scan_result,
            metrics=metrics,
            fix_time=fix_time,
            grouped_vulnerabilities=grouped_vulns,
            top_vulnerable_files=top_files,
            risk_level=get_risk_level(scan_result.risk_score),
            format_duration=format_duration,
            current_date=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            Severity=Severity,
        )

        return html_content

    def save(self, scan_result: ScanResult, output_path: Path) -> None:
        """Save HTML report to file.

        Args:
            scan_result: Scan result to report on
            output_path: Path to save report
        """
        logger.info(f"Generating HTML report to {output_path}")

        html_content = self.generate(scan_result)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        file_size = len(html_content.encode("utf-8"))
        logger.info(f"HTML report saved successfully ({file_size:,} bytes)")

    def _get_inline_template(self) -> str:
        """Get inline HTML template.

        Returns:
            HTML template string
        """
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Code Security Guardian - Security Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f7fa;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 20px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        header p {
            font-size: 1.2em;
            opacity: 0.9;
        }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .summary-card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            border-left: 4px solid #667eea;
        }

        .summary-card h3 {
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }

        .summary-card .value {
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
        }

        .risk-critical { color: #e74c3c; border-left-color: #e74c3c; }
        .risk-high { color: #e67e22; border-left-color: #e67e22; }
        .risk-medium { color: #f39c12; border-left-color: #f39c12; }
        .risk-low { color: #3498db; border-left-color: #3498db; }
        .risk-minimal { color: #2ecc71; border-left-color: #2ecc71; }

        .section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .section h2 {
            margin-bottom: 20px;
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }

        .severity-counts {
            display: flex;
            gap: 15px;
            flex-wrap: wrap;
            margin-bottom: 20px;
        }

        .severity-badge {
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            color: white;
        }

        .severity-critical { background: #e74c3c; }
        .severity-high { background: #e67e22; }
        .severity-medium { background: #f39c12; }
        .severity-low { background: #3498db; }
        .severity-info { background: #95a5a6; }

        .vulnerability {
            border: 1px solid #e0e0e0;
            border-left: 4px solid #667eea;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 5px;
            background: #fafafa;
        }

        .vulnerability.critical { border-left-color: #e74c3c; }
        .vulnerability.high { border-left-color: #e67e22; }
        .vulnerability.medium { border-left-color: #f39c12; }
        .vulnerability.low { border-left-color: #3498db; }

        .vulnerability h3 {
            margin-bottom: 10px;
            color: #333;
        }

        .vulnerability .meta {
            color: #666;
            font-size: 0.9em;
            margin-bottom: 10px;
        }

        .vulnerability .description {
            margin-bottom: 15px;
            line-height: 1.8;
        }

        .vulnerability .code-snippet {
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            line-height: 1.5;
            margin-bottom: 15px;
        }

        .vulnerability .remediation {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            padding: 15px;
            border-radius: 5px;
            color: #155724;
        }

        .vulnerability .remediation strong {
            display: block;
            margin-bottom: 5px;
            color: #0f4119;
        }

        .vulnerability .tags {
            margin-top: 10px;
        }

        .tag {
            display: inline-block;
            background: #e0e0e0;
            padding: 4px 10px;
            border-radius: 3px;
            font-size: 0.85em;
            margin-right: 5px;
            color: #666;
        }

        .chart-container {
            margin: 20px 0;
            padding: 20px;
            background: #fafafa;
            border-radius: 5px;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }

        table th {
            background: #667eea;
            color: white;
            padding: 12px;
            text-align: left;
        }

        table td {
            padding: 12px;
            border-bottom: 1px solid #e0e0e0;
        }

        table tr:hover {
            background: #f5f7fa;
        }

        footer {
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
        }

        .ai-badge {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 4px 10px;
            border-radius: 3px;
            font-size: 0.85em;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🛡️ AI Code Security Guardian</h1>
            <p>Security Analysis Report - {{ current_date }}</p>
            <p style="font-size: 0.9em; margin-top: 10px;">Scan ID: {{ scan_result.scan_id }} | Version: {{ scan_result.scanner_version }}</p>
        </header>

        <!-- Executive Summary -->
        <div class="summary-grid">
            <div class="summary-card">
                <h3>Files Scanned</h3>
                <div class="value">{{ scan_result.total_files_scanned }}</div>
            </div>
            <div class="summary-card">
                <h3>Lines of Code</h3>
                <div class="value">{{ "{:,}".format(scan_result.total_lines_of_code) }}</div>
            </div>
            <div class="summary-card">
                <h3>Vulnerabilities</h3>
                <div class="value">{{ metrics.total_vulnerabilities }}</div>
            </div>
            <div class="summary-card risk-{{ risk_level.lower() }}">
                <h3>Risk Score</h3>
                <div class="value">{{ "%.1f"|format(scan_result.risk_score) }}/100</div>
                <p style="margin-top: 5px; font-weight: bold;">{{ risk_level }}</p>
            </div>
            <div class="summary-card">
                <h3>AI-Generated Code</h3>
                <div class="value">{{ "%.1f"|format(scan_result.ai_code_percentage) }}%</div>
            </div>
            <div class="summary-card">
                <h3>Scan Duration</h3>
                <div class="value" style="font-size: 1.8em;">{{ format_duration(scan_result.scan_duration_seconds) }}</div>
            </div>
        </div>

        <!-- Vulnerability Breakdown -->
        <div class="section">
            <h2>📊 Vulnerability Breakdown</h2>
            <div class="severity-counts">
                {% if metrics.critical_count > 0 %}
                <span class="severity-badge severity-critical">🔴 CRITICAL: {{ metrics.critical_count }}</span>
                {% endif %}
                {% if metrics.high_count > 0 %}
                <span class="severity-badge severity-high">🟠 HIGH: {{ metrics.high_count }}</span>
                {% endif %}
                {% if metrics.medium_count > 0 %}
                <span class="severity-badge severity-medium">🟡 MEDIUM: {{ metrics.medium_count }}</span>
                {% endif %}
                {% if metrics.low_count > 0 %}
                <span class="severity-badge severity-low">🔵 LOW: {{ metrics.low_count }}</span>
                {% endif %}
            </div>

            <h3>Estimated Fix Time</h3>
            <p><strong>Total: {{ fix_time.total_hours }} hours</strong> (approximately {{ fix_time.total_days }} days)</p>
        </div>

        <!-- Top Vulnerable Files -->
        {% if top_vulnerable_files %}
        <div class="section">
            <h2>📄 Most Vulnerable Files</h2>
            <table>
                <thead>
                    <tr>
                        <th>File Path</th>
                        <th>Vulnerabilities</th>
                    </tr>
                </thead>
                <tbody>
                    {% for file_path, count in top_vulnerable_files %}
                    <tr>
                        <td>{{ file_path }}</td>
                        <td><strong>{{ count }}</strong></td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endif %}

        <!-- AI-Generated Files -->
        {% if scan_result.ai_generated_files %}
        <div class="section">
            <h2>🤖 AI-Generated Code Detected</h2>
            <p>The following files were identified as likely AI-generated:</p>
            <ul>
                {% for file in scan_result.ai_generated_files[:20] %}
                <li>{{ file }}</li>
                {% endfor %}
                {% if scan_result.ai_generated_files|length > 20 %}
                <li><em>...and {{ scan_result.ai_generated_files|length - 20 }} more files</em></li>
                {% endif %}
            </ul>
        </div>
        {% endif %}

        <!-- Detailed Findings -->
        {% for severity_name, vulns in grouped_vulnerabilities.items() %}
        {% if vulns %}
        <div class="section">
            <h2>{{ severity_name }} Severity Issues ({{ vulns|length }})</h2>
            {% for vuln in vulns %}
            <div class="vulnerability {{ severity_name.lower() }}">
                <h3>{{ vuln.name }}</h3>
                <div class="meta">
                    📄 <strong>{{ vuln.file_path }}</strong> : Line {{ vuln.line_number }}
                    {% if vuln.ai_likelihood.value == 'high' %}
                    <span class="ai-badge">🤖 AI Code ({{ "%.0f"|format(vuln.ai_confidence * 100) }}% confidence)</span>
                    {% endif %}
                </div>
                <div class="description">
                    {{ vuln.description }}
                </div>
                {% if vuln.code_snippet %}
                <pre class="code-snippet">{{ vuln.code_snippet }}</pre>
                {% endif %}
                <div class="remediation">
                    <strong>✅ Remediation:</strong>
                    {{ vuln.remediation }}
                </div>
                <div class="tags">
                    {% if vuln.cwe_id %}
                    <span class="tag">{{ vuln.cwe_id }}</span>
                    {% endif %}
                    {% if vuln.owasp_category %}
                    <span class="tag">{{ vuln.owasp_category }}</span>
                    {% endif %}
                    <span class="tag">Priority: {{ "%.0f"|format(vuln.priority_score) }}/100</span>
                </div>
            </div>
            {% endfor %}
        </div>
        {% endif %}
        {% endfor %}

        <footer>
            <p>Generated by AI Code Security Guardian v{{ scan_result.scanner_version }}</p>
            <p>Report generated on {{ current_date }}</p>
        </footer>
    </div>
</body>
</html>"""
