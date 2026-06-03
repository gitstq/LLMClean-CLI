<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Version-v1.0.0-green.svg" alt="Version" />
  <img src="https://img.shields.io/badge/License-MIT-orange.svg" alt="License" />
  <img src="https://img.shields.io/badge/Dependencies-0-success.svg" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/Platform-OS%20Independent-lightgrey.svg" alt="Cross Platform" />
</p>

<p align="center">
  <a href="#简体中文">简体中文</a> |
  <a href="#繁體中文">繁體中文</a> |
  <a href="#english">English</a>
</p>

---

<a id="简体中文"></a>

# LLMClean-CLI

> 轻量级终端 LLM 输出智能清洗与结构化引擎

<p align="center">
  <b>零外部依赖 | 5 种清洗模式 | 6 种内容提取 | 多格式转换 | 三维质量评分</b>
</p>

---

## 🎉 项目介绍

### 项目定位

LLMClean-CLI 是一款专为 LLM（大语言模型）输出文本设计的命令行清洗与结构化工具。它能够智能识别并去除 LLM 输出中的思考标签、填充词、重复内容等冗余信息，同时支持结构化内容提取、格式转换和多维度质量评分。

### 核心价值

在日常使用 ChatGPT、Claude、DeepSeek 等 LLM 工具时，模型输出往往夹杂大量冗余内容——`<think...>` 思考过程标签、礼貌性填充短语、重复段落、未闭合的代码块等。LLMClean-CLI 正是为了解决这一痛点而生：**一条命令，让 LLM 输出变得干净、结构化、可直接使用**。

### 解决的痛点

- **思考标签残留**：许多推理模型（如 DeepSeek）会在输出中包含 `<think...</think` 标签，直接污染最终结果
- **填充词泛滥**："当然可以"、"让我来帮你分析"、"I'd be happy to help" 等短语大量出现，稀释有效信息密度
- **格式混乱**：代码块未闭合、Markdown 标题不规范、多余空行等问题影响阅读体验
- **内容重复**：LLM 有时会在输出中重复相同段落，造成篇幅膨胀
- **安全隐患**：输出中可能包含提示词注入、个人信息泄露等风险内容
- **结构化缺失**：难以从长文本中快速提取 JSON、代码块、URL 等关键结构化内容

### 差异化亮点

- **零外部依赖**：仅使用 Python 标准库，无需安装任何第三方包，即装即用
- **5 种清洗模式**：从轻量到激进，覆盖不同场景需求，还支持完全自定义
- **中英双语支持**：内置中英文填充词词典、安全过滤规则，原生适配双语场景
- **管道友好**：完美融入 Unix 管道生态，支持 stdin 输入和 JSON 格式输出
- **三维评分体系**：清洁度、结构化、可读性三维度量化评估，附带改进建议

### 灵感来源

在使用各种 LLM 产品和构建 LLM 应用的过程中，我们发现 LLM 输出的"噪音"问题普遍存在且令人困扰。市面上的工具大多侧重于提示词优化或模型微调，却鲜少有人关注**输出后处理**这一环节。LLMClean-CLI 希望填补这一空白，成为 LLM 输出流水线中不可或缺的"最后一公里"工具。

---

## ✨ 核心特性

### 🧹 清洗引擎

- **5 种清洗模式**：`light`（轻量）、`basic`（基础）、`deep`（深度）、`aggressive`（激进）、`custom`（自定义）
- **去除思考标签**：支持 `<think`、`<thinking`、`<reasoning`、`<cot` 等多种标签格式
- **去除填充词**：内置 50+ 中英文填充词和填充短语词典
- **去除重复内容**：智能检测并移除连续重复的行和段落
- **格式修复**：自动修复未闭合的代码块、标准化空白字符、归并多余空行
- **安全过滤**：检测提示词注入、系统提示词泄露、个人身份信息泄露等风险

### 🔍 提取引擎

- **JSON 提取**：支持代码块内和裸 JSON 格式，自动验证有效性
- **代码块提取**：识别 Markdown 代码块及行内代码，支持多语言检测
- **Markdown 结构提取**：提取标题、引用、粗体、链接等结构元素
- **URL 提取**：精准匹配 HTTP/HTTPS 链接
- **列表提取**：识别有序列表和无序列表
- **表格提取**：解析 Markdown 格式表格，提取表头和数据行

### 📐 格式化引擎

- **JSON 美化**：自动格式化 JSON，支持缩进控制
- **Markdown 标准化**：统一标题格式、列表符号、粗体斜体写法
- **多格式转换**：支持 JSON、Markdown、Plain、HTML 四种目标格式
- **代码语言检测**：自动识别 18 种编程语言并添加代码块语言标注

### 📊 评分引擎

- **清洁度评分**（权重 35%）：检测思考标签、填充词、空白冗余、重复内容、未闭合代码块
- **结构化评分**（权重 35%）：评估标题、列表、代码块、表格、段落等结构元素
- **可读性评分**（权重 30%）：分析句子长度、段落长度、标点使用、行长度一致性
- **改进建议**：根据各维度评分自动生成针对性优化建议

### 🖥️ CLI 工具

- **5 个子命令**：`clean`、`extract`、`format`、`score`、`pipe`
- **多种输入方式**：支持文件路径、字符串参数、stdin 管道输入
- **JSON 输出**：所有命令均支持 `--json` 参数输出结构化 JSON 结果
- **彩色终端输出**：自动检测终端能力，支持 `--no-color` 禁用
- **静默模式**：`clean` 命令支持 `-q` 参数，仅输出清洗后文本

---

