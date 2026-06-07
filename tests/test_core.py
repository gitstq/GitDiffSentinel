"""
GitDiffSentinel Core Tests
核心模块测试
"""

import pytest
from gitdiffsentinel.core import GitDiffAnalyzer, ReviewEngine, ReviewReport, FileDiff, DiffHunk
from gitdiffsentinel.rules import RuleEngine


class TestGitDiffAnalyzer:
    """测试Git差异分析器"""

    def test_parse_diff_empty(self):
        """测试空diff解析"""
        analyzer = GitDiffAnalyzer.__new__(GitDiffAnalyzer)
        result = analyzer.parse_diff("")
        assert result == []

    def test_parse_diff_simple_addition(self):
        """测试简单新增解析"""
        diff_text = """diff --git a/test.py b/test.py
new file mode 100644
index 0000000..1234567
--- /dev/null
+++ b/test.py
@@ -0,0 +1,3 @@
+def hello():
+    print("Hello, World!")
+    return True
"""
        analyzer = GitDiffAnalyzer.__new__(GitDiffAnalyzer)
        result = analyzer.parse_diff(diff_text)

        assert len(result) == 1
        assert result[0].new_path == "test.py"
        assert result[0].change_type == "added"
        assert result[0].additions == 3
        assert len(result[0].hunks) == 1

    def test_parse_diff_modification(self):
        """测试修改解析"""
        diff_text = """diff --git a/main.py b/main.py
index abc1234..def5678 100644
--- a/main.py
+++ b/main.py
@@ -1,5 +1,5 @@
 def main():
-    print("old")
+    print("new")
     return 0
"""
        analyzer = GitDiffAnalyzer.__new__(GitDiffAnalyzer)
        result = analyzer.parse_diff(diff_text)

        assert len(result) == 1
        assert result[0].new_path == "main.py"
        assert result[0].change_type == "modified"
        assert result[0].additions == 1
        assert result[0].deletions == 1

    def test_parse_hunk_header(self):
        """测试hunk头解析"""
        analyzer = GitDiffAnalyzer.__new__(GitDiffAnalyzer)

        result = analyzer._parse_hunk_header("@@ -10,5 +20,3 @@")
        assert result == (10, 5, 20, 3)

        result = analyzer._parse_hunk_header("@@ -1 +1 @@")
        assert result == (1, 1, 1, 1)


class TestReviewEngine:
    """测试审查引擎"""

    def test_review_report_counts(self):
        """测试报告计数"""
        report = ReviewReport()
        assert report.critical_count == 0
        assert report.high_count == 0
        assert report.medium_count == 0
        assert report.low_count == 0
        assert report.info_count == 0

    def test_review_report_summary(self):
        """测试报告摘要"""
        report = ReviewReport(
            total_files=5,
            total_additions=100,
            total_deletions=50,
        )
        assert report.total_files == 5
        assert report.total_additions == 100
        assert report.total_deletions == 50


class TestFileDiff:
    """测试文件差异数据类"""

    def test_file_diff_creation(self):
        """测试FileDiff创建"""
        fd = FileDiff(
            old_path="old.py",
            new_path="new.py",
            change_type="modified",
            additions=10,
            deletions=5,
        )
        assert fd.old_path == "old.py"
        assert fd.new_path == "new.py"
        assert fd.change_type == "modified"
        assert fd.additions == 10
        assert fd.deletions == 5


class TestDiffHunk:
    """测试差异块数据类"""

    def test_diff_hunk_creation(self):
        """测试DiffHunk创建"""
        hunk = DiffHunk(
            old_start=1,
            old_count=5,
            new_start=1,
            new_count=7,
            header="@@ -1,5 +1,7 @@",
        )
        assert hunk.old_start == 1
        assert hunk.old_count == 5
        assert hunk.new_start == 1
        assert hunk.new_count == 7
        assert hunk.header == "@@ -1,5 +1,7 @@"
