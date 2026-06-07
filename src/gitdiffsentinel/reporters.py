"""
GitDiffSentinel Reporters
报告生成模块 - 控制台/JSON/HTML多格式报告输出
"""

import json
import html
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich import box

from .core import ReviewReport, ReviewIssue


class BaseReporter(ABC):
    """报告基类"""

    def __init__(self):
        self.console = Console()

    @abstractmethod
    def render(self, report: ReviewReport) -> str:
        """渲染报告"""
        pass

    def save(self, report: ReviewReport, output_path: str):
        """保存报告到文件"""
        content = self.render(report)
        Path(output_path).write_text(content, encoding="utf-8")


class ConsoleReporter(BaseReporter):
    """控制台报告器 - 使用Rich美化终端输出"""

    SEVERITY_COLORS = {
        "critical": "red",
        "high": "bright_red",
        "medium": "yellow",
        "low": "blue",
        "info": "dim",
    }

    SEVERITY_ICONS = {
        "critical": "🔴",
        "high": "🟠",
        "medium": "🟡",
        "low": "🔵",
        "info": "⚪",
    }

    CATEGORY_ICONS = {
        "security": "🔒",
        "style": "🎨",
        "performance": "⚡",
        "bug": "🐛",
        "best_practice": "✨",
    }

    def render(self, report: ReviewReport) -> str:
        """渲染控制台报告"""
        self._print_header(report)
        self._print_summary(report)

        if report.issues:
            self._print_issues(report.issues)
            self._print_category_breakdown(report)
        else:
            self.console.print(Panel(
                "🎉 恭喜！未发现任何问题",
                style="green",
                box=box.ROUNDED,
            ))

        self._print_footer(report)
        return ""

    def _print_header(self, report: ReviewReport):
        """打印报告头"""
        title = Text("🔍 GitDiffSentinel - 智能代码审查报告", style="bold cyan")
        self.console.print()
        self.console.print(title)
        self.console.print("─" * 60)

    def _print_summary(self, report: ReviewReport):
        """打印摘要信息"""
        summary_table = Table(
            title="📊 审查摘要",
            box=box.ROUNDED,
            show_header=False,
        )
        summary_table.add_column("指标", style="cyan", width=20)
        summary_table.add_column("数值", style="white")

        summary_table.add_row("审查文件数", str(report.total_files))
        summary_table.add_row("新增行数", f"[green]+{report.total_additions}[/green]")
        summary_table.add_row("删除行数", f"[red]-{report.total_deletions}[/red]")
        summary_table.add_row("发现问题数", str(len(report.issues)))
        summary_table.add_row("审查耗时", f"{report.duration_ms:.0f}ms")

        self.console.print(summary_table)
        self.console.print()

        # 严重级别统计
        if report.issues:
            severity_table = Table(
                title="🚨 问题严重级别分布",
                box=box.ROUNDED,
                show_header=True,
            )
            severity_table.add_column("级别", style="bold")
            severity_table.add_column("数量", justify="right")
            severity_table.add_column("图标", justify="center")

            for sev in ["critical", "high", "medium", "low", "info"]:
                count = getattr(report, f"{sev}_count", 0)
                if count > 0:
                    color = self.SEVERITY_COLORS.get(sev, "white")
                    icon = self.SEVERITY_ICONS.get(sev, "")
                    severity_table.add_row(
                        f"[{color}]{sev.upper()}[/{color}]",
                        f"[{color}]{count}[/{color}]",
                        icon,
                    )

            self.console.print(severity_table)
            self.console.print()

    def _print_issues(self, issues: List[ReviewIssue]):
        """打印问题详情"""
        # 按严重级别排序
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        sorted_issues = sorted(issues, key=lambda x: severity_order.get(x.severity, 5))

        self.console.print("[bold cyan]📋 问题详情[/bold cyan]")
        self.console.print()

        for idx, issue in enumerate(sorted_issues, 1):
            color = self.SEVERITY_COLORS.get(issue.severity, "white")
            icon = self.SEVERITY_ICONS.get(issue.severity, "")
            cat_icon = self.CATEGORY_ICONS.get(issue.category, "📌")

            # 问题标题
            title = f"{icon} [{color}]{issue.severity.upper()}[/{color}] {cat_icon} {issue.message}"
            self.console.print(f"[bold]{idx}.[/bold] {title}")

            # 位置信息
            self.console.print(f"   📁 {issue.file_path}:{issue.line_number}")
            self.console.print(f"   🏷️  规则: {issue.rule_id}")

            # 代码片段
            if issue.code_snippet:
                snippet = issue.code_snippet[:100]
                if len(issue.code_snippet) > 100:
                    snippet += "..."
                self.console.print(f"   💻 [dim]{snippet}[/dim]")

            # 建议
            if issue.suggestion:
                self.console.print(f"   💡 [green]{issue.suggestion}[/green]")

            self.console.print()

    def _print_category_breakdown(self, report: ReviewReport):
        """打印分类统计"""
        if "category_breakdown" in report.summary:
            self.console.print("[bold cyan]📈 分类统计[/bold cyan]")
            cat_table = Table(box=box.SIMPLE, show_header=False)
            cat_table.add_column("分类", style="bold")
            cat_table.add_column("数量", justify="right")

            for cat, count in report.summary["category_breakdown"].items():
                icon = self.CATEGORY_ICONS.get(cat, "📌")
                cat_table.add_row(f"{icon} {cat}", str(count))

            self.console.print(cat_table)
            self.console.print()

    def _print_footer(self, report: ReviewReport):
        """打印报告尾"""
        self.console.print("─" * 60)
        self.console.print(f"[dim]生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]")
        self.console.print()