## 🚀 快速开始

### 环境要求

- **Python** 3.10 或更高版本
- **操作系统**：Windows / macOS / Linux（跨平台）
- **外部依赖**：无（零依赖，仅使用标准库）

### 安装

```bash
# 从 PyPI 安装（推荐）
pip install llmclean-cli

# 从源码安装
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install .
```

### 启动

```bash
# 查看版本
llmclean -V

# 查看帮助
llmclean --help

# 清洗文件
llmclean clean input.txt

# 深度清洗并输出到文件
llmclean clean -m deep -o output.txt input.txt

# 从管道读取并清洗
cat raw_output.txt | llmclean clean --stdin

# 提取所有结构化内容
llmclean extract input.txt

# 格式化为 JSON
llmclean format -f json input.txt

# 质量评分
llmclean score input.txt

# 管道模式：清洗 + 评分一步到位
llmclean pipe input.txt
```

---

## 📖 详细使用指南

### clean -- 清洗命令

清洗 LLM 输出中的冗余内容，支持 5 种模式。

```bash
# 基础清洗（默认模式）
llmclean clean input.txt

# 轻量清洗：仅去除思考标签和多余空白
llmclean clean -m light input.txt

# 深度清洗：全面去重 + 格式修复 + 安全过滤
llmclean clean -m deep input.txt

# 激进清洗：最彻底，去除冗余标题、Emoji、截断过长段落
llmclean clean -m aggressive input.txt

# 静默模式：仅输出清洗后文本（适合管道处理）
llmclean clean -m basic -q input.txt

# 输出 JSON 格式结果
llmclean clean --json input.txt

# 从 stdin 读取
echo "LLM 原始输出..." | llmclean clean --stdin -m deep
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-m, --mode` | 清洗模式：light/basic/deep/aggressive/custom | `basic` |
| `--stdin` | 从标准输入读取 | - |
| `-o, --output` | 输出文件路径 | 标准输出 |
| `--json` | 以 JSON 格式输出 | - |
| `--no-color` | 禁用彩色输出 | - |
| `-q, --quiet` | 静默模式 | - |

### extract -- 提取命令

从 LLM 输出中提取结构化内容。

```bash
# 提取所有类型的结构化内容
llmclean extract input.txt

# 仅提取 JSON
llmclean extract -t json input.txt

# 仅提取代码块
llmclean extract -t code input.txt

# 仅提取 URL
llmclean extract -t url input.txt

# 提取表格
llmclean extract -t table input.txt

# JSON 格式输出提取结果
llmclean extract --json input.txt
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-t, --type` | 提取类型：json/code/markdown/url/list/table/all | `all` |
| `--stdin` | 从标准输入读取 | - |
| `-o, --output` | 输出文件路径 | 标准输出 |
| `--json` | 以 JSON 格式输出 | - |
| `--no-color` | 禁用彩色输出 | - |

### format -- 格式化命令

转换输出格式，支持 JSON/Markdown/Plain/HTML。

```bash
# 转换为 JSON 格式
llmclean format -f json input.txt

# 转换为 HTML 格式
llmclean format -f html input.txt

# 转换为纯文本
llmclean format -f plain input.txt

# 美化 JSON
llmclean format --beautify-json input.txt

# 标准化 Markdown
llmclean format --std-md input.txt
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-f, --format` | 目标格式：json/markdown/plain/html | `markdown` |
| `--beautify-json` | 美化 JSON 输出 | - |
| `--std-md` | 标准化 Markdown | - |
| `--stdin` | 从标准输入读取 | - |
| `-o, --output` | 输出文件路径 | 标准输出 |
| `--no-color` | 禁用彩色输出 | - |

### score -- 评分命令

对 LLM 输出进行多维度质量评分。

```bash
# 评分
llmclean score input.txt

# JSON 格式输出评分结果
llmclean score --json input.txt
```

**评分维度：**

| 维度 | 权重 | 评估内容 |
|------|------|----------|
| 清洁度 | 35% | 思考标签、填充词、空白冗余、重复内容、代码块闭合 |
| 结构化 | 35% | 标题、列表、代码块、表格、段落结构 |
| 可读性 | 30% | 句子长度、段落长度、标点使用、行长度一致性 |

### pipe -- 管道命令

管道模式：自动清洗并评分，一步到位。

```bash
# 管道模式（默认 deep 清洗）
llmclean pipe input.txt

# 指定清洗模式
llmclean pipe -m aggressive input.txt

# JSON 格式输出
llmclean pipe --json input.txt

# 组合使用：从其他命令管道输入
curl -s https://api.example.com/chat | llmclean pipe --stdin
```

### 典型场景示例

**场景 1：清洗 DeepSeek 输出**

```bash
# DeepSeek 的输出通常包含 <think...> 标签
llmclean clean -m deep deepseek_output.txt -o cleaned.txt
```

**场景 2：从 LLM 输出中提取 JSON 数据**

```bash
# 提取 LLM 返回的 JSON 配置
llmclean extract -t json response.txt --json > config.json
```

**场景 3：集成到数据处理管道**

```bash
# LLM API 响应 -> 清洗 -> 提取 -> 格式化
cat api_response.txt | llmclean clean --stdin -m deep -q | llmclean extract --stdin -t json
```

**场景 4：批量评分**

