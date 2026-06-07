"""
GitDiffSentinel - Intelligent Git Diff Review & Code Quality Guardian Engine
轻量级智能Git差异审查与代码质量守护引擎

版本: 1.0.0
作者: GitDiffSentinel Team
许可证: MIT
"""

__version__ = "1.0.0"
__author__ = "GitDiffSentinel Team"
__license__ = "MIT"

from .core import GitDiffAnalyzer, ReviewEngine
from .rules import RuleEngine, SecurityRule, StyleRule, PerformanceRule
from .reporters import ConsoleReporter, JSONReporter, HTMLReporter

__all__ = [
    "GitDiffAnalyzer",
    "ReviewEngine",
    "RuleEngine",
    "SecurityRule",
    "StyleRule",
    "PerformanceRule",
    "ConsoleReporter",
    "JSONReporter",
    "HTMLReporter",
]
