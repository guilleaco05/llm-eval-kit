import json
from .models import SuiteResult

def render_terminal_report(result: SuiteResult) -> None:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel

    console = Console()

    # Header Panel
    color = "green" if result.pass_rate >= 80 else ("yellow" if result.pass_rate >= 50 else "red")
    summary_text = (
        f"[bold]Suite:[/bold] {result.suite_name}\n"
        f"[bold]Tests:[/bold] {result.passed_tests}/{result.total_tests} Passed ({result.pass_rate:.1f}%)\n"
        f"[bold]Duration:[/bold] {result.total_duration_ms:.1f} ms"
    )
    console.print(Panel(summary_text, title="🧪 LLM Evaluation Summary", border_style=color))

    # Results Table
    table = Table(title="Test Cases Details", show_lines=True)
    table.add_column("Status", justify="center", width=8)
    table.add_column("ID / Name", style="cyan", width=25)
    table.add_column("Latency", justify="right", width=12)
    table.add_column("Tokens", justify="right", width=10)
    table.add_column("Assertions / Output Preview", style="dim")

    for r in result.results:
        status = "✅ PASS" if r.passed else "❌ FAIL"
        lat = f"{r.latency_ms:.0f} ms"
        tok = str(r.token_count_approx)
        
        detail_lines = []
        if r.error:
            detail_lines.append(f"[red]Error: {r.error}[/red]")
        else:
            for a_res in r.assertion_results:
                icon = "✔" if a_res.passed else "✖"
                a_desc = a_res.assertion.description or f"{a_res.assertion.type}: {a_res.assertion.value}"
                if a_res.passed:
                    detail_lines.append(f"[green]{icon} {a_desc}[/green]")
                else:
                    detail_lines.append(f"[red]{icon} {a_desc} -> {a_res.error_message}[/red]")

            # Preview snippet
            preview = r.output.replace("\n", " ")[:70]
            detail_lines.append(f"[italic]Output: \"{preview}...\"[/italic]")

        table.add_row(status, f"{r.test_case.id}\n{r.test_case.name}", lat, tok, "\n".join(detail_lines))

    console.print(table)


def generate_html_report(result: SuiteResult, output_path: str = "report.html") -> None:
    pass_color = "#10b981" if result.pass_rate >= 80 else ("#f59e0b" if result.pass_rate >= 50 else "#ef4444")
    
    rows_html = ""
    for r in result.results:
        badge_class = "badge-pass" if r.passed else "badge-fail"
        badge_label = "PASSED" if r.passed else "FAILED"
        
        assertions_html = ""
        for a in r.assertion_results:
            a_icon = "✅" if a.passed else "❌"
            a_desc = a.assertion.description or f"{a.assertion.type}: {a.assertion.value}"
            err_span = f"<br/><span class='err-msg'>⚠️ {a.error_message}</span>" if not a.passed else ""
            assertions_html += f"<li>{a_icon} <strong>{a.assertion.type}</strong>: {a_desc}{err_span}</li>"

        rows_html += f"""
        <tr class="{'row-pass' if r.passed else 'row-fail'}">
            <td><span class="badge {badge_class}">{badge_label}</span></td>
            <td><strong>{r.test_case.name}</strong><br/><small style="color:#64748b;">{r.test_case.id}</small></td>
            <td><code>{r.latency_ms:.0f} ms</code></td>
            <td><code>{r.token_count_approx}</code></td>
            <td>
                <ul class="assertions-list">{assertions_html}</ul>
                <details>
                    <summary>View Output</summary>
                    <pre class="output-block">{r.output or r.error}</pre>
                </details>
            </td>
        </tr>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LLM Eval Report — {result.suite_name}</title>
    <style>
        :root {{
            --bg: #0f172a;
            --card-bg: #1e293b;
            --text: #f8fafc;
            --accent: #38bdf8;
            --pass: #10b981;
            --fail: #ef4444;
            --border: #334155;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background-color: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 30px;
        }}
        .container {{
            max-width: 1100px;
            margin: 0 auto;
        }}
        .header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: var(--card-bg);
            padding: 24px;
            border-radius: 12px;
            border: 1px solid var(--border);
            margin-bottom: 24px;
        }}
        .metrics {{
            display: flex;
            gap: 20px;
        }}
        .metric-box {{
            text-align: center;
            background: #0f172a;
            padding: 12px 20px;
            border-radius: 8px;
            border: 1px solid var(--border);
        }}
        .metric-val {{
            font-size: 1.5rem;
            font-weight: bold;
            color: var(--accent);
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--card-bg);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid var(--border);
        }}
        th, td {{
            padding: 16px;
            text-align: left;
            border-bottom: 1px solid var(--border);
            vertical-align: top;
        }}
        th {{
            background: #0f172a;
            color: #94a3b8;
            font-size: 0.85rem;
            text-transform: uppercase;
        }}
        .badge {{
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: bold;
        }}
        .badge-pass {{ background: rgba(16, 185, 129, 0.2); color: var(--pass); border: 1px solid var(--pass); }}
        .badge-fail {{ background: rgba(239, 68, 68, 0.2); color: var(--fail); border: 1px solid var(--fail); }}
        .assertions-list {{ margin: 0; padding-left: 20px; font-size: 0.9rem; }}
        .err-msg {{ color: #f87171; font-size: 0.85rem; }}
        details {{ margin-top: 8px; font-size: 0.85rem; }}
        summary {{ cursor: pointer; color: var(--accent); }}
        .output-block {{
            background: #090d16;
            padding: 12px;
            border-radius: 6px;
            overflow-x: auto;
            white-space: pre-wrap;
            color: #cbd5e1;
            font-size: 0.8rem;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div>
                <h1 style="margin:0 0 8px 0; font-size: 1.6rem;">🧪 {result.suite_name}</h1>
                <span style="color:#94a3b8; font-size:0.9rem;">Automated LLM Test Suite Report</span>
            </div>
            <div class="metrics">
                <div class="metric-box">
                    <div class="metric-val" style="color:{pass_color};">{result.pass_rate:.1f}%</div>
                    <div style="font-size:0.75rem; color:#94a3b8;">PASS RATE</div>
                </div>
                <div class="metric-box">
                    <div class="metric-val">{result.passed_tests}/{result.total_tests}</div>
                    <div style="font-size:0.75rem; color:#94a3b8;">TESTS PASSED</div>
                </div>
                <div class="metric-box">
                    <div class="metric-val">{result.total_duration_ms:.0f} ms</div>
                    <div style="font-size:0.75rem; color:#94a3b8;">TOTAL TIME</div>
                </div>
            </div>
        </div>

        <table>
            <thead>
                <tr>
                    <th>Status</th>
                    <th>Test Case</th>
                    <th>Latency</th>
                    <th>Tokens</th>
                    <th>Assertions & Output</th>
                </tr>
            </thead>
            <tbody>
                {rows_html}
            </tbody>
        </table>
    </div>
</body>
</html>"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)
