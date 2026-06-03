# 贡献指南 / Contributing Guide

感谢你对 LLMClean-CLI 的关注！欢迎贡献代码、报告问题或提出建议。
Thank you for your interest in LLMClean-CLI! Contributions, issues, and suggestions are welcome.

## 开发环境设置 / Development Setup

### 前置要求 / Prerequisites

- Python 3.10 或更高版本 / Python 3.10 or higher
- Git

### 克隆仓库 / Clone Repository

```bash
git clone https://github.com/llmclean/llmclean-cli.git
cd llmclean-cli
```

### 安装开发模式 / Install in Development Mode

```bash
pip install -e .
```

## 开发规范 / Development Standards

### 代码风格 / Code Style

- 遵循 PEP 8 规范 / Follow PEP 8 standards
- 使用类型注解 / Use type annotations
- 文档字符串使用中英双语 / Docstrings in both Chinese and English
- 每个模块必须有完整的 `__all__` 导出 / Each module must have complete `__all__` exports

### 提交规范 / Commit Convention

使用 Conventional Commits 格式 / Use Conventional Commits format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

类型 / Types:
- `feat`: 新功能 / New feature
- `fix`: 修复 / Bug fix
- `docs`: 文档 / Documentation
- `style`: 格式 / Style
- `refactor`: 重构 / Refactor
- `test`: 测试 / Test
- `chore`: 杂项 / Chore

### 测试 / Testing

运行所有测试 / Run all tests:

```bash
make test
```

运行特定模块测试 / Run specific module tests:

```bash
python -m pytest llmclean/tests/test_cleaner.py -v
python -m pytest llmclean/tests/test_extractor.py -v
python -m pytest llmclean/tests/test_formatter.py -v
python -m pytest llmclean/tests/test_scorer.py -v
```

## 提交 Pull Request / Submitting a Pull Request

1. Fork 本仓库 / Fork this repository
2. 创建特性分支 / Create a feature branch (`git checkout -b feature/amazing-feature`)
3. 提交更改 / Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 / Push to the branch (`git push origin feature/amazing-feature`)
5. 创建 Pull Request / Create a Pull Request

## 问题报告 / Issue Reporting

请使用 GitHub Issues 报告问题，包含以下信息：
Please use GitHub Issues to report problems, including:

- 问题描述 / Problem description
- 复现步骤 / Steps to reproduce
- 期望行为 / Expected behavior
- 实际行为 / Actual behavior
- 环境信息 / Environment info (Python version, OS, etc.)

## 许可证 / License

本项目采用 MIT 许可证。详见 LICENSE 文件。
This project is licensed under MIT License. See LICENSE file for details.
