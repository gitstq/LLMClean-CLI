"""
LLMClean-CLI - 包入口 / Package Entry Point

支持通过 python -m llmclean 调用。
Supports invocation via python -m llmclean.
"""

from llmclean.cli import main
import sys

if __name__ == "__main__":
    sys.exit(main())
