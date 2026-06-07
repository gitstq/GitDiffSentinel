"""
GitDiffSentinel Core Engine
核心引擎模块 - Git差异分析与审查引擎
"""

import subprocess
import re
import os
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple, Any
from pathlib import Path


@dataclass
class DiffHunk:
    """差异块数据类"""
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: List[str] = field(default_factory=list)
    header: str = ""


@dataclass
class FileDiff:
    """文件差异数据类"""
    old_path: str
    new_path: str
    change_type: str  # added, deleted, modified, renamed
    hunks: List[DiffHunk] = field(default_factory=list)
    additions: int = 0
    deletions: int = 0
    is_binary: bool = False
    similarity: float = 0.0


@dataclass
class ReviewIssue:
    """审查问题数据类"""
    rule_id: str
    severity: str  # critical, high, medium, low, info
    category: str  # security, style, performance, bug, best_practice
    message: str
    file_path: str
    line_number: int
    column: int = 0
    suggestion: str = ""
    code_snippet: str = ""
    confidence: float = 1.0


@dataclass
class ReviewReport:
    """审查报告数据类"""
    total_files: int = 0
    total_additions: int = 0
    total_deletions: int = 0
    issues: List[ReviewIssue] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    duration_ms: float = 0.0

    @property
    def critical_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "critical")

    @property
    def high_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "high")

    @property
    def medium_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "medium")

    @property
    def low_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "low")

    @property
    def info_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == "info")


class GitDiffAnalyzer:
    """Git差异分析器"""

    def __init__(self, repo_path: str = "."):
        self.repo_path = Path(repo_path).resolve()
        self._validate_repo()

    def _validate_repo(self):
        """验证Git仓库"""
        git_dir = self.repo_path / ".git"
        if not git_dir.exists():
            raise ValueError(f"Not a git repository: {self.repo_path}")

    def _run_git(self, args: List[str]) -> str:
        """执行Git命令"""
        cmd = ["git", "-C", str(self.repo_path)] + args
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            if result.returncode != 0:
                raise RuntimeError(f"Git command failed: {result.stderr}")
            return result.stdout
        except subprocess.TimeoutExpired:
            raise RuntimeError("Git command timed out")

    def get_diff(
        self,
        target: str = "HEAD",
        source: Optional[str] = None,
        staged: bool = False,
        unstaged: bool = False,
        paths: Optional[List[str]] = None,
    ) -> str:
        """
        获取Git差异

        Args:
            target: 目标commit/branch
            source: 源commit/branch (对比模式)
            staged: 是否只查看暂存区
            unstaged: 是否只查看工作区
            paths: 指定文件路径
        """
        args = ["diff", "--no-color", "--no-ext-diff"]

        if staged:
            args.append("--staged")
        elif unstaged:
            args.extend(["--", "."])
        elif source:
            args.extend([source, target])
        else:
            args.append(target)

        if paths and not staged and not unstaged:
            args.append("--")
            args.extend(paths)

        return self._run_git(args)

    def parse_diff(self, diff_text: str) -> List[FileDiff]:
        """
        解析Git diff文本

        Args:
            diff_text: Git diff原始文本

        Returns:
            文件差异列表
        """
        if not diff_text.strip():
            return []

        file_diffs = []
        current_file: Optional[FileDiff] = None
        current_hunk: Optional[DiffHunk] = None

        lines = diff_text.split("\n")
        i = 0

        while i < len(lines):
            line = lines[i]

            # 检测新文件差异开始
            if line.startswith("diff --git"):
                if current_file:
                    file_diffs.append(current_file)
                current_file = None
                current_hunk = None
                i += 1
                continue

            # 解析旧文件路径
            if line.startswith("--- "):
                old_path = line[4:].strip()
                if old_path.startswith("a/"):
                    old_path = old_path[2:]
                if old_path == "/dev/null":
                    old_path = ""

                # 查找对应的+++行
                if i + 1 < len(lines) and lines[i + 1].startswith("+++ "):
                    new_path = lines[i + 1][4:].strip()
                    if new_path.startswith("b/"):
                        new_path = new_path[2:]
                    if new_path == "/dev/null":
                        new_path = ""

                    # 确定变更类型
                    change_type = "modified"
                    if not old_path and new_path:
                        change_type = "added"
                    elif old_path and not new_path:
                        change_type = "deleted"
                    elif old_path != new_path:
                        change_type = "renamed"

                    current_file = FileDiff(
                        old_path=old_path,
                        new_path=new_path,
                        change_type=change_type,
                    )
                    i += 2
                    continue

            # 解析差异块头
            if line.startswith("@@") and current_file is not None:
                if current_hunk:
                    current_file.hunks.append(current_hunk)

                hunk_info = self._parse_hunk_header(line)
                current_hunk = DiffHunk(
                    old_start=hunk_info[0],
                    old_count=hunk_info[1],
                    new_start=hunk_info[2],
                    new_count=hunk_info[3],
                    header=line,
                )
                i += 1
                continue

            # 统计行数和收集差异内容
            if current_hunk is not None:
                current_hunk.lines.append(line)
                if line.startswith("+") and not line.startswith("+++"):
                    current_file.additions += 1
                elif line.startswith("-") and not line.startswith("---"):
                    current_file.deletions += 1

            i += 1

        # 添加最后一个hunk和文件
        if current_hunk and current_file:
            current_file.hunks.append(current_hunk)
        if current_file:
            file_diffs.append(current_file)

        return file_diffs

    def _parse_hunk_header(self, header: str) -> Tuple[int, int, int, int]:
        """解析差异块头信息"""
        match = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", header)
        if match:
            old_start = int(match.group(1))
            old_count = int(match.group(2)) if match.group(2) else 1
            new_start = int(match.group(3))
            new_count = int(match.group(4)) if match.group(4) else 1
            return old_start, old_count, new_start, new_count
        return 0, 0, 0, 0

    def get_changed_files(
        self,
        target: str = "HEAD",
        source: Optional[str] = None,
        staged: bool = False,
    ) -> List[Dict[str, str]]:
        """获取变更文件列表"""
        args = ["diff", "--name-status"]

        if staged:
            args.append("--staged")
        elif source:
            args.extend([source, target])
        else:
            args.append(target)

        output = self._run_git(args)
        files = []

        for line in output.strip().split("\n"):
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                status = parts[0]
                file_path = parts[-1]
                files.append({
                    "status": status,
                    "path": file_path,
                })

        return files

    def get_file_content(self, file_path: str, ref: str = "HEAD") -> str:
        """获取指定版本的文件内容"""
        try:
            return self._run_git(["show", f"{ref}:{file_path}"])
        except RuntimeError:
            return ""

    def get_commit_info(self, ref: str = "HEAD") -> Dict[str, str]:
        """获取提交信息"""
        output = self._run_git([
            "log", "-1", "--format=%H|%an|%ae|%ad|%s", ref
        ])
        parts = output.strip().split("|", 4)
        if len(parts) >= 5:
            return {
                "hash": parts[0],
                "author": parts[1],
                "email": parts[2],
                "date": parts[3],
                "message": parts[4],
            }
        return {}


