"""
GitDiffSentinel Rules Tests
规则引擎测试
"""

import pytest
from gitdiffsentinel.core import FileDiff, DiffHunk
from gitdiffsentinel.rules import (
    RuleEngine,
    SecretLeakRule,
    SQLInjectionRule,
    XSSRule,
    LineLengthRule,
    TODOFixmeRule,
    BareExceptRule,
    MutableDefaultArgRule,
)


class TestSecretLeakRule:
    """测试密钥泄露规则"""

    def test_detect_api_key(self):
        """测试API Key检测"""
        rule = SecretLeakRule()
        diff = FileDiff(
            old_path="",
            new_path="config.py",
            change_type="added",
            hunks=[
                DiffHunk(
                    old_start=0,
                    old_count=0,
                    new_start=1,
                    new_count=1,
                    lines=['+API_KEY = "sk-abcdefghijklmnopqrstuvwxyz123456"'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) >= 1
        assert issues[0].severity == "critical"

    def test_detect_github_token(self):
        """测试GitHub Token检测"""
        rule = SecretLeakRule()
        diff = FileDiff(
            old_path="",
            new_path=".env",
            change_type="added",
            hunks=[
                DiffHunk(
                    old_start=0,
                    old_count=0,
                    new_start=1,
                    new_count=1,
                    lines=['+GITHUB_TOKEN=ghp_abcdefghijklmnopqrstuvwxyz123456789012345678901234'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) >= 1

    def test_no_false_positive(self):
        """测试无误报"""
        rule = SecretLeakRule()
        diff = FileDiff(
            old_path="",
            new_path="readme.md",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+This is a normal documentation file'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) == 0


class TestSQLInjectionRule:
    """测试SQL注入规则"""

    def test_detect_string_concatenation(self):
        """测试字符串拼接检测"""
        rule = SQLInjectionRule()
        diff = FileDiff(
            old_path="",
            new_path="database.py",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+cursor.execute("SELECT * FROM users WHERE id = %s" % user_id)'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) >= 1


class TestXSSRule:
    """测试XSS规则"""

    def test_detect_innerhtml(self):
        """测试innerHTML检测"""
        rule = XSSRule()
        diff = FileDiff(
            old_path="",
            new_path="app.js",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+element.innerHTML = userInput'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) >= 1


class TestLineLengthRule:
    """测试行长度规则"""

    def test_detect_long_line(self):
        """测试长行检测"""
        rule = LineLengthRule(max_length=20)
        diff = FileDiff(
            old_path="",
            new_path="code.py",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+this_is_a_very_long_line_that_exceeds_the_maximum_length_limit'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) == 1
        assert issues[0].severity == "low"

    def test_normal_line(self):
        """测试正常行"""
        rule = LineLengthRule(max_length=120)
        diff = FileDiff(
            old_path="",
            new_path="code.py",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+print("hello")'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) == 0


class TestTODOFixmeRule:
    """测试TODO/FIXME规则"""

    def test_detect_todo(self):
        """测试TODO检测"""
        rule = TODOFixmeRule()
        diff = FileDiff(
            old_path="",
            new_path="main.py",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+# TODO: Refactor this function later'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) == 1
        assert "TODO" in issues[0].message


class TestBareExceptRule:
    """测试裸异常规则"""

    def test_detect_bare_except(self):
        """测试裸except检测"""
        rule = BareExceptRule()
        diff = FileDiff(
            old_path="",
            new_path="handler.py",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+    except:'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) == 1
        assert issues[0].severity == "medium"


class TestMutableDefaultArgRule:
    """测试可变默认参数规则"""

    def test_detect_mutable_default(self):
        """测试可变默认参数检测"""
        rule = MutableDefaultArgRule()
        diff = FileDiff(
            old_path="",
            new_path="utils.py",
            change_type="modified",
            hunks=[
                DiffHunk(
                    old_start=1,
                    old_count=1,
                    new_start=1,
                    new_count=1,
                    lines=['+def process(items=[]):'],
                )
            ],
        )
        issues = rule.check(diff)
        assert len(issues) == 1
        assert issues[0].severity == "high"


class TestRuleEngine:
    """测试规则引擎"""

    def test_default_rules_loaded(self):
        """测试默认规则加载"""
        engine = RuleEngine()
        assert len(engine.rules) > 0

    def test_enable_disable_rule(self):
        """测试启用禁用规则"""
        engine = RuleEngine()
        engine.disable_rule("SEC-001")

        for rule in engine.rules:
            if rule.rule_id == "SEC-001":
                assert not rule.config.enabled

        engine.enable_rule("SEC-001")
        for rule in engine.rules:
            if rule.rule_id == "SEC-001":
                assert rule.config.enabled

    def test_check_file_with_no_issues(self):
        """测试无问题文件检查"""
        engine = RuleEngine()
        diff = FileDiff(
            old_path="",
            new_path="readme.md",
            change_type="added",
            hunks=[
                DiffHunk(
                    old_start=0,
                    old_count=0,
                    new_start=1,
                    new_count=1,
                    lines=['+# Project README'],
                )
            ],
        )
        issues = engine.check_file(diff)
        assert len(issues) == 0

    def test_get_rules_summary(self):
        """测试规则摘要"""
        engine = RuleEngine()
        summary = engine.get_rules_summary()
        assert len(summary) == len(engine.rules)
        assert all("id" in s for s in summary)
        assert all("name" in s for s in summary)
