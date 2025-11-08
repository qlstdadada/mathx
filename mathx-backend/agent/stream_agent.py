"""
流式Agent执行器
支持实时返回推理过程
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import json
import asyncio
from typing import AsyncGenerator, Dict, Any
from .agent_executor import MathAgent


async def stream_solve(agent: MathAgent, problem: str, max_iterations: int = 20) -> AsyncGenerator[Dict[str, Any], None]:
    """
    流式求解数学问题
    
    Args:
        agent: MathAgent实例
        problem: 数学问题
        max_iterations: 最大迭代次数
        
    Yields:
        事件字典
    """
    # 发送开始事件
    yield {
        "type": "start",
        "message": "开始求解问题..."
    }
    
    # 添加用户问题到消息历史
    agent.messages.append({
        "role": "user",
        "content": problem
    })
    
    iteration = 0
    tool_calls_history = []
    
    while iteration < max_iterations:
        iteration += 1
        
        # 发送迭代事件
        yield {
            "type": "iteration",
            "iteration": iteration,
            "max_iterations": max_iterations
        }
        
        # Step 1: 流式调用LLM - 但先收集完整响应再处理tool_calls
        thinking_buffer = ""
        content_buffer = ""
        tool_calls = None
        finish_reason = None
        collected_chunks = []  # 收集所有chunks
        
        # 使用流式响应
        for chunk in agent.llm.chat(
            messages=agent.messages,
            tools=agent.tools,
            temperature=0.7,
            stream=True  # 启用流式
        ):
            if not chunk["success"]:
                yield {
                    "type": "error",
                    "error": chunk.get("error", "Unknown error")
                }
                return
            
            # 收集chunk用于后续处理tool_calls
            collected_chunks.append(chunk)
            
            # 处理thinking内容（如果有）
            if "reasoning_content" in chunk and chunk["reasoning_content"]:
                thinking_chunk = chunk["reasoning_content"]
                thinking_buffer += thinking_chunk
                # 实时发送thinking块
                yield {
                    "type": "thinking_chunk",
                    "content": thinking_chunk
                }
            
            # 处理普通内容
            if "content" in chunk and chunk["content"]:
                content_chunk = chunk["content"]
                content_buffer += content_chunk
                # 实时发送内容块
                yield {
                    "type": "content_chunk",
                    "content": content_chunk
                }
            
            # 处理结束原因
            if "finish_reason" in chunk and chunk["finish_reason"]:
                finish_reason = chunk["finish_reason"]
        
        # 流式结束后，合并tool_calls（按index合并）
        tool_calls_dict = {}  # 按index存储tool_calls
        for c in collected_chunks:
            if "tool_calls" in c and c["tool_calls"]:
                for tc_chunk in c["tool_calls"]:
                    # 流式tool_calls通常有index属性
                    if hasattr(tc_chunk, 'index'):
                        idx = tc_chunk.index
                    else:
                        idx = 0  # 默认index
                    
                    if idx not in tool_calls_dict:
                        # 初始化
                        tool_calls_dict[idx] = {
                            'id': getattr(tc_chunk, 'id', None),
                            'type': getattr(tc_chunk, 'type', 'function'),
                            'function': {
                                'name': '',
                                'arguments': ''
                            }
                        }
                    
                    # 合并属性
                    if hasattr(tc_chunk, 'id') and tc_chunk.id:
                        tool_calls_dict[idx]['id'] = tc_chunk.id
                    
                    if hasattr(tc_chunk, 'function'):
                        if hasattr(tc_chunk.function, 'name') and tc_chunk.function.name:
                            tool_calls_dict[idx]['function']['name'] = tc_chunk.function.name
                        if hasattr(tc_chunk.function, 'arguments') and tc_chunk.function.arguments:
                            tool_calls_dict[idx]['function']['arguments'] += tc_chunk.function.arguments
        
        # 转换为列表
        if tool_calls_dict:
            # 创建对象来模拟OpenAI的tool_call结构
            tool_calls = []
            for idx in sorted(tool_calls_dict.keys()):
                tc_data = tool_calls_dict[idx]
                # 创建一个类似对象
                class ToolCall:
                    def __init__(self, data):
                        self.id = data['id']
                        self.type = data['type']
                        self.function = type('Function', (), data['function'])()
                
                tool_calls.append(ToolCall(tc_data))
        
        # 合并最终内容
        content = content_buffer
        
        # 发送thinking完成事件（如果有）
        if thinking_buffer:
            yield {
                "type": "thinking",
                "content": thinking_buffer
            }
        
        # 添加Assistant消息
        assistant_message = {
            "role": "assistant",
            "content": content
        }
        
        # 将tool_calls转换为可JSON序列化的格式
        if tool_calls:
            serializable_tool_calls = []
            for tc in tool_calls:
                serializable_tool_calls.append({
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                })
            assistant_message["tool_calls"] = serializable_tool_calls
        
        agent.messages.append(assistant_message)
        
        # Step 3: 处理工具调用
        if tool_calls:
            for tool_call in tool_calls:
                tool_name = tool_call.function.name
                
                # 安全解析tool arguments
                args_str = tool_call.function.arguments
                try:
                    # 尝试直接解析
                    tool_args = json.loads(args_str)
                except json.JSONDecodeError as e:
                    # JSON解析失败，尝试修复
                    print(f"[ERROR] Tool arguments JSON解析失败: {e}")
                    print(f"[ERROR] 原始Arguments: {args_str}")
                    print(f"[ERROR] 错误位置: 第{e.lineno}行, 第{e.colno}列")
                    
                    # 尝试修复JSON
                    try:
                        # 1. 移除尾部的不完整字符
                        args_str_fixed = args_str.rstrip()
                        if not args_str_fixed.endswith('}'):
                            # 尝试添加缺失的右括号
                            brace_count = args_str_fixed.count('{') - args_str_fixed.count('}')
                            args_str_fixed += '}' * brace_count
                        
                        # 2. 移除末尾的逗号
                        args_str_fixed = args_str_fixed.rstrip(',')
                        
                        # 3. 再次尝试解析
                        tool_args = json.loads(args_str_fixed)
                        print(f"[SUCCESS] JSON修复成功")
                    except Exception as fix_error:
                        print(f"[ERROR] JSON修复失败: {fix_error}")
                        # 返回错误给前端
                        yield {
                            "type": "error",
                            "error": f"Tool call parsing failed: {str(e)}. Original: {args_str[:100]}"
                        }
                        continue
                
                tool_id = tool_call.id
                
                # 发送工具调用开始事件
                yield {
                    "type": "tool_call_start",
                    "tool": tool_name,
                    "arguments": tool_args
                }
                
                # 执行工具（捕获错误）
                try:
                    tool_result = agent._execute_tool(tool_name, tool_args)
                except Exception as e:
                    # 工具执行错误，返回错误给大模型
                    tool_result = {
                        "success": False,
                        "error": f"Tool execution exception: {str(e)}"
                    }
                
                # 记录工具调用
                tool_calls_history.append({
                    "tool": tool_name,
                    "arguments": tool_args,
                    "result": tool_result
                })
                
                # 安全序列化工具结果（处理特殊字符）
                try:
                    # 尝试标准JSON序列化
                    tool_result_json = json.dumps(tool_result, ensure_ascii=False)
                except (TypeError, ValueError) as e:
                    # 如果序列化失败，转为字符串
                    tool_result_json = str(tool_result)
                
                # 发送工具调用完成事件
                yield {
                    "type": "tool_call_result",
                    "tool": tool_name,
                    "result": tool_result  # 直接发送对象，WebSocket会自动序列化
                }
                
                # 添加工具结果到消息（给大模型）
                agent.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_id,
                    "name": tool_name,
                    "content": tool_result_json  # 使用安全序列化的结果
                })
        
        # Step 4: 检查是否完成
        if finish_reason == "stop" and not tool_calls:
            # content_chunk已经逐步显示了所有内容，不需要再发送answer
            # 只发送完成事件
            yield {
                "type": "complete",
                "success": True,
                "iterations": iteration,
                "tool_calls": tool_calls_history
            }
            return
    
    # 达到最大迭代次数
    yield {
        "type": "complete",
        "success": False,
        "error": f"达到最大迭代次数 ({max_iterations})",
        "iterations": iteration,
        "tool_calls": tool_calls_history
    }