```bash
# 对多个文件进行质量评分
for f in outputs/*.txt; do
  echo "=== $f ==="
  llmclean score "$f" --json
done
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖哲学**：不引入任何第三方库，确保安装简单、部署可靠、无版本冲突风险
2. **管道优先**：遵循 Unix 哲学，做好一件事并做好，通过管道组合实现复杂功能
3. **渐进式清洗**：提供从轻量到激进的 5 种模式，让用户根据场景灵活选择
4. **可量化评估**：通过三维评分体系让清洗效果可衡量，改进方向可追踪
5. **中英双语原生**：从词库到文档全面支持中英文，服务全球开发者

### 技术选型

| 决策点 | 选择 | 理由 |
|--------|------|------|
| 语言 | Python 3.10+ | 丰富的标准库、广泛的使用基础、dataclass 和类型注解支持完善 |
| 依赖管理 | 零外部依赖 | 降低安装门槛，避免依赖冲突，提升可靠性 |
| CLI 框架 | argparse（标准库） | 无需额外安装，满足当前需求 |
| 数据模型 | dataclass | 代码简洁、类型安全、自动生成序列化方法 |
| 配置管理 | 预设 + 自定义覆盖 | 平衡易用性与灵活性 |

### 后续计划

- [ ] **插件系统**：支持用户自定义清洗规则和提取器插件
- [ ] **配置文件**：支持 `.llmcleanrc` 配置文件，持久化清洗偏好
- [ ] **LLM API 集成**：直接对接 OpenAI / Anthropic API，实现端到端处理
- [ ] **Web 界面**：提供可选的 Web UI，方便非技术用户使用
- [ ] **性能优化**：对大文本（>1MB）进行流式处理优化
- [ ] **更多语言支持**：扩展填充词词典，支持日语、韩语等

---

## 📦 安装与部署指南

### 从 PyPI 安装（推荐）

```bash
pip install llmclean-cli
```

### 从源码安装

```bash
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install .
```

### 开发模式安装

```bash
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install -e .
```

### 验证安装

```bash
llmclean -V
# 输出: llmclean 1.0.0
```

### 项目结构

```
LLMClean-CLI/
├── llmclean/                  # 核心包
│   ├── __init__.py            # 包初始化与版本信息
│   ├── __main__.py            # python -m 入口
│   ├── cli.py                 # 命令行接口（5 个子命令）
│   ├── cleaner.py             # 清洗引擎（5 种模式）
│   ├── extractor.py           # 提取引擎（6 种类型）
│   ├── formatter.py           # 格式化引擎（4 种格式）
│   ├── scorer.py              # 评分引擎（3 个维度）
│   ├── models.py             # 数据模型定义
│   ├── presets.py             # 预设配置与词典
│   ├── utils.py               # 工具函数
│   └── tests/                 # 测试套件
│       ├── test_cleaner.py
│       ├── test_extractor.py
│       ├── test_formatter.py
│       └── test_scorer.py
├── pyproject.toml             # 项目元数据
├── setup.py                    # 安装配置
├── Makefile                    # 构建脚本
├── CONTRIBUTING.md             # 贡献指南
├── LICENSE                     # MIT 许可证
└── README.md                   # 项目文档
```

---

## 🤝 贡献指南

我们欢迎任何形式的贡献！无论是提交 Bug、改进文档还是贡献代码。

### 快速开始

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 创建 Pull Request

### 开发规范

- 遵循 **PEP 8** 代码风格
- 使用 **类型注解**，所有函数签名必须标注类型
- 文档字符串使用**中英双语**
- 提交信息遵循 **Conventional Commits** 格式

### 运行测试

```bash
# 运行全部测试
make test

# 运行特定模块测试
python -m pytest llmclean/tests/test_cleaner.py -v
python -m pytest llmclean/tests/test_extractor.py -v
python -m pytest llmclean/tests/test_formatter.py -v
python -m pytest llmclean/tests/test_scorer.py -v
```

详细贡献指南请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源。

```
MIT License

Copyright (c) 2024 LLMClean Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<a id="繁體中文"></a>

# LLMClean-CLI

> 輕量級終端 LLM 輸出智慧清洗與結構化引擎

<p align="center">
  <b>零外部依賴 | 5 種清洗模式 | 6 種內容提取 | 多格式轉換 | 三維品質評分</b>
</p>

---

## 🎉 專案介紹

### 專案定位

LLMClean-CLI 是一款專為 LLM（大型語言模型）輸出文字設計的命令列清洗與結構化工具。它能夠智慧識別並去除 LLM 輸出中的思考標籤、填充詞、重複內容等冗餘資訊，同時支援結構化內容提取、格式轉換和多維度品質評分。

### 核心價值

在日常使用 ChatGPT、Claude、DeepSeek 等 LLM 工具時，模型輸出往往夾雜大量冗餘內容——`<think...>` 思考過程標籤、禮貌性填充短語、重複段落、未閉合的程式碼區塊等。LLMClean-CLI 正是為了解決這一痛點而生：**一條命令，讓 LLM 輸出變得乾淨、結構化、可直接使用**。

### 解決的痛點

- **思考標籤殘留**：許多推理模型（如 DeepSeek）會在輸出中包含 `<think...</think` 標籤，直接汙染最終結果
- **填充詞泛濫**：「當然可以」、「讓我來幫你分析」、「I'd be happy to help」等短語大量出現，稀釋有效資訊密度
- **格式混亂**：程式碼區塊未閉合、Markdown 標題不規範、多餘空行等問題影響閱讀體驗
- **內容重複**：LLM 有時會在輸出中重複相同段落，造成篇幅膨脹
- **安全隱患**：輸出中可能包含提示詞注入、個人資訊洩露等風險內容
- **結構化缺失**：難以從長文字中快速提取 JSON、程式碼區塊、URL 等關鍵結構化內容

### 差異化亮點

