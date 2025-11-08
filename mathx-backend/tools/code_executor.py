"""
Python 代码执行器
提供安全的代码执行环境
"""

import sys
import io
import base64
import contextlib
import time
import traceback
from typing import Dict, Any, Optional
import signal


class TimeoutException(Exception):
    """超时异常"""
    pass


def timeout_handler(signum, frame):
    """超时处理函数"""
    raise TimeoutException("Code execution timeout")


class CodeExecutor:
    """代码执行器类"""
    
    def __init__(self):
        """初始化代码执行器"""
        # 预导入常用库
        self.base_globals = {
            'np': __import__('numpy'),
            'numpy': __import__('numpy'),
            'sp': __import__('sympy'),
            'sympy': __import__('sympy'),
            'plt': __import__('matplotlib.pyplot'),
            'math': __import__('math'),
        }
    
    def execute_python_code(self, code: str, timeout: int = 30) -> Dict[str, Any]:
        """
        执行Python代码
        
        Args:
            code: Python代码字符串
            timeout: 超时时间（秒）
            
        Returns:
            包含执行结果的字典
        """
        start_time = time.time()
        
        # 创建输出捕获
        stdout_capture = io.StringIO()
        stderr_capture = io.StringIO()
        
        # 创建执行环境
        exec_globals = self.base_globals.copy()
        exec_locals = {}
        
        result = {
            "success": False,
            "output": "",
            "error": "",
            "result": None,
            "execution_time": 0
        }
        
        try:
            # 设置超时（仅Unix系统）
            if hasattr(signal, 'SIGALRM'):
                signal.signal(signal.SIGALRM, timeout_handler)
                signal.alarm(timeout)
            
            # 捕获标准输出和错误
            with contextlib.redirect_stdout(stdout_capture), \
                 contextlib.redirect_stderr(stderr_capture):
                
                # 执行代码
                exec(code, exec_globals, exec_locals)
            
            # 取消超时
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)
            
            # 获取结果
            result["success"] = True
            result["output"] = stdout_capture.getvalue()
            
            # 尝试获取最后一个表达式的值
            if exec_locals:
                last_var = list(exec_locals.values())[-1]
                result["result"] = str(last_var) if last_var is not None else None
            
            # 捕捉matplotlib图像
            try:
                import matplotlib.pyplot as plt
                
                # 检查是否有打开的图形
                if plt.get_fignums():
                    # 保存图像到内存
                    buf = io.BytesIO()
                    plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
                    buf.seek(0)
                    
                    # 转为base64
                    image_base64 = base64.b64encode(buf.read()).decode('utf-8')
                    result["image_base64"] = image_base64
                    
                    # 关闭所有图形
                    plt.close('all')
            except Exception as img_error:
                # 图像捕捉失败不影响主要结果
                pass
            
        except TimeoutException:
            result["error"] = f"Execution timeout ({timeout}s)"
            
        except Exception as e:
            result["error"] = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
            result["output"] = stdout_capture.getvalue()
            
        finally:
            # 确保取消超时
            if hasattr(signal, 'SIGALRM'):
                signal.alarm(0)
            
            result["execution_time"] = time.time() - start_time
        
        return result
    
    def verify_with_code(self, hypothesis: str, test_cases: list, 
                        verification_code: str) -> Dict[str, Any]:
        """
        使用代码验证假设
        
        Args:
            hypothesis: 假设描述
            test_cases: 测试用例列表
            verification_code: 验证代码
            
        Returns:
            包含验证结果的字典
        """
        try:
            results = []
            all_passed = True
            
            for i, test_case in enumerate(test_cases):
                # 构建完整代码
                full_code = f"""
test_case = {test_case}
{verification_code}
result = verify(test_case) if 'verify' in dir() else None
"""
                # 执行验证
                exec_result = self.execute_python_code(full_code, timeout=10)
                
                if exec_result["success"]:
                    passed = exec_result.get("result") == "True"
                    results.append({
                        "test_case": test_case,
                        "passed": passed,
                        "output": exec_result["output"]
                    })
                    if not passed:
                        all_passed = False
                else:
                    results.append({
                        "test_case": test_case,
                        "passed": False,
                        "error": exec_result["error"]
                    })
                    all_passed = False
            
            return {
                "success": True,
                "hypothesis": hypothesis,
                "total_tests": len(test_cases),
                "passed_tests": sum(1 for r in results if r.get("passed", False)),
                "all_passed": all_passed,
                "results": results
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def run_numerical_simulation(self, model_code: str, 
                                 parameters: dict,
                                 iterations: int) -> Dict[str, Any]:
        """
        运行数值模拟
        
        Args:
            model_code: 模型代码（包含simulate函数）
            parameters: 参数字典
            iterations: 迭代次数
            
        Returns:
            包含模拟结果的字典
        """
        try:
            # 构建完整代码
            full_code = f"""
import numpy as np
parameters = {parameters}
iterations = {iterations}

{model_code}

# 运行模拟
if 'simulate' in dir():
    results = simulate(parameters, iterations)
else:
    results = None
"""
            # 执行模拟
            exec_result = self.execute_python_code(full_code, timeout=60)
            
            if exec_result["success"]:
                return {
                    "success": True,
                    "parameters": parameters,
                    "iterations": iterations,
                    "output": exec_result["output"],
                    "execution_time": exec_result["execution_time"]
                }
            else:
                return {
                    "success": False,
                    "error": exec_result["error"]
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Function Call 接口定义
CODE_EXECUTOR_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "execute_python_code",
            "description": "执行Python代码，支持numpy、sympy、matplotlib等数学库",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "Python代码字符串"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "超时时间（秒）",
                        "default": 30
                    }
                },
                "required": ["code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "verify_with_code",
            "description": "使用代码验证数学假设，对多个测试用例进行验证",
            "parameters": {
                "type": "object",
                "properties": {
                    "hypothesis": {
                        "type": "string",
                        "description": "假设描述"
                    },
                    "test_cases": {
                        "type": "array",
                        "description": "测试用例列表",
                        "items": {"type": "object"}
                    },
                    "verification_code": {
                        "type": "string",
                        "description": "验证代码，必须定义verify(test_case)函数"
                    }
                },
                "required": ["hypothesis", "test_cases", "verification_code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_numerical_simulation",
            "description": "运行数值模拟，执行迭代计算",
            "parameters": {
                "type": "object",
                "properties": {
                    "model_code": {
                        "type": "string",
                        "description": "模型代码，必须定义simulate(parameters, iterations)函数"
                    },
                    "parameters": {
                        "type": "object",
                        "description": "模拟参数字典"
                    },
                    "iterations": {
                        "type": "integer",
                        "description": "迭代次数"
                    }
                },
                "required": ["model_code", "parameters", "iterations"]
            }
        }
    }
]
