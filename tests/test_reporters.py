"""
GitDiffSentinel Reporters Tests
报告模块测试
"""

import json
import pytest
from gitdiffsentinel.core import ReviewReport, ReviewIssue
from gitdiffsentinel.reporters import JSONReporter, HTMLReporter


class TestJSONReporter:
    """测试JSON报告器"""

    def test_render_empty_report(self):
        """测试空报告渲染"""
        reporter = JSONReporter()
        report = ReviewReport()
        output = reporter.render(report)

        data = json.loads(output)
        assert data["summary"]["total_files"] == 0
        assert data["summary"]["total_issues"] == 0
        assert data["issues"] == []

    def test_render_with_issues(self):
        """测试带问题的报告渲染"""
        reporter = JSONReporter()
        report = ReviewReport(
            total_files=2,
            total_additions=50,
            total_deletions=20,
        )
        report.issues = [
            ReviewIssue(
                rule_id="SEC-001",
                severity="critical",
                category="security",
                message="API Key泄露",
                file_path="config.py",
                line_number=10,
                suggestion="使用环境变量",
            ),
            ReviewIssue(
                rule_id="STY-001",
                severity="low",
                category="style",
                message="行过长",
                file_path="main.py",
                line_number=25,
            ),
        ]

        output = reporter.render(report)
        data = json.loads(output)

        assert data["summary"]["total_files"] == 2
        assert data["summary"]["total_issues"] == 2
        assert len(data["issues"]) == 2
        assert data["severity_counts"]["critical"] == 1
        assert data["severity_counts"]["low"] == 1

    def test_report_structure(self):
        """测试报告结构"""
        reporter = JSONReporter()
        report = ReviewReport()
        output = reporter.render(report)
        data = json.loads(output)

        assert "version" in data
        assert "timestamp" in data
        assert "summary" in data
        assert "severity_counts" in data
        assert "issues" in data
        assert "metadata" in data


class TestHTMLReporter:
    """测试HTML报告器"""

    def test_render_empty_report(self):
        """测试空报告渲染"""
        reporter = HTMLReporter()
        report = ReviewReport()
        output = reporter.render(report)

        assert "<!DOCTYPE html>" in output
        assert "GitDiffSentinel" in output
        assert "检查通过" in output

    def test_render_with_issues(self):
        """测试带问题的报告渲染"""
        reporter = HTMLReporter()
        report = ReviewReport(
            total_files=1,
            total_additions=10,
            total_deletions=5,
        )
        report.issues = [
            ReviewIssue(
                rule_id="SEC-001",
                severity="critical",
                category="security",
                message="API Key泄露",
                file_path="config.py",
                line_number=10,
                code_snippet="API_KEY = 'secret123'",
                suggestion="使用环境变量",
            ),
        ]

        output = reporter.render(report)

        assert "<!DOCTYPE html>" in output
        assert "API Key泄露" in output
        assert "config.py:10" in output
        assert "使用环境变量" in output
        assert "CRITICAL" in output

    def test_html_escaping(self):
        """测试HTML转义"""
        reporter = HTMLReporter()
        report = ReviewReport()
        report.issues = [
            ReviewIssue(
                rule_id="BUG-001",
                severity="high",
                category="bug",
                message="包含<script>标签",
                file_path="test.py",
                line_number=1,
                code_snippet="<script>alert('xss')</script>",
            ),
        ]

        output = reporter.render(report)

        # 确保特殊字符被转义
        assert "<script>" not in output or "&lt;script&gt;" in output
