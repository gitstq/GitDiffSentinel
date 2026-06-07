<div align="center">

# 🔍 GitDiffSentinel

**Intelligent Git Diff Review & Code Quality Guardian Engine**

*轻量级智能Git差异审查与代码质量守护引擎*

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange)](https://github.com/gitstq/GitDiffSentinel/releases)

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🎉 Introduction

**GitDiffSentinel** is an intelligent, lightweight Git diff review and code quality guardian engine designed for modern development workflows. It automatically analyzes Git diff outputs, detects potential security vulnerabilities, code style issues, performance bottlenecks, and common bugs — all without requiring access to your entire codebase.

### 💡 Why GitDiffSentinel?

In today's fast-paced development environment, code reviews are critical but time-consuming. GitDiffSentinel bridges the gap by providing **instant, automated pre-review analysis** that catches issues before human reviewers even open the PR. It's like having a senior engineer watching every line you change.

### ✨ Key Differentiators

- 🚀 **Zero Configuration** — Works out of the box with sensible defaults
- 🔒 **Security-First** — 5 dedicated security rules for secret detection, SQL injection, XSS, and more
- 🎨 **Beautiful Terminal UI** — Rich, colored output with intuitive severity indicators
- 📊 **Multiple Report Formats** — Console, JSON, and HTML reports for CI/CD integration
- ⚡ **Blazing Fast** — Analyzes diffs in milliseconds, not minutes
- 🔧 **Extensible** — Easy to add custom rules for your team's specific needs

---

## ✨ Core Features

| Category | Rules | Description |
|----------|-------|-------------|
| 🔒 **Security** | 5 rules | Secret leak, SQL injection, XSS, insecure deserialization, hardcoded IP |
| 🎨 **Style** | 3 rules | Line length, trailing whitespace, TODO/FIXME markers |
| ⚡ **Performance** | 2 rules | Inefficient loops, N+1 query detection |
| 🐛 **Bug Prevention** | 3 rules | Bare except, mutable default args, None comparison |

### 🎯 Smart Detection Capabilities

- **Secret Leak Detection**: API keys, tokens, passwords, AWS credentials, GitHub PATs
- **SQL Injection**: String concatenation in SQL queries, dynamic query building
- **XSS Prevention**: innerHTML, document.write, eval usage detection
- **Code Quality**: Line length limits, trailing whitespace, unresolved TODOs
- **Python-Specific**: Mutable default arguments, bare except clauses, None comparisons

---

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- Git repository

### Installation

```bash
# Install from PyPI (coming soon)
pip install gitdiffsentinel

# Or install from source
git clone https://github.com/gitstq/GitDiffSentinel.git
cd GitDiffSentinel
pip install -e .
```

### Basic Usage

```bash
# Review staged changes
gitdiffsentinel --staged

# Review unstaged changes
gitdiffsentinel --unstaged

# Review specific commit
gitdiffsentinel HEAD~1

# Compare two branches
gitdiffsentinel main feature-branch

# Generate HTML report
gitdiffsentinel --staged --format html -o report.html

# Generate JSON report for CI/CD
gitdiffsentinel --staged --format json -o report.json

# Only show critical and high severity issues
gitdiffsentinel --staged --severity high

# Only show security issues
gitdiffsentinel --staged --category security
```

### Alias (Recommended)

```bash
# Add to your .bashrc or .zshrc
alias gds='gitdiffsentinel'

# Now use it anywhere
gds --staged
gds --unstaged --severity high
```

---

## 📖 Detailed Usage Guide

### Command Line Options

```
usage: gitdiffsentinel [-h] [-s] [-u] [-f {console,json,html}] [-o OUTPUT]
                       [--severity {critical,high,medium,low,info}]
                       [--category {security,style,performance,bug,best_practice}]
                       [--repo REPO] [--list-rules] [--disable-rule DISABLE_RULE]
                       [--enable-rule ENABLE_RULE] [--max-line-length MAX_LINE_LENGTH]
                       [-v] [--fail-on {critical,high,medium,low,info,none}]
                       [target] [source]

positional arguments:
  target                Target commit/branch (default: HEAD)
  source                Source commit/branch (comparison mode)

options:
  -h, --help            Show this help message
  -s, --staged          Review staged changes
  -u, --unstaged        Review unstaged changes
  -f, --format          Output format: console, json, html (default: console)
  -o, --output          Output file path
  --severity            Minimum severity filter
  --category            Filter by category
  --repo                Git repository path (default: current directory)
  --list-rules          List all available rules
  --disable-rule        Disable specific rule
  --enable-rule         Enable specific rule
  --max-line-length     Maximum line length limit (default: 120)
  -v, --version         Show version
  --fail-on             Exit with error code on issues (default: high)
```

### Git Hook Integration

Create `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# GitDiffSentinel pre-commit hook

gitdiffsentinel --staged --fail-on high

if [ $? -ne 0 ]; then
    echo "❌ Code quality checks failed. Please fix the issues before committing."
    exit 1
fi
```

Make it executable:
```bash
chmod +x .git/hooks/pre-commit
```

### CI/CD Integration

**GitHub Actions:**

```yaml
name: Code Quality Check
on: [push, pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install gitdiffsentinel
      - run: gitdiffsentinel --staged --format json -o report.json
      - uses: actions/upload-artifact@v4
        with:
          name: review-report
          path: report.json
```

---

## 💡 Design Philosophy

### Why We Built This

Existing code review tools often require full codebase access, complex configuration, or expensive SaaS subscriptions. GitDiffSentinel takes a different approach:

1. **Diff-Only Analysis** — We only analyze what changed, making it incredibly fast
2. **Local-First** — Your code never leaves your machine
3. **Developer Experience** — Beautiful, actionable output that developers actually want to read
4. **Zero Config** — Sensible defaults that work for 90% of projects

### Technology Choices

- **Python 3.8+**: Maximum compatibility across platforms
- **Rich**: Best-in-class terminal formatting
- **PyYAML**: Flexible configuration support
- **Git CLI**: Native Git integration without dependencies

---

## 📦 Packaging & Deployment

### From Source

```bash
git clone https://github.com/gitstq/GitDiffSentinel.git
cd GitDiffSentinel
pip install -e .
```

### Development Setup

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

---

## 🤝 Contributing

We welcome contributions! Please follow these guidelines:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes (`git commit -m 'feat: add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test changes
- `chore:` Maintenance tasks

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 项目介绍

**GitDiffSentinel** 是一款智能、轻量级的Git差异审查与代码质量守护引擎，专为现代开发工作流设计。它能够自动分析Git diff输出，检测潜在的安全漏洞、代码风格问题、性能瓶颈和常见Bug——且无需访问您的完整代码库。

### 💡 为什么选择GitDiffSentinel？

在当今快节奏的开发环境中，代码审查至关重要但耗时费力。GitDiffSentinel 通过提供**即时、自动化的预审查分析**来弥合这一差距，在人工审查员打开PR之前就捕获问题。就像有一位资深工程师在关注您修改的每一行代码。

### ✨ 核心差异化亮点

- 🚀 **零配置** — 开箱即用，预设合理默认值
- 🔒 **安全优先** — 5条专用安全规则，检测密钥泄露、SQL注入、XSS等
- 🎨 **精美终端UI** — 丰富的彩色输出，直观的安全级别指示器
- 📊 **多格式报告** — 控制台、JSON、HTML报告，支持CI/CD集成
- ⚡ **极速分析** — 毫秒级分析差异，而非分钟级
- 🔧 **可扩展** — 轻松添加自定义规则满足团队特定需求

---

## ✨ 核心特性

| 类别 | 规则数量 | 说明 |
|------|---------|------|
| 🔒 **安全** | 5条 | 密钥泄露、SQL注入、XSS、不安全反序列化、硬编码IP |
| 🎨 **风格** | 3条 | 行长度、行尾空格、TODO/FIXME标记 |
| ⚡ **性能** | 2条 | 低效循环、N+1查询检测 |
| 🐛 **Bug预防** | 3条 | 裸except、可变默认参数、None比较 |

### 🎯 智能检测能力

- **密钥泄露检测**: API密钥、Token、密码、AWS凭证、GitHub PAT
- **SQL注入**: SQL查询中的字符串拼接、动态查询构建
- **XSS防护**: innerHTML、document.write、eval使用检测
- **代码质量**: 行长度限制、行尾空格、未解决的TODO
- **Python专用**: 可变默认参数、裸except、None比较

---

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- Git 仓库

### 安装

```bash
# 从PyPI安装 (即将发布)
pip install gitdiffsentinel

# 或从源码安装
git clone https://github.com/gitstq/GitDiffSentinel.git
cd GitDiffSentinel
pip install -e .
```

### 基础用法

```bash
# 审查暂存区变更
gitdiffsentinel --staged

# 审查工作区未暂存变更
gitdiffsentinel --unstaged

# 审查指定commit
gitdiffsentinel HEAD~1

# 对比两个分支
gitdiffsentinel main feature-branch

# 生成HTML报告
gitdiffsentinel --staged --format html -o report.html

# 生成JSON报告用于CI/CD
gitdiffsentinel --staged --format json -o report.json

# 只显示critical和high级别问题
gitdiffsentinel --staged --severity high

# 只显示安全问题
gitdiffsentinel --staged --category security
```

### 别名设置 (推荐)

```bash
# 添加到 .bashrc 或 .zshrc
alias gds='gitdiffsentinel'

# 现在可以在任何地方使用
gds --staged
gds --unstaged --severity high
```

---

## 📖 详细使用指南

### 命令行选项

```
用法: gitdiffsentinel [-h] [-s] [-u] [-f {console,json,html}] [-o OUTPUT]
                      [--severity {critical,high,medium,low,info}]
                      [--category {security,style,performance,bug,best_practice}]
                      [--repo REPO] [--list-rules] [--disable-rule DISABLE_RULE]
                      [--enable-rule ENABLE_RULE] [--max-line-length MAX_LINE_LENGTH]
                      [-v] [--fail-on {critical,high,medium,low,info,none}]
                      [target] [source]

位置参数:
  target                目标commit/branch (默认: HEAD)
  source                源commit/branch (对比模式)

选项:
  -h, --help            显示帮助信息
  -s, --staged          审查暂存区变更
  -u, --unstaged        审查工作区未暂存变更
  -f, --format          输出格式: console, json, html (默认: console)
  -o, --output          输出文件路径
  --severity            最小严重级别过滤
  --category            按类别过滤
  --repo                Git仓库路径 (默认: 当前目录)
  --list-rules          列出所有可用规则
  --disable-rule        禁用指定规则
  --enable-rule         启用指定规则
  --max-line-length     最大行长度限制 (默认: 120)
  -v, --version         显示版本
  --fail-on             发现问题时返回错误码 (默认: high)
```

### Git Hook集成

创建 `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# GitDiffSentinel pre-commit hook

gitdiffsentinel --staged --fail-on high

if [ $? -ne 0 ]; then
    echo "❌ 代码质量检查未通过。请在提交前修复问题。"
    exit 1
fi
```

设置可执行权限:
```bash
chmod +x .git/hooks/pre-commit
```

### CI/CD集成

**GitHub Actions:**

```yaml
name: 代码质量检查
on: [push, pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install gitdiffsentinel
      - run: gitdiffsentinel --staged --format json -o report.json
      - uses: actions/upload-artifact@v4
        with:
          name: review-report
          path: report.json
```

---

## 💡 设计思路

### 为什么构建这个工具

现有的代码审查工具通常需要完整代码库访问权限、复杂配置或昂贵的SaaS订阅。GitDiffSentinel采用了不同的方法：

1. **仅分析差异** — 我们只分析变更内容，速度极快
2. **本地优先** — 您的代码永远不会离开您的机器
3. **开发者体验** — 美观、可操作的输出，开发者真正愿意阅读
4. **零配置** — 适用于90%项目的合理默认值

### 技术选型

- **Python 3.8+**: 跨平台最大兼容性
- **Rich**: 业界领先的终端格式化库
- **PyYAML**: 灵活的配置支持
- **Git CLI**: 原生Git集成，无额外依赖

---

## 📦 打包与部署

### 从源码安装

```bash
git clone https://github.com/gitstq/GitDiffSentinel.git
cd GitDiffSentinel
pip install -e .
```

### 开发环境

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

---

## 🤝 贡献指南

欢迎贡献！请遵循以下规范：

1. **Fork** 仓库
2. **创建** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 变更 (`git commit -m 'feat: add amazing feature'`)
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **提交** Pull Request

### 提交规范

我们遵循 [Conventional Commits](https://www.conventionalcommits.org/)：

- `feat:` 新功能
- `fix:` Bug修复
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试变更
- `chore:` 维护任务

---

## 📄 开源协议

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 專案介紹

**GitDiffSentinel** 是一款智慧、輕量級的Git差異審查與程式碼品質守護引擎，專為現代開發工作流程設計。它能夠自動分析Git diff輸出，偵測潛在的安全漏洞、程式碼風格問題、效能瓶頸和常見Bug——且無需存取您的完整程式碼庫。

### 💡 為什麼選擇GitDiffSentinel？

在當今快節奏的開發環境中，程式碼審查至關重要但耗時費力。GitDiffSentinel 透過提供**即時、自動化的預審查分析**來彌補這一差距，在人工審查員開啟PR之前就捕獲問題。就像有一位資深工程師在關注您修改的每一行程式碼。

### ✨ 核心差異化亮點

- 🚀 **零配置** — 開箱即用，預設合理預設值
- 🔒 **安全優先** — 5條專用安全規則，偵測金鑰洩露、SQL注入、XSS等
- 🎨 **精美終端UI** — 豐富的彩色輸出，直觀的安全級別指示器
- 📊 **多格式報告** — 控制台、JSON、HTML報告，支援CI/CD整合
- ⚡ **極速分析** — 毫秒級分析差異，而非分鐘級
- 🔧 **可擴展** — 輕鬆新增自訂規則滿足團隊特定需求

---

## ✨ 核心特性

| 類別 | 規則數量 | 說明 |
|------|---------|------|
| 🔒 **安全** | 5條 | 金鑰洩露、SQL注入、XSS、不安全反序列化、硬編碼IP |
| 🎨 **風格** | 3條 | 行長度、行尾空格、TODO/FIXME標記 |
| ⚡ **效能** | 2條 | 低效迴圈、N+1查詢偵測 |
| 🐛 **Bug預防** | 3條 | 裸except、可變預設參數、None比較 |

### 🎯 智慧偵測能力

- **金鑰洩露偵測**: API金鑰、Token、密碼、AWS憑證、GitHub PAT
- **SQL注入**: SQL查詢中的字串拼接、動態查詢建構
- **XSS防護**: innerHTML、document.write、eval使用偵測
- **程式碼品質**: 行長度限制、行尾空格、未解決的TODO
- **Python專用**: 可變預設參數、裸except、None比較

---

## 🚀 快速開始

### 環境要求

- Python 3.8 或更高版本
- Git 倉庫

### 安裝

```bash
# 從PyPI安裝 (即將發布)
pip install gitdiffsentinel

# 或從原始碼安裝
git clone https://github.com/gitstq/GitDiffSentinel.git
cd GitDiffSentinel
pip install -e .
```

### 基礎用法

```bash
# 審查暫存區變更
gitdiffsentinel --staged

# 審查工作區未暫存變更
gitdiffsentinel --unstaged

# 審查指定commit
gitdiffsentinel HEAD~1

# 對比兩個分支
gitdiffsentinel main feature-branch

# 生成HTML報告
gitdiffsentinel --staged --format html -o report.html

# 生成JSON報告用於CI/CD
gitdiffsentinel --staged --format json -o report.json

# 只顯示critical和high級別問題
gitdiffsentinel --staged --severity high

# 只顯示安全問題
gitdiffsentinel --staged --category security
```

### 別名設定 (推薦)

```bash
# 添加到 .bashrc 或 .zshrc
alias gds='gitdiffsentinel'

# 現在可以在任何地方使用
gds --staged
gds --unstaged --severity high
```

---

## 📖 詳細使用指南

### 命令列選項

```
用法: gitdiffsentinel [-h] [-s] [-u] [-f {console,json,html}] [-o OUTPUT]
                      [--severity {critical,high,medium,low,info}]
                      [--category {security,style,performance,bug,best_practice}]
                      [--repo REPO] [--list-rules] [--disable-rule DISABLE_RULE]
                      [--enable-rule ENABLE_RULE] [--max-line-length MAX_LINE_LENGTH]
                      [-v] [--fail-on {critical,high,medium,low,info,none}]
                      [target] [source]

位置參數:
  target                目標commit/branch (預設: HEAD)
  source                源commit/branch (對比模式)

選項:
  -h, --help            顯示說明資訊
  -s, --staged          審查暫存區變更
  -u, --unstaged        審查工作區未暫存變更
  -f, --format          輸出格式: console, json, html (預設: console)
  -o, --output          輸出檔案路徑
  --severity            最小嚴重級別過濾
  --category            按類別過濾
  --repo                Git倉庫路徑 (預設: 目前目錄)
  --list-rules          列出所有可用規則
  --disable-rule        停用指定規則
  --enable-rule         啟用指定規則
  --max-line-length     最大行長度限制 (預設: 120)
  -v, --version         顯示版本
  --fail-on             發現問題時返回錯誤碼 (預設: high)
```

### Git Hook整合

建立 `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# GitDiffSentinel pre-commit hook

gitdiffsentinel --staged --fail-on high

if [ $? -ne 0 ]; then
    echo "❌ 程式碼品質檢查未通過。請在提交前修復問題。"
    exit 1
fi
```

設定可執行權限:
```bash
chmod +x .git/hooks/pre-commit
```

### CI/CD整合

**GitHub Actions:**

```yaml
name: 程式碼品質檢查
on: [push, pull_request]

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install gitdiffsentinel
      - run: gitdiffsentinel --staged --format json -o report.json
      - uses: actions/upload-artifact@v4
        with:
          name: review-report
          path: report.json
```

---

## 💡 設計思路

### 為什麼建構這個工具

現有的程式碼審查工具通常需要完整程式碼庫存取權限、複雜配置或昂貴的SaaS訂閱。GitDiffSentinel採用了不同的方法：

1. **僅分析差異** — 我們只分析變更內容，速度極快
2. **本地優先** — 您的程式碼永遠不會離開您的機器
3. **開發者體驗** — 美觀、可操作的輸出，開發者真正願意閱讀
4. **零配置** — 適用於90%專案的合理預設值

### 技術選型

- **Python 3.8+**: 跨平台最大相容性
- **Rich**: 業界領先的終端格式化函式庫
- **PyYAML**: 靈活的配置支援
- **Git CLI**: 原生Git整合，無額外依賴

---

## 📦 打包與部署

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/GitDiffSentinel.git
cd GitDiffSentinel
pip install -e .
```

### 開發環境

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

---

## 🤝 貢獻指南

歡迎貢獻！請遵循以下規範：

1. **Fork** 倉庫
2. **建立** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 變更 (`git commit -m 'feat: add amazing feature'`)
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **提交** Pull Request

### 提交規範

我們遵循 [Conventional Commits](https://www.conventionalcommits.org/)：

- `feat:` 新功能
- `fix:` Bug修復
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `test:` 測試變更
- `chore:` 維護任務

---

## 📄 開源協議

本專案採用 MIT 協議開源 - 詳見 [LICENSE](LICENSE) 文件。

---

<div align="center">

**Made with ❤️ by GitDiffSentinel Team**

[⭐ Star us on GitHub](https://github.com/gitstq/GitDiffSentinel) | [🐛 Report Issue](https://github.com/gitstq/GitDiffSentinel/issues)

</div>