- **零外部依賴**：僅使用 Python 標準庫，無需安裝任何第三方套件，即裝即用
- **5 種清洗模式**：從輕量到激進，涵蓋不同場景需求，還支援完全自訂
- **中英雙語支援**：內建中英文填充詞詞典、安全過濾規則，原生適配雙語場景
- **管道友善**：完美融入 Unix 管道生態，支援 stdin 輸入和 JSON 格式輸出
- **三維評分體系**：清潔度、結構化、可讀性三維度量化評估，附帶改進建議

### 靈感來源

在使用各種 LLM 產品和建構 LLM 應用的過程中，我們發現 LLM 輸出的「噪音」問題普遍存在且令人困擾。市面上的工具大多側重於提示詞最佳化或模型微調，卻鮮少有人關注**輸出後處理**這一環節。LLMClean-CLI 希望填補這一空白，成為 LLM 輸出流水線中不可或缺的「最後一公里」工具。

---

## ✨ 核心特性

### 🧹 清洗引擎

- **5 種清洗模式**：`light`（輕量）、`basic`（基礎）、`deep`（深度）、`aggressive`（激進）、`custom`（自訂）
- **去除思考標籤**：支援 `<think`、`<thinking`、`<reasoning`、`<cot` 等多種標籤格式
- **去除填充詞**：內建 50+ 中英文填充詞和填充短語詞典
- **去除重複內容**：智慧偵測並移除連續重複的行和段落
- **格式修復**：自動修復未閉合的程式碼區塊、標準化空白字元、歸併多餘空行
- **安全過濾**：偵測提示詞注入、系統提示詞洩露、個人身份資訊洩露等風險

### 🔍 提取引擎

- **JSON 提取**：支援程式碼區塊內和裸 JSON 格式，自動驗證有效性
- **程式碼區塊提取**：識別 Markdown 程式碼區塊及行內程式碼，支援多語言偵測
- **Markdown 結構提取**：提取標題、引用、粗體、連結等結構元素
- **URL 提取**：精準匹配 HTTP/HTTPS 連結
- **列表提取**：識別有序列表和無序列表
- **表格提取**：解析 Markdown 格式表格，提取表頭和資料行

### 📐 格式化引擎

- **JSON 美化**：自動格式化 JSON，支援縮排控制
- **Markdown 標準化**：統一標題格式、列表符號、粗體斜體寫法
- **多格式轉換**：支援 JSON、Markdown、Plain、HTML 四種目標格式
- **程式碼語言偵測**：自動識別 18 種程式語言並添加程式碼區塊語言標註

### 📊 評分引擎

- **清潔度評分**（權重 35%）：偵測思考標籤、填充詞、空白冗餘、重複內容、未閉合程式碼區塊
- **結構化評分**（權重 35%）：評估標題、列表、程式碼區塊、表格、段落等結構元素
- **可讀性評分**（權重 30%）：分析句子長度、段落長度、標點使用、行長度一致性
- **改進建議**：根據各維度評分自動生成針對性最佳化建議

### 🖥️ CLI 工具

- **5 個子命令**：`clean`、`extract`、`format`、`score`、`pipe`
- **多種輸入方式**：支援檔案路徑、字串參數、stdin 管道輸入
- **JSON 輸出**：所有命令均支援 `--json` 參數輸出結構化 JSON 結果
- **彩色終端輸出**：自動偵測終端能力，支援 `--no-color` 停用
- **靜默模式**：`clean` 命令支援 `-q` 參數，僅輸出清洗後文字

---

## 🚀 快速開始

### 環境要求

- **Python** 3.10 或更高版本
- **作業系統**：Windows / macOS / Linux（跨平台）
- **外部依賴**：無（零依賴，僅使用標準庫）

### 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install llmclean-cli

# 從原始碼安裝
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install .
```

### 啟動

```bash
# 查看版本
llmclean -V

# 查看幫助
llmclean --help

# 清洗檔案
llmclean clean input.txt

# 深度清洗並輸出到檔案
llmclean clean -m deep -o output.txt input.txt

# 從管道讀取並清洗
cat raw_output.txt | llmclean clean --stdin

# 提取所有結構化內容
llmclean extract input.txt

# 格式化為 JSON
llmclean format -f json input.txt

# 品質評分
llmclean score input.txt

# 管道模式：清洗 + 評分一步到位
llmclean pipe input.txt
```

---

## 📖 詳細使用指南

### clean -- 清洗命令

清洗 LLM 輸出中的冗餘內容，支援 5 種模式。

```bash
# 基礎清洗（預設模式）
llmclean clean input.txt

# 輕量清洗：僅去除思考標籤和多餘空白
llmclean clean -m light input.txt

# 深度清洗：全面去重 + 格式修復 + 安全過濾
llmclean clean -m deep input.txt

# 激進清洗：最徹底，去除冗餘標題、Emoji、截斷過長段落
llmclean clean -m aggressive input.txt

# 靜默模式：僅輸出清洗後文字（適合管道處理）
llmclean clean -m basic -q input.txt

# 輸出 JSON 格式結果
llmclean clean --json input.txt

# 從 stdin 讀取
echo "LLM 原始輸出..." | llmclean clean --stdin -m deep
```

**參數說明：**

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `-m, --mode` | 清洗模式：light/basic/deep/aggressive/custom | `basic` |
| `--stdin` | 從標準輸入讀取 | - |
| `-o, --output` | 輸出檔案路徑 | 標準輸出 |
| `--json` | 以 JSON 格式輸出 | - |
| `--no-color` | 停用彩色輸出 | - |
| `-q, --quiet` | 靜默模式 | - |

### extract -- 提取命令

從 LLM 輸出中提取結構化內容。

```bash
# 提取所有類型的結構化內容
llmclean extract input.txt

