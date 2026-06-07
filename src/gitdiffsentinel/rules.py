"""
GitDiffSentinel Rules Engine
规则引擎模块 - 内置安全、风格、性能审查规则
"""

import re
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any, Pattern
from dataclasses import dataclass

from .core import FileDiff, DiffHunk, ReviewIssue


@dataclass
class RuleConfig:
    """规则配置"""
    enabled: bool = True
    severity: str = "medium"
    ignore_patterns: List[str] = None
    custom_patterns: List[str] = None

    def __post_init__(self):
        if self.ignore_patterns is None:
            self.ignore_patterns = []
        if self.custom_patterns is None:
            self.custom_patterns = []


class BaseRule(ABC):
    """规则基类"""

    def __init__(self, rule_id: str, name: str, description: str, category: str):
        self.rule_id = rule_id
        self.name = name
        self.description = description
        self.category = category
        self.config = RuleConfig()

    @abstractmethod
    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        """检查文件差异，返回问题列表"""
        pass

    def is_enabled(self) -> bool:
        return self.config.enabled

    def _should_ignore(self, file_path: str) -> bool:
        """检查是否应该忽略该文件"""
        for pattern in self.config.ignore_patterns:
            if re.search(pattern, file_path):
                return True
        return False

    def _create_issue(
        self,
        message: str,
        file_path: str,
        line_number: int,
        severity: Optional[str] = None,
        suggestion: str = "",
        code_snippet: str = "",
    ) -> ReviewIssue:
        """创建审查问题"""
        return ReviewIssue(
            rule_id=self.rule_id,
            severity=severity or self.config.severity,
            category=self.category,
            message=message,
            file_path=file_path,
            line_number=line_number,
            suggestion=suggestion,
            code_snippet=code_snippet,
        )


class SecurityRule(BaseRule):
    """安全规则基类"""

    def __init__(self, rule_id: str, name: str, description: str):
        super().__init__(rule_id, name, description, "security")


class StyleRule(BaseRule):
    """风格规则基类"""

    def __init__(self, rule_id: str, name: str, description: str):
        super().__init__(rule_id, name, description, "style")


class PerformanceRule(BaseRule):
    """性能规则基类"""

    def __init__(self, rule_id: str, name: str, description: str):
        super().__init__(rule_id, name, description, "performance")


class BugRule(BaseRule):
    """Bug规则基类"""

    def __init__(self, rule_id: str, name: str, description: str):
        super().__init__(rule_id, name, description, "bug")


# ==================== 安全规则 ====================