class JSONReporter(BaseReporter):
    """JSON报告器"""

    def render(self, report: ReviewReport) -> str:
        """渲染JSON报告"""
        data = {
            "version": "1.0.0",
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_files": report.total_files,
                "total_additions": report.total_additions,
                "total_deletions": report.total_deletions,
                "total_issues": len(report.issues),
                "duration_ms": report.duration_ms,
            },
            "severity_counts": {
                "critical": report.critical_count,
                "high": report.high_count,
                "medium": report.medium_count,
                "low": report.low_count,
                "info": report.info_count,
            },
            "issues": [
                {
                    "rule_id": issue.rule_id,
                    "severity": issue.severity,
                    "category": issue.category,
                    "message": issue.message,
                    "file_path": issue.file_path,
                    "line_number": issue.line_number,
                    "column": issue.column,
                    "suggestion": issue.suggestion,
                    "code_snippet": issue.code_snippet,
                    "confidence": issue.confidence,
                }
                for issue in report.issues
            ],
            "metadata": report.summary,
        }
        return json.dumps(data, indent=2, ensure_ascii=False)


class HTMLReporter(BaseReporter):
    """HTML报告器"""

    SEVERITY_COLORS = {
        "critical": "#dc3545",
        "high": "#fd7e14",
        "medium": "#ffc107",
        "low": "#17a2b8",
        "info": "#6c757d",
    }

    def render(self, report: ReviewReport) -> str:
        """渲染HTML报告"""
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        sorted_issues = sorted(
            report.issues,
            key=lambda x: severity_order.get(x.severity, 5)
        )

        issues_html = ""
        for idx, issue in enumerate(sorted_issues, 1):
            color = self.SEVERITY_COLORS.get(issue.severity, "#6c757d")
            issues_html += self._issue_template(idx, issue, color)

        total_issues = len(report.issues)
        status = "pass" if total_issues == 0 else "fail"
        status_icon = "✅" if total_issues == 0 else "⚠️"
        status_text = "检查通过" if total_issues == 0 else f"发现 {total_issues} 个问题"

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitDiffSentinel 审查报告</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f7fa;
            color: #333;
            line-height: 1.6;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        }}
        .header h1 {{ font-size: 2em; margin-bottom: 10px; }}
        .header p {{ opacity: 0.9; }}
        .status {{
            display: inline-block;
            padding: 8px 20px;
            border-radius: 20px;
            font-weight: bold;
            margin-top: 15px;
        }}
        .status.pass {{ background: #28a745; }}
        .status.fail {{ background: #dc3545; }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .stat-card {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            text-align: center;
        }}
        .stat-card .number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-card .label {{ color: #666; margin-top: 5px; }}
        .issues-section {{ background: white; border-radius: 12px; padding: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); }}
        .issues-section h2 {{ margin-bottom: 20px; color: #333; }}
        .issue {{
            border-left: 4px solid #ddd;
            padding: 20px;
            margin-bottom: 15px;
            background: #fafbfc;
            border-radius: 0 8px 8px 0;
        }}
        .issue-header {{
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
        }}
        .severity-badge {{
            padding: 4px 12px;
            border-radius: 12px;
            color: white;
            font-size: 0.85em;
            font-weight: bold;
            text-transform: uppercase;
        }}
        .issue-title {{ font-weight: bold; color: #333; }}
        .issue-meta {{ color: #666; font-size: 0.9em; margin: 8px 0; }}
        .code-snippet {{
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 15px;
            border-radius: 8px;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 0.9em;
            overflow-x: auto;
            margin: 10px 0;
        }}
        .suggestion {{
            background: #e8f5e9;
            border: 1px solid #4caf50;
            padding: 12px;
            border-radius: 8px;
            margin-top: 10px;
            color: #2e7d32;
        }}
        .footer {{
            text-align: center;
            padding: 30px;
            color: #666;
            font-size: 0.9em;
        }}
        @media (max-width: 768px) {{
            .container {{ padding: 10px; }}
            .header {{ padding: 25px; }}
            .header h1 {{ font-size: 1.5em; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 GitDiffSentinel</h1>
            <p>智能Git差异审查与代码质量守护引擎</p>
            <div class="status {status}">{status_icon} {status_text}</div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="number">{report.total_files}</div>
                <div class="label">审查文件数</div>
            </div>
            <div class="stat-card">
                <div class="number" style="color: #28a745;">+{report.total_additions}</div>
                <div class="label">新增行数</div>
            </div>
            <div class="stat-card">
                <div class="number" style="color: #dc3545;">-{report.total_deletions}</div>
                <div class="label">删除行数</div>
            </div>
            <div class="stat-card">
                <div class="number" style="color: {'#28a745' if total_issues == 0 else '#dc3545'};">{total_issues}</div>
                <div class="label">发现问题数</div>
            </div>
        </div>

        <div class="issues-section">
            <h2>📋 问题详情</h2>
            {issues_html if issues_html else '<p style="text-align: center; color: #28a745; font-size: 1.2em;">🎉 恭喜！未发现任何问题</p>'}
        </div>

        <div class="footer">
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | GitDiffSentinel v1.0.0</p>
        </div>
    </div>
</body>
</html>"""

    def _issue_template(self, idx: int, issue: ReviewIssue, color: str) -> str:
        """生成单个问题的HTML模板"""
        code = html.escape(issue.code_snippet) if issue.code_snippet else ""
        suggestion = html.escape(issue.suggestion) if issue.suggestion else ""

        code_block = f'<div class="code-snippet"><code>{code}</code></div>' if code else ""
        suggestion_block = f'<div class="suggestion">💡 {suggestion}</div>' if suggestion else ""

        return f"""
        <div class="issue" style="border-left-color: {color};">
            <div class="issue-header">
                <span class="severity-badge" style="background: {color};">{issue.severity.upper()}</span>
                <span class="issue-title">{html.escape(issue.message)}</span>
            </div>
            <div class="issue-meta">
                📁 {html.escape(issue.file_path)}:{issue.line_number} | 🏷️ {issue.rule_id} | 📂 {issue.category}
            </div>
            {code_block}
            {suggestion_block}
        </div>
        """