# 僅提取 JSON
llmclean extract -t json input.txt

# 僅提取程式碼區塊
llmclean extract -t code input.txt

# 僅提取 URL
llmclean extract -t url input.txt

# 提取表格
llmclean extract -t table input.txt

# JSON 格式輸出提取結果
llmclean extract --json input.txt
```

**參數說明：**

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `-t, --type` | 提取類型：json/code/markdown/url/list/table/all | `all` |
| `--stdin` | 從標準輸入讀取 | - |
| `-o, --output` | 輸出檔案路徑 | 標準輸出 |
| `--json` | 以 JSON 格式輸出 | - |
| `--no-color` | 停用彩色輸出 | - |

### format -- 格式化命令

轉換輸出格式，支援 JSON/Markdown/Plain/HTML。

```bash
# 轉換為 JSON 格式
llmclean format -f json input.txt

# 轉換為 HTML 格式
llmclean format -f html input.txt

# 轉換為純文字
llmclean format -f plain input.txt

# 美化 JSON
llmclean format --beautify-json input.txt

# 標準化 Markdown
llmclean format --std-md input.txt
```

**參數說明：**

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `-f, --format` | 目標格式：json/markdown/plain/html | `markdown` |
| `--beautify-json` | 美化 JSON 輸出 | - |
| `--std-md` | 標準化 Markdown | - |
| `--stdin` | 從標準輸入讀取 | - |
| `-o, --output` | 輸出檔案路徑 | 標準輸出 |
| `--no-color` | 停用彩色輸出 | - |

### score -- 評分命令

對 LLM 輸出進行多維度品質評分。

```bash
# 評分
llmclean score input.txt

# JSON 格式輸出評分結果
llmclean score --json input.txt
```

**評分維度：**

| 維度 | 權重 | 評估內容 |
|------|------|----------|
| 清潔度 | 35% | 思考標籤、填充詞、空白冗餘、重複內容、程式碼區塊閉合 |
| 結構化 | 35% | 標題、列表、程式碼區塊、表格、段落結構 |
| 可讀性 | 30% | 句子長度、段落長度、標點使用、行長度一致性 |

### pipe -- 管道命令

管道模式：自動清洗並評分，一步到位。

```bash
# 管道模式（預設 deep 清洗）
llmclean pipe input.txt

# 指定清洗模式
llmclean pipe -m aggressive input.txt

# JSON 格式輸出
llmclean pipe --json input.txt

