"""
GitDiffSentinel - Intelligent Git Diff Review & Code Quality Guardian Engine
轻量级智能Git差异审查与代码质量守护引擎
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="gitdiffsentinel",
    version="1.0.0",
    author="GitDiffSentinel Team",
    author_email="team@gitdiffsentinel.dev",
    description="Intelligent Git Diff Review & Code Quality Guardian Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/GitDiffSentinel",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "rich>=13.0.0",
        "pyyaml>=6.0",
        "requests>=2.28.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "gitdiffsentinel=gitdiffsentinel.cli:main",
            "gds=gitdiffsentinel.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
