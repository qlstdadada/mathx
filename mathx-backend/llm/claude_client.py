"""
Anthropic Claude API 客户端
支持 Claude 3.7 和工具调用
"""

from anthropic import Anthropic
from typing import List, Dict, Any, Optional
from .config import config


class ClaudeClient:
    """Claude客户端类"""
    
    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """
        初始化Claude客户端
        
        Args:
            api_key: API密钥，默认从配置读取
            model: 模型名称，默认从配置读取
        """
        self.api_key = api_key or config.ANTHROPIC_API_KEY
        self.model = model or config.ANTHROPIC_MODEL
        
        if not self.api_key:
            raise ValueError("Anthropic API key is required")
        
        self.client = Anthropic(api_key=self.api_key)
    
    def _convert_tools_format(self, tools: List[Dict]) -> List[Dict]:
        """
        将OpenAI格式的工具定义转换为Claude格式
        
        Args:
            tools: OpenAI格式的工具定义
            
        Returns:
            Claude格式的工具定义
        """
        claude_tools = []
        for tool in tools:
            if tool["type"] == "function":
                func = tool["function"]
                claude_tools.append({
                    "name": func["name"],
                    "description": func["description"],
                    "input_schema": func["parameters"]
                })
        return claude_tools
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        tools: Optional[List[Dict]] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        调用Claude Messages API
        
        Args:
            messages: 对话消息列表
            tools: Function Call工具定义
            temperature: 温度参数
            max_tokens: 最大token数
            system_prompt: 系统提示词
            
        Returns:
            API响应结果
        """
        try:
            # Claude API 要求将system从messages中分离
            claude_messages = []
            system_message = system_prompt
            
            for msg in messages:
                if msg["role"] == "system":
                    if not system_message:
                        system_message = msg["content"]
                else:
                    claude_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            params = {
                "model": self.model,
                "messages": claude_messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
            
            if system_message:
                params["system"] = system_message
            
            # Claude 的工具格式不同
            if tools:
                params["tools"] = self._convert_tools_format(tools)
            
            response = self.client.messages.create(**params)
            
            # 提取工具调用
            tool_calls = None
            content = ""
            
            for block in response.content:
                if block.type == "text":
                    content += block.text
                elif block.type == "tool_use":
                    if tool_calls is None:
                        tool_calls = []
                    tool_calls.append({
                        "id": block.id,
                        "type": "function",
                        "function": {
                            "name": block.name,
                            "arguments": str(block.input)
                        }
                    })
            
            return {
                "success": True,
                "response": response,
                "content": content,
                "tool_calls": tool_calls,
                "finish_reason": response.stop_reason,
                "usage": {
                    "prompt_tokens": response.usage.input_tokens,
                    "completion_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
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
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: Optional[str] = None
    ):
        """
        流式调用Claude API
        
        Args:
            messages: 对话消息列表
            tools: Function Call工具定义
            temperature: 温度参数
            max_tokens: 最大token数
            system_prompt: 系统提示词
            
        Yields:
            流式响应块
        """
        try:
            # 处理消息格式
            claude_messages = []
            system_message = system_prompt
            
            for msg in messages:
                if msg["role"] == "system":
                    if not system_message:
                        system_message = msg["content"]
                else:
                    claude_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            params = {
                "model": self.model,
                "messages": claude_messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": True
            }
            
            if system_message:
                params["system"] = system_message
            
            if tools:
                params["tools"] = self._convert_tools_format(tools)
            
            with self.client.messages.stream(**params) as stream:
                for event in stream:
                    if hasattr(event, 'delta'):
                        if hasattr(event.delta, 'text'):
                            yield {
                                "success": True,
                                "content": event.delta.text,
                                "finish_reason": None
                            }
                    
                    if hasattr(event, 'type') and event.type == "message_stop":
                        yield {
                            "success": True,
                            "content": "",
                            "finish_reason": "stop"
                        }
                        
        except Exception as e:
            yield {
                "success": False,
                "error": str(e)
            }
