"""
DeepSeek API 客户端
DeepSeek API 兼容 OpenAI 格式，可以直接使用 OpenAI SDK
"""

from openai import OpenAI
from typing import List, Dict, Any, Optional
from .config import config


class DeepSeekClient:
    """DeepSeek客户端类"""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        初始化DeepSeek客户端
        
        Args:
            api_key: API密钥，默认从配置读取
            model: 模型名称，默认从配置读取
        """
        self.api_key = api_key or config.DEEPSEEK_API_KEY
        self.model = model or config.DEEPSEEK_MODEL
        
        if not self.api_key:
            raise ValueError("DeepSeek API key is required")
        
        # DeepSeek API 兼容 OpenAI 格式
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=config.DEEPSEEK_BASE_URL
        )
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        调用DeepSeek Chat Completion API
        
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
            
            # DeepSeek 支持 function calling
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
        流式调用DeepSeek API
        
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
                result = {"success": True}
                
                # DeepSeek的reasoning_content（思考过程）
                if hasattr(chunk.choices[0].delta, 'reasoning_content') and chunk.choices[0].delta.reasoning_content:
                    result["reasoning_content"] = chunk.choices[0].delta.reasoning_content
                
                # 普通内容
                if chunk.choices[0].delta.content:
                    result["content"] = chunk.choices[0].delta.content
                
                # 工具调用
                if chunk.choices[0].delta.tool_calls:
                    result["tool_calls"] = chunk.choices[0].delta.tool_calls
                
                # 结束原因
                if chunk.choices[0].finish_reason:
                    result["finish_reason"] = chunk.choices[0].finish_reason
                
                yield result
                    
        except Exception as e:
            yield {
                "success": False,
                "error": str(e)
            }
