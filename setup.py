#!/usr/bin/env python3
"""
LLMClean-CLI 安装配置 / LLMClean-CLI Setup Configuration
"""

from setuptools import setup, find_packages

setup(
    name="llmclean-cli",
    version="1.0.0",
    description="轻量级终端LLM输出智能清洗与结构化引擎",
    long_description=open("README.md", encoding="utf-8").read() if True else "",
    long_description_content_type="text/markdown",
    author="LLMClean Team",
    license="MIT",
    python_requires=">=3.10",
    packages=find_packages(include=["llmclean*"]),
    entry_points={
        "console_scripts": [
            "llmclean=llmclean.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Topic :: Text Processing",
        "Topic :: Utilities",
    ],
)