class SecretLeakRule(SecurityRule):
    """密钥泄露检测规则"""

    PATTERNS: List[tuple] = [
        (r"(?i)(api[_-]?key|apikey)\s*[:=]\s*['\"][a-zA-Z0-9_\-]{16,}['\"]",
         "检测到可能的API Key泄露"),
        (r"(?i)(secret[_-]?key|secretkey)\s*[:=]\s*['\"][a-zA-Z0-9_\-]{16,}['\"]",
         "检测到可能的Secret Key泄露"),
        (r"(?i)(password|passwd|pwd)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]",
         "检测到可能的密码硬编码"),
        (r"(?i)(token|access[_-]?token)\s*[:=]\s*['\"][a-zA-Z0-9_\-]{20,}['\"]",
         "检测到可能的Access Token泄露"),
        (r"AKIA[0-9A-Z]{16}", "检测到AWS Access Key ID"),
        (r"ghp_[a-zA-Z0-9]{36}", "检测到GitHub Personal Access Token"),
        (r"sk-[a-zA-Z0-9]{48}", "检测到OpenAI API Key"),
        (r"xox[baprs]-[0-9]{10,13}-[0-9]{10,13}[a-zA-Z0-9-]*",
         "检测到Slack Token"),
    ]

    def __init__(self):
        super().__init__(
            "SEC-001",
            "Secret Leak Detection",
            "检测代码中可能的密钥、密码、Token等敏感信息泄露",
        )
        self.config.severity = "critical"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    for pattern, message in self.PATTERNS:
                        if re.search(pattern, line):
                            issues.append(self._create_issue(
                                message=message,
                                file_path=file_diff.new_path or file_diff.old_path,
                                line_number=line_num,
                                severity="critical",
                                suggestion="请将敏感信息移至环境变量或密钥管理服务中",
                                code_snippet=line[1:].strip(),
                            ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class SQLInjectionRule(SecurityRule):
    """SQL注入检测规则"""

    PATTERNS: List[tuple] = [
        (r"(?i)(execute|query|raw)\s*\(\s*['\"].*%s.*['\"]",
         "检测到可能的SQL注入风险 - 字符串拼接SQL"),
        (r"(?i)(SELECT|INSERT|UPDATE|DELETE).*(FROM|INTO|SET).*\+.*\+",
         "检测到可能的SQL注入风险 - 动态SQL拼接"),
        (r"(?i)cursor\.execute\s*\(\s*['\"].*\{.*\}.*['\"]",
         "检测到可能的SQL注入风险 - 格式化字符串SQL"),
    ]

    def __init__(self):
        super().__init__(
            "SEC-002",
            "SQL Injection Detection",
            "检测代码中可能的SQL注入漏洞",
        )
        self.config.severity = "high"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    for pattern, message in self.PATTERNS:
                        if re.search(pattern, line):
                            issues.append(self._create_issue(
                                message=message,
                                file_path=file_diff.new_path or file_diff.old_path,
                                line_number=line_num,
                                severity="high",
                                suggestion="使用参数化查询或ORM来防止SQL注入",
                                code_snippet=line[1:].strip(),
                            ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class XSSRule(SecurityRule):
    """XSS漏洞检测规则"""

    PATTERNS: List[tuple] = [
        (r"(?i)innerHTML\s*=", "检测到可能的XSS风险 - 直接使用innerHTML"),
        (r"(?i)document\.write\s*\(", "检测到可能的XSS风险 - 使用document.write"),
        (r"(?i)eval\s*\(", "检测到可能的XSS风险 - 使用eval"),
    ]

    def __init__(self):
        super().__init__(
            "SEC-003",
            "XSS Vulnerability Detection",
            "检测代码中可能的跨站脚本攻击漏洞",
        )
        self.config.severity = "high"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    for pattern, message in self.PATTERNS:
                        if re.search(pattern, line):
                            issues.append(self._create_issue(
                                message=message,
                                file_path=file_diff.new_path or file_diff.old_path,
                                line_number=line_num,
                                severity="high",
                                suggestion="使用textContent替代innerHTML，避免使用eval",
                                code_snippet=line[1:].strip(),
                            ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class InsecureDeserializationRule(SecurityRule):
    """不安全反序列化检测规则"""

    PATTERNS: List[tuple] = [
        (r"(?i)pickle\.loads?\s*\(", "检测到不安全的pickle反序列化"),
        (r"(?i)yaml\.load\s*\([^,)]*\)", "检测到不安全的YAML加载 - 使用yaml.safe_load替代"),
        (r"(?i)eval\s*\(", "检测到eval的使用，可能导致代码注入"),
        (r"(?i)exec\s*\(", "检测到exec的使用，可能导致代码注入"),
    ]

    def __init__(self):
        super().__init__(
            "SEC-004",
            "Insecure Deserialization Detection",
            "检测不安全的反序列化操作",
        )
        self.config.severity = "high"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    for pattern, message in self.PATTERNS:
                        if re.search(pattern, line):
                            issues.append(self._create_issue(
                                message=message,
                                file_path=file_diff.new_path or file_diff.old_path,
                                line_number=line_num,
                                severity="high",
                                suggestion="使用安全的替代方法，如yaml.safe_load、json.loads",
                                code_snippet=line[1:].strip(),
                            ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class HardcodedIPRule(SecurityRule):
    """硬编码IP地址检测规则"""

    IP_PATTERN = re.compile(
        r"(?<!\d)(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
        r"\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
        r"\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)"
        r"\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?!\d)"
    )

    def __init__(self):
        super().__init__(
            "SEC-005",
            "Hardcoded IP Detection",
            "检测代码中硬编码的IP地址",
        )
        self.config.severity = "medium"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    # 排除注释和本地地址
                    if content.strip().startswith(("#", "//", "/*", "*")):
                        line_num += 1 if not line.startswith("-") else 0
                        continue

                    match = self.IP_PATTERN.search(content)
                    if match:
                        ip = match.group()
                        if ip.startswith(("127.", "10.", "192.168.", "0.0.0.0")):
                            line_num += 1 if not line.startswith("-") else 0
                            continue
                        issues.append(self._create_issue(
                            message=f"检测到硬编码IP地址: {ip}",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="medium",
                            suggestion="将IP地址配置化，使用配置文件或环境变量",
                            code_snippet=content.strip(),
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


# ==================== 风格规则 ====================

class LineLengthRule(StyleRule):
    """行长度检查规则"""

    def __init__(self, max_length: int = 120):
        super().__init__(
            "STY-001",
            "Line Length Check",
            f"检查代码行长度是否超过{max_length}个字符",
        )
        self.max_length = max_length
        self.config.severity = "low"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    if len(content) > self.max_length:
                        issues.append(self._create_issue(
                            message=f"代码行长度超过{self.max_length}字符 ({len(content)}字符)",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="low",
                            suggestion="考虑换行或重构代码以提高可读性",
                            code_snippet=content[:80] + "..." if len(content) > 80 else content,
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class TrailingWhitespaceRule(StyleRule):
    """行尾空格检查规则"""

    def __init__(self):
        super().__init__(
            "STY-002",
            "Trailing Whitespace Check",
            "检查代码行尾是否有不必要的空格",
        )
        self.config.severity = "info"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    if content.rstrip() != content:
                        issues.append(self._create_issue(
                            message="行尾存在多余空格",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="info",
                            suggestion="删除行尾空格",
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class TODOFixmeRule(StyleRule):
    """TODO/FIXME标记检查规则"""

    PATTERN = re.compile(r"(?i)(TODO|FIXME|HACK|XXX|BUG)")

    def __init__(self):
        super().__init__(
            "STY-003",
            "TODO/FIXME Marker Check",
            "检查代码中是否有未解决的TODO/FIXME标记",
        )
        self.config.severity = "info"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    match = self.PATTERN.search(content)
                    if match:
                        issues.append(self._create_issue(
                            message=f"发现未解决的标记: {match.group()}",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="info",
                            suggestion="尽快解决或创建Issue跟踪此标记",
                            code_snippet=content.strip(),
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


# ==================== 性能规则 ====================

class InefficientLoopRule(PerformanceRule):
    """低效循环检测规则"""

    PATTERNS: List[tuple] = [
        (r"(?i)for\s+\w+\s+in\s+range\s*\(\s*len\s*\(",
         "检测到使用range(len())模式，建议使用enumerate()"),
        (r"(?i)\.append\s*\(\s*\)\s*\n.*for\s+",
         "检测到循环中使用list.append，考虑使用列表推导式"),
    ]

    def __init__(self):
        super().__init__(
            "PER-001",
            "Inefficient Loop Detection",
            "检测低效的循环模式",
        )
        self.config.severity = "medium"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    for pattern, message in self.PATTERNS:
                        if re.search(pattern, line):
                            issues.append(self._create_issue(
                                message=message,
                                file_path=file_diff.new_path or file_diff.old_path,
                                line_number=line_num,
                                severity="medium",
                                suggestion="使用更高效的Python惯用法",
                                code_snippet=line[1:].strip(),
                            ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class NPlusOneQueryRule(PerformanceRule):
    """N+1查询检测规则"""

    PATTERNS: List[tuple] = [
        (r"(?i)for\s+\w+\s+in\s+\w+.*:\s*\n.*\.(get|filter|all)\s*\(",
         "检测到可能的N+1查询问题"),
    ]

    def __init__(self):
        super().__init__(
            "PER-002",
            "N+1 Query Detection",
            "检测可能的N+1数据库查询问题",
        )
        self.config.severity = "medium"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    for pattern, message in self.PATTERNS:
                        if re.search(pattern, line):
                            issues.append(self._create_issue(
                                message=message,
                                file_path=file_diff.new_path or file_diff.old_path,
                                line_number=line_num,
                                severity="medium",
                                suggestion="使用select_related或prefetch_related优化查询",
                                code_snippet=line[1:].strip(),
                            ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


# ==================== Bug规则 ====================

class BareExceptRule(BugRule):
    """裸异常捕获检测规则"""

    def __init__(self):
        super().__init__(
            "BUG-001",
            "Bare Except Detection",
            "检测使用裸except语句，可能隐藏错误",
        )
        self.config.severity = "medium"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        pattern = re.compile(r"^\s*except\s*:")

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    if pattern.search(content):
                        issues.append(self._create_issue(
                            message="检测到裸except语句，会捕获所有异常包括KeyboardInterrupt",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="medium",
                            suggestion="使用except Exception: 或更具体的异常类型",
                            code_snippet=content.strip(),
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class MutableDefaultArgRule(BugRule):
    """可变默认参数检测规则"""

    def __init__(self):
        super().__init__(
            "BUG-002",
            "Mutable Default Argument Detection",
            "检测使用可变对象作为函数默认参数",
        )
        self.config.severity = "high"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        pattern = re.compile(r"def\s+\w+\s*\([^)]*=\s*(\[\s*\]|\{\s*\})")

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    match = pattern.search(content)
                    if match:
                        issues.append(self._create_issue(
                            message=f"检测到可变默认参数: {match.group(1)}",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="high",
                            suggestion="使用None作为默认值，在函数内部初始化",
                            code_snippet=content.strip(),
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


class ComparisonToNoneRule(BugRule):
    """None比较检测规则"""

    def __init__(self):
        super().__init__(
            "BUG-003",
            "Comparison to None Detection",
            "检测使用==或!=与None比较",
        )
        self.config.severity = "low"

    def check(self, file_diff: FileDiff) -> List[ReviewIssue]:
        issues = []
        if self._should_ignore(file_diff.new_path):
            return issues

        pattern = re.compile(r"==\s*None|!=\s*None|None\s*==|None\s*!=")

        for hunk in file_diff.hunks:
            line_num = hunk.new_start
            for line in hunk.lines:
                if line.startswith("+"):
                    content = line[1:]
                    if pattern.search(content):
                        issues.append(self._create_issue(
                            message="检测到使用==或!=与None比较",
                            file_path=file_diff.new_path or file_diff.old_path,
                            line_number=line_num,
                            severity="low",
                            suggestion="使用is或is not与None比较",
                            code_snippet=content.strip(),
                        ))
                if not line.startswith("-"):
                    line_num += 1

        return issues


# ==================== 规则引擎 ====================

class RuleEngine:
    """规则引擎"""

    def __init__(self):
        self.rules: List[BaseRule] = []
        self._register_default_rules()

    def _register_default_rules(self):
        """注册默认规则"""
        # 安全规则
        self.rules.append(SecretLeakRule())
        self.rules.append(SQLInjectionRule())
        self.rules.append(XSSRule())
        self.rules.append(InsecureDeserializationRule())
        self.rules.append(HardcodedIPRule())

        # 风格规则
        self.rules.append(LineLengthRule())
        self.rules.append(TrailingWhitespaceRule())
        self.rules.append(TODOFixmeRule())

        # 性能规则
        self.rules.append(InefficientLoopRule())
        self.rules.append(NPlusOneQueryRule())

        # Bug规则
        self.rules.append(BareExceptRule())
        self.rules.append(MutableDefaultArgRule())
        self.rules.append(ComparisonToNoneRule())

    def add_rule(self, rule: BaseRule):
        """添加自定义规则"""
        self.rules.append(rule)

    def remove_rule(self, rule_id: str):
        """移除规则"""
        self.rules = [r for r in self.rules if r.rule_id != rule_id]

    def enable_rule(self, rule_id: str):
        """启用规则"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                rule.config.enabled = True

    def disable_rule(self, rule_id: str):
        """禁用规则"""
        for rule in self.rules:
            if rule.rule_id == rule_id:
                rule.config.enabled = False

    def check_file(self, file_diff: FileDiff) -> List[ReviewIssue]:
        """对文件差异执行所有启用的规则检查"""
        issues = []
        for rule in self.rules:
            if rule.is_enabled():
                try:
                    rule_issues = rule.check(file_diff)
                    issues.extend(rule_issues)
                except Exception as e:
                    # 规则执行失败不应影响其他规则
                    continue
        return issues

    def get_rules_summary(self) -> List[Dict[str, Any]]:
        """获取规则摘要"""
        return [
            {
                "id": rule.rule_id,
                "name": rule.name,
                "category": rule.category,
                "severity": rule.config.severity,
                "enabled": rule.config.enabled,
            }
            for rule in self.rules
        ]
