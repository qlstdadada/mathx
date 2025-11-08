"""
LLM 统一管理器
支持 OpenAI、DeepSeek、Claude 的统一调用接口
"""

from typing import List, Dict, Any, Optional, Literal
from .openai_client import OpenAIClient
from .deepseek_client import DeepSeekClient
from .claude_client import ClaudeClient
from .config import config


class LLMManager:
    """LLM统一管理器"""
    
    def __init__(self, provider: Optional[Literal["openai", "deepseek", "claude"]] = None):
        """
        初始化LLM管理器
        
        Args:
            provider: 使用的提供商，默认从配置读取
        """
        self.provider = provider or config.DEFAULT_PROVIDER
        self.client = self._init_client()
    
    def _init_client(self):
        """初始化对应的客户端"""
        if self.provider == "openai":
            return OpenAIClient()
        elif self.provider == "deepseek":
            return DeepSeekClient()
        elif self.provider == "claude":
            return ClaudeClient()
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ):
        """
        统一的聊天接口
        
        Args:
            messages: 对话消息列表
            tools: Function Call工具定义
            temperature: 温度参数
            max_tokens: 最大token数
            stream: 是否流式输出
            
        Returns/Yields:
            非流式：返回Dict
            流式：生成器，yield Dict
        """
        if stream:
            return self.client.stream_chat_completion(
                messages=messages,
                tools=tools,
                temperature=temperature
            )
        else:
            # Claude需要传入system_prompt
            if self.provider == "claude":
                system_prompt = None
                for msg in messages:
                    if msg["role"] == "system":
                        system_prompt = msg["content"]
                        break
                
                return self.client.chat_completion(
                    messages=messages,
                    tools=tools,
                    temperature=temperature,
                    max_tokens=max_tokens or 4096,
                    system_prompt=system_prompt
                )
            else:
                return self.client.chat_completion(
                    messages=messages,
                    tools=tools,
                    temperature=temperature,
                    max_tokens=max_tokens
                )
    
    def get_provider_name(self) -> str:
        """获取当前使用的提供商名称"""
        return self.provider
    
    def switch_provider(self, provider: Literal["openai", "deepseek", "claude"]):
        """
        切换提供商
        
        Args:
            provider: 新的提供商
        """
        self.provider = provider
        self.client = self._init_client()
