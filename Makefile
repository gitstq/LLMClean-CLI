.PHONY: help install test lint clean build

help: ## 显示帮助信息 / Show help
	@echo "LLMClean-CLI Makefile"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## 安装到本地 / Install locally
	pip install -e .

test: ## 运行测试 / Run tests
	python -m pytest llmclean/tests/ -v

test-cleaner: ## 运行清洗引擎测试 / Run cleaner tests
	python -m pytest llmclean/tests/test_cleaner.py -v

test-extractor: ## 运行提取引擎测试 / Run extractor tests
	python -m pytest llmclean/tests/test_extractor.py -v

test-formatter: ## 运行格式化引擎测试 / Run formatter tests
	python -m pytest llmclean/tests/test_formatter.py -v

test-scorer: ## 运行评分引擎测试 / Run scorer tests
	python -m pytest llmclean/tests/test_scorer.py -v

lint: ## 代码检查 / Lint code
	python -m py_compile llmclean/*.py llmclean/cli.py
	@echo "Lint passed!"

clean: ## 清理构建产物 / Clean build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name *.egg-info -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	@echo "Clean done!"

build: ## 构建包 / Build package
	python setup.py sdist bdist_wheel

demo: ## 运行演示 / Run demo
	@echo "=== LLMClean-CLI Demo ==="
	@echo ""
	@echo "--- 清洗演示 / Clean Demo ---"
	@echo '<think思考过程</think好的，让我来回答你的问题。这是答案。' | python -m llmclean.cli clean --stdin -m basic --no-color
	@echo ""
	@echo "--- 评分演示 / Score Demo ---"
	@echo '# 标题\n\n这是一段干净的文本。\n\n- 项目一\n- 项目二' | python -m llmclean.cli score --stdin --no-color
