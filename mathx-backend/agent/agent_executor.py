"""
MathX Agent 执行器
基于 ReAct 框架实现
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import json
import re
from typing import List, Dict, Any, Optional, Tuple
from llm.llm_manager import LLMManager
from llm.config import config
from prompts.system_prompt import get_system_prompt

# 导入所有工具
from tools.sympy_tool import SymPyTool, SYMPY_TOOLS
from tools.scipy_tool import SciPyTool, SCIPY_TOOLS
from tools.cvxpy_tool import CVXPYTool, CVXPY_TOOLS
from tools.matplotlib_tool import MatplotlibTool, MATPLOTLIB_TOOLS
from tools.code_executor import CodeExecutor, CODE_EXECUTOR_TOOLS


class MathAgent:
    """数学求解Agent"""
    
    @staticmethod
    def parse_thinking_content(content: str) -> Tuple[Optional[str], str]:
        """
        解析模型输出中的思考内容（COT）
        
        Args:
            content: 模型原始输出
            
        Returns:
            (thinking_content, answer_content)
        """
        if not content:
            return None, ""
        
        # 匹配 <think>...</think> 标签
        think_pattern = r'<think>(.*?)</think>'
        match = re.search(think_pattern, content, re.DOTALL)
        
        if match:
            thinking = match.group(1).strip()
            # 移除思考内容，保留答案
            answer = re.sub(think_pattern, '', content, flags=re.DOTALL).strip()
            return thinking, answer
        
        # 没有思考标签，全部作为答案
        return None, content
    
    def __init__(self, provider: Optional[str] = None, enable_thinking: bool = False):
        """
        初始化Agent
        
        Args:
            provider: LLM提供商 (openai/deepseek/claude)
            enable_thinking: 是否使用思考模型（如deepseek-reasoner）
        """
        self.llm = LLMManager(provider)
        self.enable_thinking = enable_thinking
        
        # 初始化所有工具
        self.sympy = SymPyTool()
        self.scipy = SciPyTool()
        self.cvxpy = CVXPYTool()
        self.matplotlib = MatplotlibTool()
        self.code_executor = CodeExecutor()
        
        # 获取所有工具定义
        self.tools = (
            SYMPY_TOOLS +
            SCIPY_TOOLS +
            CVXPY_TOOLS +
            MATPLOTLIB_TOOLS +
            CODE_EXECUTOR_TOOLS
        )
        
        # 系统提示词
        self.system_prompt = get_system_prompt()
        
        # 对话历史
        self.messages = [
            {"role": "system", "content": self.system_prompt}
        ]
    
    def _execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        执行工具
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数
            
        Returns:
            工具执行结果
        """
        try:
            # SymPy工具
            if tool_name == "simplify_expression":
                return self.sympy.simplify_expression(**arguments)
            elif tool_name == "compute_derivative":
                return self.sympy.compute_derivative(**arguments)
            elif tool_name == "compute_integral":
                return self.sympy.compute_integral(**arguments)
            elif tool_name == "solve_equation":
                return self.sympy.solve_equation(**arguments)
            elif tool_name == "compute_limit":
                return self.sympy.compute_limit(**arguments)
            elif tool_name == "matrix_operation":
                return self.sympy.matrix_operation(**arguments)
            
            # SciPy工具
            elif tool_name == "numerical_integrate":
                return self.scipy.numerical_integrate(**arguments)
            elif tool_name == "optimize_function":
                return self.scipy.optimize_function(**arguments)
            elif tool_name == "curve_fit":
                return self.scipy.curve_fit(**arguments)
            elif tool_name == "solve_ode":
                return self.scipy.solve_ode(**arguments)
            elif tool_name == "statistical_analysis":
                return self.scipy.statistical_analysis(**arguments)
            
            # CVXPY工具
            elif tool_name == "solve_linear_program":
                return self.cvxpy.solve_linear_program(**arguments)
            elif tool_name == "solve_quadratic_program":
                return self.cvxpy.solve_quadratic_program(**arguments)
            
            # Matplotlib工具
            elif tool_name == "plot_function":
                return self.matplotlib.plot_function(**arguments)
            elif tool_name == "plot_scatter":
                return self.matplotlib.plot_scatter(**arguments)
            elif tool_name == "plot_multiple_functions":
                return self.matplotlib.plot_multiple_functions(**arguments)
            
            # 代码执行器
            elif tool_name == "execute_python_code":
                return self.code_executor.execute_python_code(**arguments)
            elif tool_name == "verify_with_code":
                return self.code_executor.verify_with_code(**arguments)
            elif tool_name == "run_numerical_simulation":
                return self.code_executor.run_numerical_simulation(**arguments)
            
            else:
                return {
                    "success": False,
                    "error": f"Unknown tool: {tool_name}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": f"Tool execution error: {str(e)}"
            }
    
    def solve(self, problem: str, max_iterations: Optional[int] = None) -> Dict[str, Any]:
        """
        求解数学问题 (ReAct循环)
        
        Args:
            problem: 数学问题描述
            max_iterations: 最大迭代次数
            
        Returns:
            求解结果
        """
        max_iter = max_iterations or config.MAX_ITERATIONS
        
        # 添加用户问题
        self.messages.append({
            "role": "user",
            "content": problem
        })
        
        iteration = 0
        tool_calls_history = []
        
        while iteration < max_iter:
            iteration += 1
            
            print(f"\n{'='*60}")
            print(f"Iteration {iteration}/{max_iter}")
            print(f"{'='*60}")
            
            # Step 1: 调用LLM
            response = self.llm.chat(
                messages=self.messages,
                tools=self.tools,
                temperature=0.7
            )
            
            if not response["success"]:
                return {
                    "success": False,
                    "error": response["error"],
                    "iterations": iteration
                }
            
            # Step 2: 处理响应
            content = response["content"]
            tool_calls = response["tool_calls"]
            finish_reason = response["finish_reason"]
            
            # 添加Assistant消息
            assistant_message = {
                "role": "assistant",
                "content": content
            }
            
            if tool_calls:
                assistant_message["tool_calls"] = tool_calls
            
            self.messages.append(assistant_message)
            
            print(f"\nAssistant: {content[:200]}...")
            
            # Step 3: 处理工具调用
            if tool_calls:
                print(f"\nTool Calls: {len(tool_calls)}")
                
                for tool_call in tool_calls:
                    tool_name = tool_call.function.name
                    tool_args = json.loads(tool_call.function.arguments)
                    tool_id = tool_call.id
                    
                    print(f"  - {tool_name}: {tool_args}")
                    
                    # 执行工具
                    tool_result = self._execute_tool(tool_name, tool_args)
                    
                    # 记录工具调用
                    tool_calls_history.append({
                        "tool": tool_name,
                        "arguments": tool_args,
                        "result": tool_result
                    })
                    
                    # 添加工具结果到消息
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_id,
                        "name": tool_name,
                        "content": json.dumps(tool_result, ensure_ascii=False)
                    })
                    
                    print(f"    Result: {tool_result.get('success', False)}")
            
            # Step 4: 检查是否完成
            if finish_reason == "stop" and not tool_calls:
                # 解析thinking内容
                thinking_content, answer_content = self.parse_thinking_content(content)
                
                # 任务完成
                result = {
                    "success": True,
                    "answer": answer_content or content,
                    "iterations": iteration,
                    "tool_calls": tool_calls_history,
                    "messages": self.messages
                }
                
                # 如果有thinking内容，添加到结果中
                if thinking_content:
                    result["thinking"] = thinking_content
                
                return result
        
        # 达到最大迭代次数
        thinking_content, answer_content = self.parse_thinking_content(content)
        result = {
            "success": False,
            "error": f"Reached maximum iterations ({max_iter})",
            "partial_answer": answer_content or content,
            "iterations": iteration,
            "tool_calls": tool_calls_history
        }
        
        if thinking_content:
            result["thinking"] = thinking_content
        
        return result
    
    def reset(self):
        """重置对话历史"""
        self.messages = [
            {"role": "system", "content": self.system_prompt}
        ]
