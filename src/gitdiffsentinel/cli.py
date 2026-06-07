"""
GitDiffSentinel CLI
命令行接口模块
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, List

from .core import GitDiffAnalyzer, ReviewEngine, ReviewReport
from .rules import RuleEngine
from .reporters import ConsoleReporter, JSONReporter, HTMLReporter


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="gitdiffsentinel",
        description="🔍 GitDiffSentinel - 智能Git差异审查与代码质量守护引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                          # 审查暂存区变更
  %(prog)s --unstaged               # 审查工作区未暂存变更
  %(prog)s HEAD~1                   # 审查最近一个commit
  %(prog)s main feature             # 审查main与feature分支差异
  %(prog)s --format json -o report.json   # 输出JSON格式报告
  %(prog)s --format html -o report.html   # 输出HTML格式报告
  %(prog)s --severity high          # 只显示high及以上级别问题
  %(prog)s --category security      # 只显示security类别问题
  %(prog)s --list-rules             # 列出所有规则
        """,
    )

    parser.add_argument(
        "target",
        nargs="?",
        default="HEAD",
        help="目标commit/branch (默认: HEAD)",
    )

    parser.add_argument(
        "source",
        nargs="?",
        help="源commit/branch (对比模式)",
    )

    parser.add_argument(
        "-s", "--staged",
        action="store_true",
        help="审查暂存区(staged)变更",
    )

    parser.add_argument(
        "-u", "--unstaged",
        action="store_true",
        help="审查工作区(unstaged)变更",
    )

    parser.add_argument(
        "-f", "--format",
        choices=["console", "json", "html"],
        default="console",
        help="输出格式 (默认: console)",
    )

    parser.add_argument(
        "-o", "--output",
        help="输出文件路径",
    )

    parser.add_argument(
        "--severity",
        choices=["critical", "high", "medium", "low", "info"],
        help="最小严重级别过滤",
    )

    parser.add_argument(
        "--category",
        choices=["security", "style", "performance", "bug", "best_practice"],
        help="按类别过滤",
    )

    parser.add_argument(
        "--repo",
        default=".",
        help="Git仓库路径 (默认: 当前目录)",
    )

    parser.add_argument(
        "--list-rules",
        action="store_true",
        help="列出所有可用规则",
    )

    parser.add_argument(
        "--disable-rule",
        action="append",
        default=[],
        help="禁用指定规则 (可多次使用)",
    )

    parser.add_argument(
        "--enable-rule",
        action="append",
        default=[],
        help="启用指定规则 (可多次使用)",
    )

    parser.add_argument(
        "--max-line-length",
        type=int,
        default=120,
        help="最大行长度限制 (默认: 120)",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )

    parser.add_argument(
        "--fail-on",
        choices=["critical", "high", "medium", "low", "info", "none"],
        default="high",
        help="发现指定级别以上问题时返回非零退出码 (默认: high)",
    )

    return parser


def filter_issues(
    report: ReviewReport,
    min_severity: Optional[str],
    category: Optional[str],
) -> ReviewReport:
    """过滤审查问题"""
    severity_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3,
        "info": 4,
    }

    filtered_issues = report.issues

    if min_severity:
        min_level = severity_order.get(min_severity, 4)
        filtered_issues = [
            issue for issue in filtered_issues
            if severity_order.get(issue.severity, 4) <= min_level
        ]

    if category:
        filtered_issues = [
            issue for issue in filtered_issues
            if issue.category == category
        ]

    report.issues = filtered_issues
    return report


def should_fail(report: ReviewReport, fail_on: str) -> bool:
    """检查是否应该返回非零退出码"""
    if fail_on == "none":
        return False

    severity_order = {
        "critical": 0,
        "high": 1,
        "medium": 2,
        "low": 3,
        "info": 4,
    }

    fail_level = severity_order.get(fail_on, 1)

    for issue in report.issues:
        if severity_order.get(issue.severity, 4) <= fail_level:
            return True

    return False


def list_rules(rules_engine: RuleEngine):
    """列出所有规则"""
    from rich.console import Console
    from rich.table import Table
    from rich import box

    console = Console()

    table = Table(
        title="📋 GitDiffSentinel 规则列表",
        box=box.ROUNDED,
        show_header=True,
    )
    table.add_column("规则ID", style="cyan", width=10)
    table.add_column("名称", style="white", width=30)
    table.add_column("类别", style="yellow", width=12)
    table.add_column("严重级别", style="red", width=10)
    table.add_column("状态", style="green", width=8)
    table.add_column("描述", style="dim")

    category_icons = {
        "security": "🔒",
        "style": "🎨",
        "performance": "⚡",
        "bug": "🐛",
        "best_practice": "✨",
    }

    severity_colors = {
        "critical": "red",
        "high": "bright_red",
        "medium": "yellow",
        "low": "blue",
        "info": "dim",
    }

    for rule in rules_engine.rules:
        icon = category_icons.get(rule.category, "📌")
        status = "✅ 启用" if rule.config.enabled else "❌ 禁用"
        sev_color = severity_colors.get(rule.config.severity, "white")

        table.add_row(
            rule.rule_id,
            rule.name,
            f"{icon} {rule.category}",
            f"[{sev_color}]{rule.config.severity}[/{sev_color}]",
            status,
            rule.description[:50] + "..." if len(rule.description) > 50 else rule.description,
        )

    console.print()
    console.print(table)
    console.print()
    console.print(f"[dim]共 {len(rules_engine.rules)} 条规则[/dim]")
    console.print()


def main():
    """主入口函数"""
    parser = create_parser()
    args = parser.parse_args()

    # 验证仓库路径
    repo_path = Path(args.repo).resolve()
    if not (repo_path / ".git").exists():
        print(f"❌ 错误: {repo_path} 不是有效的Git仓库", file=sys.stderr)
        sys.exit(1)

    # 初始化分析器和规则引擎
    try:
        analyzer = GitDiffAnalyzer(str(repo_path))
    except ValueError as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        sys.exit(1)

    rules_engine = RuleEngine()

    # 处理规则启用/禁用
    for rule_id in args.disable_rule:
        rules_engine.disable_rule(rule_id)

    for rule_id in args.enable_rule:
        rules_engine.enable_rule(rule_id)

    # 列出规则模式
    if args.list_rules:
        list_rules(rules_engine)
        sys.exit(0)

    # 创建审查引擎
    review_engine = ReviewEngine(analyzer, rules_engine)

    # 执行审查
    try:
        report = review_engine.review(
            target=args.target,
            source=args.source,
            staged=args.staged,
            unstaged=args.unstaged,
        )
    except RuntimeError as e:
        print(f"❌ 审查失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 过滤问题
    report = filter_issues(report, args.severity, args.category)

    # 生成报告
    if args.format == "json":
        reporter = JSONReporter()
    elif args.format == "html":
        reporter = HTMLReporter()
    else:
        reporter = ConsoleReporter()

    output = reporter.render(report)

    # 输出报告
    if args.output:
        reporter.save(report, args.output)
        if args.format == "console":
            print(f"✅ 报告已保存至: {args.output}")
    elif output:
        print(output)

    # 确定退出码
    if should_fail(report, args.fail_on):
        sys.exit(1)

    sys.exit(0)


if __name__ == "__main__":
    main()
