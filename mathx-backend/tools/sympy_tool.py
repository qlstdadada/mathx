"""
SymPy 符号计算工具
提供符号运算、微积分、方程求解等功能
"""

import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from typing import List, Dict, Any, Optional
import json


class SymPyTool:
    """SymPy符号计算工具类"""
    
    def __init__(self):
        """初始化符号计算工具"""
        self.transformations = standard_transformations + (implicit_multiplication_application,)
    
    def simplify_expression(self, expression: str) -> Dict[str, Any]:
        """
        化简数学表达式
        
        Args:
            expression: 数学表达式字符串，如 "x**2 + 2*x + 1"
            
        Returns:
            包含化简结果的字典
        """
        try:
            expr = parse_expr(expression, transformations=self.transformations)
            simplified = sp.simplify(expr)
            
            return {
                "success": True,
                "original": str(expr),
                "simplified": str(simplified),
                "latex": sp.latex(simplified)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def compute_derivative(self, expression: str, variable: str, order: int = 1) -> Dict[str, Any]:
        """
        计算导数
        
        Args:
            expression: 数学表达式字符串
            variable: 求导变量，如 "x"
            order: 求导阶数，默认为1
            
        Returns:
            包含导数结果的字典
        """
        try:
            expr = parse_expr(expression, transformations=self.transformations)
            var = sp.Symbol(variable)
            derivative = sp.diff(expr, var, order)
            
            return {
                "success": True,
                "expression": str(expr),
                "variable": variable,
                "order": order,
                "derivative": str(derivative),
                "latex": sp.latex(derivative)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def compute_integral(self, expression: str, variable: str, 
                        lower_bound: Optional[float] = None, 
                        upper_bound: Optional[float] = None) -> Dict[str, Any]:
        """
        计算积分（不定积分或定积分）
        
        Args:
            expression: 被积函数表达式
            variable: 积分变量
            lower_bound: 下限（可选）
            upper_bound: 上限（可选）
            
        Returns:
            包含积分结果的字典
        """
        try:
            expr = parse_expr(expression, transformations=self.transformations)
            var = sp.Symbol(variable)
            
            if lower_bound is not None and upper_bound is not None:
                # 定积分
                result = sp.integrate(expr, (var, lower_bound, upper_bound))
                integral_type = "definite"
            else:
                # 不定积分
                result = sp.integrate(expr, var)
                integral_type = "indefinite"
            
            return {
                "success": True,
                "expression": str(expr),
                "variable": variable,
                "type": integral_type,
                "result": str(result),
                "latex": sp.latex(result),
                "bounds": {
                    "lower": lower_bound,
                    "upper": upper_bound
                } if integral_type == "definite" else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def solve_equation(self, equation: str, variable: str) -> Dict[str, Any]:
        """
        求解方程
        
        Args:
            equation: 方程表达式，如 "x**2 - 4" 或 "x**2 - 4 = 0"
            variable: 未知数
            
        Returns:
            包含解的字典
        """
        try:
            # 处理等式
            if '=' in equation:
                left, right = equation.split('=')
                expr = parse_expr(left, transformations=self.transformations) - parse_expr(right.strip(), transformations=self.transformations)
            else:
                expr = parse_expr(equation, transformations=self.transformations)
            
            var = sp.Symbol(variable)
            solutions = sp.solve(expr, var)
            
            return {
                "success": True,
                "equation": str(expr) + " = 0",
                "variable": variable,
                "solutions": [str(sol) for sol in solutions],
                "solutions_latex": [sp.latex(sol) for sol in solutions],
                "count": len(solutions)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def compute_limit(self, expression: str, variable: str, point: str, 
                     direction: str = "both") -> Dict[str, Any]:
        """
        计算极限
        
        Args:
            expression: 数学表达式
            variable: 变量
            point: 趋近点，如 "0", "oo" (无穷), "-oo"
            direction: 方向 "both"(双侧), "+"(右侧), "-"(左侧)
            
        Returns:
            包含极限结果的字典
        """
        try:
            expr = parse_expr(expression, transformations=self.transformations)
            var = sp.Symbol(variable)
            
            # 处理无穷
            if point.lower() in ['oo', 'inf', 'infinity']:
                pt = sp.oo
            elif point.lower() in ['-oo', '-inf', '-infinity']:
                pt = -sp.oo
            else:
                pt = parse_expr(point, transformations=self.transformations)
            
            # 计算极限
            if direction == "both":
                limit_result = sp.limit(expr, var, pt)
            elif direction == "+":
                limit_result = sp.limit(expr, var, pt, '+')
            elif direction == "-":
                limit_result = sp.limit(expr, var, pt, '-')
            else:
                raise ValueError(f"Invalid direction: {direction}")
            
            return {
                "success": True,
                "expression": str(expr),
                "variable": variable,
                "point": str(pt),
                "direction": direction,
                "limit": str(limit_result),
                "latex": sp.latex(limit_result)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def matrix_operation(self, operation: str, matrix_a: List[List[float]], 
                        matrix_b: Optional[List[List[float]]] = None) -> Dict[str, Any]:
        """
        矩阵运算
        
        Args:
            operation: 操作类型 "inverse"(逆), "transpose"(转置), 
                      "determinant"(行列式), "eigenvalues"(特征值), 
                      "multiply"(乘法), "add"(加法)
            matrix_a: 第一个矩阵
            matrix_b: 第二个矩阵（用于乘法和加法）
            
        Returns:
            包含运算结果的字典
        """
        try:
            mat_a = sp.Matrix(matrix_a)
            
            if operation == "inverse":
                result = mat_a.inv()
                return {
                    "success": True,
                    "operation": "inverse",
                    "result": result.tolist(),
                    "latex": sp.latex(result)
                }
            
            elif operation == "transpose":
                result = mat_a.T
                return {
                    "success": True,
                    "operation": "transpose",
                    "result": result.tolist(),
                    "latex": sp.latex(result)
                }
            
            elif operation == "determinant":
                result = mat_a.det()
                return {
                    "success": True,
                    "operation": "determinant",
                    "result": float(result),
                    "latex": sp.latex(result)
                }
            
            elif operation == "eigenvalues":
                eigenvals = mat_a.eigenvals()
                return {
                    "success": True,
                    "operation": "eigenvalues",
                    "eigenvalues": {str(k): v for k, v in eigenvals.items()},
                    "latex": sp.latex(list(eigenvals.keys()))
                }
            
            elif operation in ["multiply", "add"]:
                if matrix_b is None:
                    raise ValueError(f"matrix_b is required for {operation}")
                
                mat_b = sp.Matrix(matrix_b)
                
                if operation == "multiply":
                    result = mat_a * mat_b
                else:  # add
                    result = mat_a + mat_b
                
                return {
                    "success": True,
                    "operation": operation,
                    "result": result.tolist(),
                    "latex": sp.latex(result)
                }
            
            else:
                raise ValueError(f"Unknown operation: {operation}")
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Function Call 接口定义
SYMPY_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "simplify_expression",
            "description": "化简数学表达式，支持代数式、三角函数、指数对数等",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式字符串，如 'x**2 + 2*x + 1' 或 'sin(x)**2 + cos(x)**2'"
                    }
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compute_derivative",
            "description": "计算函数的导数，支持多阶导数",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式"
                    },
                    "variable": {
                        "type": "string",
                        "description": "求导变量，如 'x'"
                    },
                    "order": {
                        "type": "integer",
                        "description": "求导阶数，默认为1",
                        "default": 1
                    }
                },
                "required": ["expression", "variable"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compute_integral",
            "description": "计算不定积分或定积分",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "被积函数表达式"
                    },
                    "variable": {
                        "type": "string",
                        "description": "积分变量"
                    },
                    "lower_bound": {
                        "type": "number",
                        "description": "定积分下限（可选）"
                    },
                    "upper_bound": {
                        "type": "number",
                        "description": "定积分上限（可选）"
                    }
                },
                "required": ["expression", "variable"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "solve_equation",
            "description": "求解代数方程，支持一元方程和简单的多元方程",
            "parameters": {
                "type": "object",
                "properties": {
                    "equation": {
                        "type": "string",
                        "description": "方程表达式，如 'x**2 - 4 = 0' 或 'x**2 - 4'"
                    },
                    "variable": {
                        "type": "string",
                        "description": "未知数"
                    }
                },
                "required": ["equation", "variable"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compute_limit",
            "description": "计算函数的极限",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式"
                    },
                    "variable": {
                        "type": "string",
                        "description": "变量"
                    },
                    "point": {
                        "type": "string",
                        "description": "趋近点，可以是数字或 'oo'(无穷), '-oo'(负无穷)"
                    },
                    "direction": {
                        "type": "string",
                        "description": "方向：'both'(双侧), '+'(右侧), '-'(左侧)",
                        "enum": ["both", "+", "-"],
                        "default": "both"
                    }
                },
                "required": ["expression", "variable", "point"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "matrix_operation",
            "description": "执行矩阵运算：求逆、转置、行列式、特征值、矩阵乘法和加法",
            "parameters": {
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "description": "操作类型",
                        "enum": ["inverse", "transpose", "determinant", "eigenvalues", "multiply", "add"]
                    },
                    "matrix_a": {
                        "type": "array",
                        "description": "第一个矩阵，二维数组",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    },
                    "matrix_b": {
                        "type": "array",
                        "description": "第二个矩阵（用于乘法和加法），二维数组",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    }
                },
                "required": ["operation", "matrix_a"]
            }
        }
    }
]
