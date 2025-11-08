"""
OpenAI API 客户端
支持 GPT-4 和思考模式
"""

from openai import OpenAI
from typing import List, Dict, Any, Optional
from .config import config


class OpenAIClient:
    """OpenAI客户端类"""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        初始化OpenAI客户端
        
        Args:
            api_key: API密钥，默认从配置读取
            model: 模型名称，默认从配置读取
        """
        self.api_key = api_key or config.OPENAI_API_KEY
        self.model = model or config.OPENAI_MODEL
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=config.OPENAI_BASE_URL
        )
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        调用OpenAI Chat Completion API
        
        Args:
            messages: 对话消息列表
            tools: Function Call工具定义
            temperature: 温度参数
            max_tokens: 最大token数
            
        Returns:
            API响应结果
        """
        try:
            params = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            }
            
            if tools:
                params["tools"] = tools
                params["tool_choice"] = "auto"
            
            if max_tokens:
                params["max_tokens"] = max_tokens
            
            response = self.client.chat.completions.create(**params)
            
            return {
                "success": True,
                "response": response,
                "message": response.choices[0].message,
                "content": response.choices[0].message.content,
                "tool_calls": response.choices[0].message.tool_calls,
                "finish_reason": response.choices[0].finish_reason,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def stream_chat_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.7
    ):
        """
        流式调用OpenAI API
        
        Args:
            messages: 对话消息列表
            tools: Function Call工具定义
            temperature: 温度参数
            
        Yields:
            流式响应块
        """
        try:
            params = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "stream": True
            }
            
            if tools:
                params["tools"] = tools
                params["tool_choice"] = "auto"
            
            stream = self.client.chat.completions.create(**params)
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield {
                        "success": True,
                        "content": chunk.choices[0].delta.content,
                        "finish_reason": chunk.choices[0].finish_reason
                    }
                
                if chunk.choices[0].delta.tool_calls:
                    yield {
                        "success": True,
                        "tool_calls": chunk.choices[0].delta.tool_calls,
                        "finish_reason": chunk.choices[0].finish_reason
                    }
                    
        except Exception as e:
            yield {
                "success": False,
                "error": str(e)
            }