# 組合使用：從其他命令管道輸入
curl -s https://api.example.com/chat | llmclean pipe --stdin
```

### 典型場景示例

**場景 1：清洗 DeepSeek 輸出**

```bash
# DeepSeek 的輸出通常包含 <think...> 標籤
llmclean clean -m deep deepseek_output.txt -o cleaned.txt
```

**場景 2：從 LLM 輸出中提取 JSON 資料**

```bash
# 提取 LLM 回傳的 JSON 設定
llmclean extract -t json response.txt --json > config.json
```

**場景 3：整合到資料處理管道**

```bash
# LLM API 回應 -> 清洗 -> 提取 -> 格式化
cat api_response.txt | llmclean clean --stdin -m deep -q | llmclean extract --stdin -t json
```

**場景 4：批次評分**

```bash
# 對多個檔案進行品質評分
for f in outputs/*.txt; do
  echo "=== $f ==="
  llmclean score "$f" --json
done
```

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴哲學**：不引入任何第三方函式庫，確保安裝簡單、部署可靠、無版本衝突風險
2. **管道優先**：遵循 Unix 哲學，做好一件事並做好，透過管道組合實現複雜功能
3. **漸進式清洗**：提供從輕量到激進的 5 種模式，讓使用者根據場景靈活選擇
4. **可量化評估**：透過三維評分體系讓清洗效果可衡量，改進方向可追蹤
5. **中英雙語原生**：從詞庫到文件全面支援中英文，服務全球開發者

### 技術選型

| 決策點 | 選擇 | 理由 |
|--------|------|------|
| 語言 | Python 3.10+ | 豐富的標準庫、廣泛的使用基礎、dataclass 和型別註解支援完善 |
| 依賴管理 | 零外部依賴 | 降低安裝門檻，避免依賴衝突，提升可靠性 |
| CLI 框架 | argparse（標準庫） | 無需額外安裝，滿足當前需求 |
| 資料模型 | dataclass | 程式碼簡潔、型別安全、自動產生序列化方法 |
| 設定管理 | 預設 + 自訂覆蓋 | 平衡易用性與靈活性 |

### 後續計畫

- [ ] **外掛系統**：支援使用者自訂清洗規則和提取器外掛
- [ ] **設定檔**：支援 `.llmcleanrc` 設定檔，持久化清洗偏好
- [ ] **LLM API 整合**：直接對接 OpenAI / Anthropic API，實現端到端處理
- [ ] **Web 介面**：提供可選的 Web UI，方便非技術使用者使用
- [ ] **效能最佳化**：對大文字（>1MB）進行串流處理最佳化
- [ ] **更多語言支援**：擴展填充詞詞典，支援日語、韓語等

---

## 📦 安裝與部署指南

### 從 PyPI 安裝（推薦）

```bash
pip install llmclean-cli
```

### 從原始碼安裝

```bash
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install .
```

### 開發模式安裝

```bash
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install -e .
```

### 驗證安裝

```bash
llmclean -V
# 輸出: llmclean 1.0.0
```

### 專案結構

```
LLMClean-CLI/
├── llmclean/                  # 核心套件
│   ├── __init__.py            # 套件初始化與版本資訊
│   ├── __main__.py            # python -m 入口
│   ├── cli.py                 # 命令列介面（5 個子命令）
│   ├── cleaner.py             # 清洗引擎（5 種模式）
│   ├── extractor.py           # 提取引擎（6 種類型）
│   ├── formatter.py           # 格式化引擎（4 種格式）
│   ├── scorer.py              # 評分引擎（3 個維度）
│   ├── models.py              # 資料模型定義
│   ├── presets.py              # 預設配置與詞典
│   ├── utils.py                # 工具函式
│   └── tests/                  # 測試套件
│       ├── test_cleaner.py
│       ├── test_extractor.py
│       ├── test_formatter.py
│       └── test_scorer.py
├── pyproject.toml              # 專案元資料
├── setup.py                    # 安裝配置
├── Makefile                    # 建構腳本
├── CONTRIBUTING.md             # 貢獻指南
├── LICENSE                     # MIT 授權條款
└── README.md                   # 專案文件
```

---

## 🤝 貢獻指南

我們歡迎任何形式的貢獻！無論是提交 Bug、改進文件還是貢獻程式碼。

### 快速開始

1. Fork 本倉庫
2. 建立特性分支：`git checkout -b feature/amazing-feature`
3. 提交變更：`git commit -m 'feat: add amazing feature'`
4. 推送到分支：`git push origin feature/amazing-feature`
5. 建立 Pull Request

### 開發規範

- 遵循 **PEP 8** 程式碼風格
- 使用**型別註解**，所有函式簽名必須標註型別
- 文件字串使用**中英雙語**
- 提交資訊遵循 **Conventional Commits** 格式

### 執行測試

```bash
# 執行全部測試
make test

# 執行特定模組測試
python -m pytest llmclean/tests/test_cleaner.py -v
python -m pytest llmclean/tests/test_extractor.py -v
python -m pytest llmclean/tests/test_formatter.py -v
python -m pytest llmclean/tests/test_scorer.py -v
```

詳細貢獻指南請參閱 [CONTRIBUTING.md](CONTRIBUTING.md)。

---

## 📄 開源協議

本專案採用 [MIT License](LICENSE) 開源。

```
MIT License

Copyright (c) 2024 LLMClean Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<a id="english"></a>

# LLMClean-CLI

> Lightweight Terminal LLM Output Intelligent Cleaning & Structuring Engine

<p align="center">
  <b>Zero Dependencies | 5 Cleaning Modes | 6 Content Extractions | Multi-Format Conversion | 3D Quality Scoring</b>
</p>

---

## 🎉 About

### Project Overview

LLMClean-CLI is a command-line tool purpose-built for cleaning and structuring LLM (Large Language Model) output text. It intelligently identifies and removes redundant content such as think tags, filler words, and duplicate passages from LLM output, while also supporting structured content extraction, format conversion, and multi-dimensional quality scoring.

### Core Value

When working with LLM tools like ChatGPT, Claude, or DeepSeek, model output is often polluted with unnecessary content -- `<think...>` reasoning tags, polite filler phrases, repeated paragraphs, unclosed code blocks, and more. LLMClean-CLI was born to solve this exact problem: **one command to make LLM output clean, structured, and ready to use**.

### Problems We Solve

- **Think tag residue**: Many reasoning models (like DeepSeek) include `<think...</think` tags in their output, directly contaminating the final result
- **Filler word overload**: Phrases like "Sure, I'd be happy to help", "Let me break this down", "Of course" appear frequently, diluting information density
- **Format chaos**: Unclosed code blocks, non-standard Markdown headings, excessive blank lines, and other issues degrade readability
- **Content duplication**: LLMs sometimes repeat identical paragraphs, causing output bloat
- **Security risks**: Output may contain prompt injection attempts, system prompt leaks, or PII exposure
- **Lack of structure**: Difficult to quickly extract JSON, code blocks, URLs, and other key structured content from long text

### What Makes Us Different

- **Zero external dependencies**: Uses only the Python standard library -- no third-party packages needed, install and run instantly
- **5 cleaning modes**: From light to aggressive, covering different scenario needs, plus full custom mode support
- **Bilingual support**: Built-in Chinese and English filler word dictionaries, safety filtering rules, natively adapted for bilingual scenarios
- **Pipeline-friendly**: Perfectly integrates with the Unix pipeline ecosystem, supporting stdin input and JSON format output
- **3D scoring system**: Cleanliness, structure, and readability -- three dimensions of quantitative assessment with actionable improvement suggestions

### Inspiration

While using various LLM products and building LLM applications, we noticed that the "noise" problem in LLM output is universal and frustrating. Most tools on the market focus on prompt optimization or model fine-tuning, but few pay attention to **post-output processing**. LLMClean-CLI aims to fill this gap, becoming an indispensable "last mile" tool in the LLM output pipeline.

---

## ✨ Core Features

### 🧹 Cleaning Engine

- **5 cleaning modes**: `light`, `basic`, `deep`, `aggressive`, `custom`
- **Think tag removal**: Supports `<think`, `<thinking`, `<reasoning`, `<cot`, and many more tag formats
- **Filler word removal**: Built-in dictionary of 50+ Chinese and English filler words and phrases
- **Duplicate removal**: Intelligently detects and removes consecutively duplicated lines and paragraphs
- **Format repair**: Auto-fixes unclosed code blocks, normalizes whitespace, merges excessive blank lines
- **Safety filtering**: Detects prompt injection, system prompt leaks, PII exposure, and other security risks

### 🔍 Extraction Engine

- **JSON extraction**: Supports both code block and raw JSON formats with automatic validity validation
- **Code block extraction**: Identifies Markdown code blocks and inline code with multi-language detection
- **Markdown structure extraction**: Extracts headings, blockquotes, bold text, links, and other structural elements
- **URL extraction**: Precisely matches HTTP/HTTPS links
- **List extraction**: Recognizes both ordered and unordered lists
- **Table extraction**: Parses Markdown-formatted tables, extracting headers and data rows

### 📐 Formatting Engine

- **JSON beautification**: Auto-formats JSON with configurable indentation
- **Markdown standardization**: Unifies heading formats, list markers, bold/italic syntax
- **Multi-format conversion**: Supports JSON, Markdown, Plain, and HTML as target formats
- **Code language detection**: Auto-identifies 18 programming languages and adds code block language annotations

### 📊 Scoring Engine

- **Cleanliness score** (35% weight): Detects think tags, filler words, whitespace redundancy, duplicates, unclosed code blocks
- **Structure score** (35% weight): Evaluates headings, lists, code blocks, tables, paragraph structure
- **Readability score** (30% weight): Analyzes sentence length, paragraph length, punctuation usage, line length consistency
- **Improvement suggestions**: Automatically generates targeted optimization recommendations based on dimension scores

### 🖥️ CLI Tool

- **5 subcommands**: `clean`, `extract`, `format`, `score`, `pipe`
- **Multiple input methods**: File path, string argument, stdin pipe input
- **JSON output**: All commands support `--json` flag for structured JSON output
- **Colored terminal output**: Auto-detects terminal capabilities, supports `--no-color` to disable
- **Quiet mode**: `clean` command supports `-q` flag for outputting only cleaned text

---

## 🚀 Quick Start

### Requirements

- **Python** 3.10 or higher
- **OS**: Windows / macOS / Linux (cross-platform)
- **External dependencies**: None (zero dependencies, standard library only)

### Installation

```bash
# Install from PyPI (recommended)
pip install llmclean-cli

# Install from source
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install .
```

### Getting Started

```bash
# Check version
llmclean -V

# View help
llmclean --help

# Clean a file
llmclean clean input.txt

# Deep clean and output to file
llmclean clean -m deep -o output.txt input.txt

# Read from pipe and clean
cat raw_output.txt | llmclean clean --stdin

# Extract all structured content
llmclean extract input.txt

# Convert to JSON format
llmclean format -f json input.txt

# Quality scoring
llmclean score input.txt

# Pipe mode: clean + score in one step
llmclean pipe input.txt
```

---

## 📖 Detailed Usage Guide

### clean -- Clean Command

Clean redundant content from LLM output with 5 available modes.

```bash
# Basic clean (default mode)
llmclean clean input.txt

# Light clean: remove think tags and extra whitespace only
llmclean clean -m light input.txt

# Deep clean: full dedup + format fix + safety filter
llmclean clean -m deep input.txt

# Aggressive clean: most thorough, removes redundant headers, emojis, truncates long paragraphs
llmclean clean -m aggressive input.txt

# Quiet mode: output cleaned text only (ideal for piping)
llmclean clean -m basic -q input.txt

# Output in JSON format
llmclean clean --json input.txt

# Read from stdin
echo "Raw LLM output..." | llmclean clean --stdin -m deep
```

**Parameter Reference:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-m, --mode` | Cleaning mode: light/basic/deep/aggressive/custom | `basic` |
| `--stdin` | Read from standard input | - |
| `-o, --output` | Output file path | stdout |
| `--json` | Output result in JSON format | - |
| `--no-color` | Disable colored output | - |
| `-q, --quiet` | Quiet mode | - |

### extract -- Extract Command

Extract structured content from LLM output.

```bash
# Extract all types of structured content
llmclean extract input.txt

# Extract JSON only
llmclean extract -t json input.txt

# Extract code blocks only
llmclean extract -t code input.txt

# Extract URLs only
llmclean extract -t url input.txt

# Extract tables
llmclean extract -t table input.txt

# Output extraction results in JSON format
llmclean extract --json input.txt
```

**Parameter Reference:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-t, --type` | Extraction type: json/code/markdown/url/list/table/all | `all` |
| `--stdin` | Read from standard input | - |
| `-o, --output` | Output file path | stdout |
| `--json` | Output result in JSON format | - |
| `--no-color` | Disable colored output | - |

### format -- Format Command

Convert output format, supporting JSON/Markdown/Plain/HTML.

```bash
# Convert to JSON format
llmclean format -f json input.txt

# Convert to HTML format
llmclean format -f html input.txt

# Convert to plain text
llmclean format -f plain input.txt

# Beautify JSON
llmclean format --beautify-json input.txt

# Standardize Markdown
llmclean format --std-md input.txt
```

**Parameter Reference:**

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-f, --format` | Target format: json/markdown/plain/html | `markdown` |
| `--beautify-json` | Beautify JSON output | - |
| `--std-md` | Standardize Markdown | - |
| `--stdin` | Read from standard input | - |
| `-o, --output` | Output file path | stdout |
| `--no-color` | Disable colored output | - |

### score -- Score Command

Perform multi-dimensional quality scoring on LLM output.

```bash
# Score output
llmclean score input.txt

# Output score results in JSON format
llmclean score --json input.txt
```

**Scoring Dimensions:**

| Dimension | Weight | What It Evaluates |
|-----------|--------|-------------------|
| Cleanliness | 35% | Think tags, filler words, whitespace redundancy, duplicates, unclosed code blocks |
| Structure | 35% | Headings, lists, code blocks, tables, paragraph structure |
| Readability | 30% | Sentence length, paragraph length, punctuation usage, line length consistency |

### pipe -- Pipe Command

Pipe mode: automatically clean and score in one step.

```bash
# Pipe mode (defaults to deep cleaning)
llmclean pipe input.txt

# Specify cleaning mode
llmclean pipe -m aggressive input.txt

# JSON format output
llmclean pipe --json input.txt

# Combine with other commands via pipe
curl -s https://api.example.com/chat | llmclean pipe --stdin
```

### Real-World Scenarios

**Scenario 1: Clean DeepSeek Output**

```bash
# DeepSeek output typically contains <think...> tags
llmclean clean -m deep deepseek_output.txt -o cleaned.txt
```

**Scenario 2: Extract JSON Data from LLM Output**

```bash
# Extract JSON configuration returned by LLM
llmclean extract -t json response.txt --json > config.json
```

**Scenario 3: Integrate into Data Processing Pipeline**

```bash
# LLM API response -> clean -> extract -> format
cat api_response.txt | llmclean clean --stdin -m deep -q | llmclean extract --stdin -t json
```

**Scenario 4: Batch Scoring**

```bash
# Quality score multiple files
for f in outputs/*.txt; do
  echo "=== $f ==="
  llmclean score "$f" --json
done
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero-dependency philosophy**: No third-party libraries, ensuring simple installation, reliable deployment, and no version conflict risks
2. **Pipeline-first**: Following the Unix philosophy -- do one thing well, compose complex workflows through piping
3. **Progressive cleaning**: 5 modes from light to aggressive, letting users choose flexibly based on their scenario
4. **Quantifiable assessment**: A 3D scoring system makes cleaning effects measurable and improvement directions trackable
5. **Bilingual by design**: Full Chinese and English support from dictionaries to documentation, serving developers worldwide

### Technical Choices

| Decision | Choice | Rationale |
|----------|--------|------------|
| Language | Python 3.10+ | Rich standard library, wide adoption, excellent dataclass and type annotation support |
| Dependency management | Zero external dependencies | Lower installation barrier, avoid dependency conflicts, improve reliability |
| CLI framework | argparse (stdlib) | No extra installation needed, meets current requirements |
| Data models | dataclass | Clean code, type-safe, auto-generated serialization methods |
| Configuration | Presets + custom overrides | Balance between ease of use and flexibility |

### Roadmap

- [ ] **Plugin system**: Support user-defined cleaning rules and extractor plugins
- [ ] **Configuration file**: Support `.llmcleanrc` config file for persistent cleaning preferences
- [ ] **LLM API integration**: Direct integration with OpenAI / Anthropic APIs for end-to-end processing
- [ ] **Web interface**: Optional Web UI for non-technical users
- [ ] **Performance optimization**: Streaming processing for large text (>1MB)
- [ ] **More language support**: Expand filler word dictionaries for Japanese, Korean, and more

---

## 📦 Installation & Deployment

### Install from PyPI (Recommended)

```bash
pip install llmclean-cli
```

### Install from Source

```bash
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install .
```

### Development Mode

```bash
git clone https://github.com/gitstq/LLMClean-CLI.git
cd LLMClean-CLI
pip install -e .
```

### Verify Installation

```bash
llmclean -V
# Output: llmclean 1.0.0
```

### Project Structure

```
LLMClean-CLI/
├── llmclean/                  # Core package
│   ├── __init__.py            # Package init & version info
│   ├── __main__.py            # python -m entry point
│   ├── cli.py                 # CLI interface (5 subcommands)
│   ├── cleaner.py             # Cleaning engine (5 modes)
│   ├── extractor.py           # Extraction engine (6 types)
│   ├── formatter.py           # Formatting engine (4 formats)
│   ├── scorer.py              # Scoring engine (3 dimensions)
│   ├── models.py              # Data model definitions
│   ├── presets.py             # Preset configurations & dictionaries
│   ├── utils.py               # Utility functions
│   └── tests/                 # Test suite
│       ├── test_cleaner.py
│       ├── test_extractor.py
│       ├── test_formatter.py
│       └── test_scorer.py
├── pyproject.toml             # Project metadata
├── setup.py                   # Installation config
├── Makefile                   # Build scripts
├── CONTRIBUTING.md            # Contributing guide
├── LICENSE                    # MIT License
└── README.md                  # Project documentation
```

---

## 🤝 Contributing

We welcome contributions of all kinds! Whether it's reporting bugs, improving documentation, or contributing code.

### Quick Start

1. Fork this repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'feat: add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Create a Pull Request

### Development Standards

- Follow **PEP 8** code style
- Use **type annotations** -- all function signatures must be typed
- Docstrings in **both Chinese and English**
- Commit messages follow the **Conventional Commits** format

### Running Tests

```bash
# Run all tests
make test

# Run specific module tests
python -m pytest llmclean/tests/test_cleaner.py -v
python -m pytest llmclean/tests/test_extractor.py -v
python -m pytest llmclean/tests/test_formatter.py -v
python -m pytest llmclean/tests/test_scorer.py -v
```

For detailed contributing guidelines, please see [CONTRIBUTING.md](CONTRIBUTING.md).

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

```
MIT License

Copyright (c) 2024 LLMClean Team

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/gitstq/LLMClean-CLI">LLMClean Team</a>
</p>