class ReviewEngine:
    """审查引擎"""

    def __init__(self, analyzer: GitDiffAnalyzer, rules_engine: Any):
        self.analyzer = analyzer
        self.rules_engine = rules_engine

    def review(
        self,
        target: str = "HEAD",
        source: Optional[str] = None,
        staged: bool = False,
        unstaged: bool = False,
    ) -> ReviewReport:
        """
        执行代码审查

        Args:
            target: 目标commit/branch
            source: 源commit/branch
            staged: 是否只审查暂存区
            unstaged: 是否只审查工作区

        Returns:
            审查报告
        """
        import time
        start_time = time.time()

        # 获取差异
        diff_text = self.analyzer.get_diff(
            target=target,
            source=source,
            staged=staged,
            unstaged=unstaged,
        )

        # 解析差异
        file_diffs = self.analyzer.parse_diff(diff_text)

        # 初始化报告
        report = ReviewReport(
            total_files=len(file_diffs),
            total_additions=sum(f.additions for f in file_diffs),
            total_deletions=sum(f.deletions for f in file_diffs),
        )

        # 对每个文件执行规则检查
        for file_diff in file_diffs:
            issues = self.rules_engine.check_file(file_diff)
            report.issues.extend(issues)

        # 生成摘要
        report.summary = self._generate_summary(report, file_diffs)
        report.duration_ms = (time.time() - start_time) * 1000

        return report

    def _generate_summary(
        self,
        report: ReviewReport,
        file_diffs: List[FileDiff],
    ) -> Dict[str, Any]:
        """生成审查摘要"""
        category_counts: Dict[str, int] = {}
        severity_counts: Dict[str, int] = {}

        for issue in report.issues:
            category_counts[issue.category] = category_counts.get(issue.category, 0) + 1
            severity_counts[issue.severity] = severity_counts.get(issue.severity, 0) + 1

        # 计算变更统计
        file_types: Dict[str, int] = {}
        for fd in file_diffs:
            ext = Path(fd.new_path or fd.old_path).suffix or "no_extension"
            file_types[ext] = file_types.get(ext, 0) + 1

        return {
            "category_breakdown": category_counts,
            "severity_breakdown": severity_counts,
            "file_type_breakdown": file_types,
            "total_issues": len(report.issues),
            "issue_density": len(report.issues) / max(report.total_additions, 1),
        }
