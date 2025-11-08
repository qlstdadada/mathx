"""
大模型配置管理
"""

import os
from typing import Literal
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


class LLMConfig:
    """大模型配置类"""
    
    # OpenAI配置
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
    
    # DeepSeek配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    
    # Anthropic配置
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-7-sonnet-20250219")
    
    # 默认提供商
    DEFAULT_PROVIDER: Literal["openai", "deepseek", "claude"] = os.getenv(
        "DEFAULT_PROVIDER", "openai"
    )
    
    # Agent配置
    MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "20"))
    TOOL_TIMEOUT = int(os.getenv("TOOL_TIMEOUT", "30"))
    ENABLE_THINKING = os.getenv("ENABLE_THINKING", "true").lower() == "true"


config = LLMConfig()
