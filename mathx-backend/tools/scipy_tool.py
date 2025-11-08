"""
SciPy 数值计算工具
提供数值优化、积分、微分方程求解等功能
"""

import numpy as np
from scipy import optimize, integrate, interpolate, stats
from scipy.integrate import odeint, solve_ivp
from typing import List, Dict, Any, Optional, Callable
import json


class SciPyTool:
    """SciPy数值计算工具类"""
    
    def numerical_integrate(self, function_str: str, lower: float, upper: float, 
                           method: str = "quad") -> Dict[str, Any]:
        """
        数值积分
        
        Args:
            function_str: 函数表达式字符串，如 "np.sin(x)"
            lower: 积分下限
            upper: 积分上限
            method: 积分方法 "quad"(自适应) 或 "fixed_quad"(固定点)
            
        Returns:
            包含积分结果的字典
        """
        try:
            # 创建函数
            func = eval(f"lambda x: {function_str}", {"np": np, "numpy": np})
            
            if method == "quad":
                result, error = integrate.quad(func, lower, upper)
            elif method == "fixed_quad":
                result, _ = integrate.fixed_quad(func, lower, upper)
                error = None
            else:
                raise ValueError(f"Unknown method: {method}")
            
            return {
                "success": True,
                "function": function_str,
                "bounds": [lower, upper],
                "method": method,
                "result": float(result),
                "error_estimate": float(error) if error else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def optimize_function(self, objective: str, x0: List[float], 
                         method: str = "BFGS", 
                         bounds: Optional[List[tuple]] = None) -> Dict[str, Any]:
        """
        函数优化（最小化）
        
        Args:
            objective: 目标函数字符串，如 "x[0]**2 + x[1]**2"
            x0: 初始点
            method: 优化方法 "BFGS", "Nelder-Mead", "Powell" 等
            bounds: 变量边界 [(min1, max1), (min2, max2), ...]
            
        Returns:
            包含优化结果的字典
        """
        try:
            # 创建目标函数
            obj_func = eval(f"lambda x: {objective}", {"np": np, "numpy": np})
            
            # 执行优化
            result = optimize.minimize(
                obj_func, 
                x0, 
                method=method,
                bounds=bounds
            )
            
            return {
                "success": result.success,
                "objective": objective,
                "method": method,
                "x0": x0,
                "optimal_x": result.x.tolist(),
                "optimal_value": float(result.fun),
                "iterations": int(result.nit) if hasattr(result, 'nit') else None,
                "message": result.message
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def curve_fit(self, x_data: List[float], y_data: List[float], 
                 model: str, params_init: Optional[List[float]] = None) -> Dict[str, Any]:
        """
        曲线拟合
        
        Args:
            x_data: x数据点
            y_data: y数据点
            model: 模型函数，如 "a * x + b" (参数名为 a, b, ...)
            params_init: 参数初始值（可选）
            
        Returns:
            包含拟合结果的字典
        """
        try:
            # 提取参数名
            import re
            param_names = sorted(set(re.findall(r'\b[a-z]\b', model)))
            
            # 创建模型函数
            param_str = ', '.join(param_names)
            func_str = f"lambda x, {param_str}: {model}"
            model_func = eval(func_str, {"np": np, "numpy": np})
            
            # 执行拟合
            x_arr = np.array(x_data)
            y_arr = np.array(y_data)
            
            if params_init:
                popt, pcov = optimize.curve_fit(model_func, x_arr, y_arr, p0=params_init)
            else:
                popt, pcov = optimize.curve_fit(model_func, x_arr, y_arr)
            
            # 计算R²
            residuals = y_arr - model_func(x_arr, *popt)
            ss_res = np.sum(residuals**2)
            ss_tot = np.sum((y_arr - np.mean(y_arr))**2)
            r_squared = 1 - (ss_res / ss_tot)
            
            return {
                "success": True,
                "model": model,
                "parameters": {name: float(val) for name, val in zip(param_names, popt)},
                "covariance": pcov.tolist(),
                "r_squared": float(r_squared),
                "fitted_values": model_func(x_arr, *popt).tolist()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def solve_ode(self, equation: str, initial_conditions: List[float],
                 t_span: tuple, t_points: int = 100) -> Dict[str, Any]:
        """
        求解常微分方程（ODE）
        
        Args:
            equation: 微分方程右侧，如 "[-0.5*y[0]]" (dy/dt = -0.5*y)
            initial_conditions: 初始条件
            t_span: 时间范围 (t_start, t_end)
            t_points: 求解点数量
            
        Returns:
            包含数值解的字典
        """
        try:
            # 创建微分方程函数
            ode_func = eval(f"lambda t, y: {equation}", {"np": np, "numpy": np})
            
            # 生成时间点
            t_eval = np.linspace(t_span[0], t_span[1], t_points)
            
            # 求解ODE
            sol = solve_ivp(
                ode_func,
                t_span,
                initial_conditions,
                t_eval=t_eval,
                method='RK45'
            )
            
            return {
                "success": sol.success,
                "equation": equation,
                "initial_conditions": initial_conditions,
                "t_span": t_span,
                "t_values": sol.t.tolist(),
                "y_values": sol.y.tolist(),
                "message": sol.message
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def statistical_analysis(self, data: List[float], 
                           analysis_type: str,
                           **kwargs) -> Dict[str, Any]:
        """
        统计分析
        
        Args:
            data: 数据列表
            analysis_type: 分析类型 "describe"(描述统计), "ttest"(t检验),
                          "normality"(正态性检验), "correlation"(相关性)
            **kwargs: 额外参数
            
        Returns:
            包含统计结果的字典
        """
        try:
            arr = np.array(data)
            
            if analysis_type == "describe":
                result = stats.describe(arr)
                return {
                    "success": True,
                    "type": "descriptive_statistics",
                    "count": int(result.nobs),
                    "mean": float(result.mean),
                    "variance": float(result.variance),
                    "skewness": float(result.skewness),
                    "kurtosis": float(result.kurtosis),
                    "min": float(result.minmax[0]),
                    "max": float(result.minmax[1])
                }
            
            elif analysis_type == "ttest":
                popmean = kwargs.get("popmean", 0)
                result = stats.ttest_1samp(arr, popmean)
                return {
                    "success": True,
                    "type": "one_sample_ttest",
                    "statistic": float(result.statistic),
                    "pvalue": float(result.pvalue),
                    "popmean": popmean
                }
            
            elif analysis_type == "normality":
                statistic, pvalue = stats.normaltest(arr)
                return {
                    "success": True,
                    "type": "normality_test",
                    "statistic": float(statistic),
                    "pvalue": float(pvalue),
                    "is_normal": pvalue > 0.05
                }
            
            elif analysis_type == "correlation":
                data2 = kwargs.get("data2")
                if data2 is None:
                    raise ValueError("data2 is required for correlation")
                arr2 = np.array(data2)
                corr, pvalue = stats.pearsonr(arr, arr2)
                return {
                    "success": True,
                    "type": "correlation",
                    "correlation": float(corr),
                    "pvalue": float(pvalue)
                }
            
            else:
                raise ValueError(f"Unknown analysis type: {analysis_type}")
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Function Call 接口定义
SCIPY_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "numerical_integrate",
            "description": "数值积分，计算定积分的近似值",
            "parameters": {
                "type": "object",
                "properties": {
                    "function_str": {
                        "type": "string",
                        "description": "函数表达式，使用numpy函数，如 'np.sin(x)' 或 'x**2'"
                    },
                    "lower": {
                        "type": "number",
                        "description": "积分下限"
                    },
                    "upper": {
                        "type": "number",
                        "description": "积分上限"
                    },
                    "method": {
                        "type": "string",
                        "description": "积分方法",
                        "enum": ["quad", "fixed_quad"],
                        "default": "quad"
                    }
                },
                "required": ["function_str", "lower", "upper"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "optimize_function",
            "description": "函数优化，寻找函数的最小值",
            "parameters": {
                "type": "object",
                "properties": {
                    "objective": {
                        "type": "string",
                        "description": "目标函数，x为数组，如 'x[0]**2 + x[1]**2'"
                    },
                    "x0": {
                        "type": "array",
                        "description": "初始点",
                        "items": {"type": "number"}
                    },
                    "method": {
                        "type": "string",
                        "description": "优化方法",
                        "enum": ["BFGS", "Nelder-Mead", "Powell", "CG"],
                        "default": "BFGS"
                    },
                    "bounds": {
                        "type": "array",
                        "description": "变量边界，如 [[0, 10], [0, 10]]",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    }
                },
                "required": ["objective", "x0"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "curve_fit",
            "description": "曲线拟合，将数据拟合到指定模型",
            "parameters": {
                "type": "object",
                "properties": {
                    "x_data": {
                        "type": "array",
                        "description": "x数据点",
                        "items": {"type": "number"}
                    },
                    "y_data": {
                        "type": "array",
                        "description": "y数据点",
                        "items": {"type": "number"}
                    },
                    "model": {
                        "type": "string",
                        "description": "模型函数，如 'a*x + b' 或 'a*np.exp(b*x)'"
                    },
                    "params_init": {
                        "type": "array",
                        "description": "参数初始值（可选）",
                        "items": {"type": "number"}
                    }
                },
                "required": ["x_data", "y_data", "model"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "solve_ode",
            "description": "求解常微分方程（ODE）",
            "parameters": {
                "type": "object",
                "properties": {
                    "equation": {
                        "type": "string",
                        "description": "微分方程右侧，y为状态数组，如 '[-0.5*y[0]]'"
                    },
                    "initial_conditions": {
                        "type": "array",
                        "description": "初始条件",
                        "items": {"type": "number"}
                    },
                    "t_span": {
                        "type": "array",
                        "description": "时间范围 [t_start, t_end]",
                        "items": {"type": "number"}
                    },
                    "t_points": {
                        "type": "integer",
                        "description": "求解点数量",
                        "default": 100
                    }
                },
                "required": ["equation", "initial_conditions", "t_span"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "statistical_analysis",
            "description": "统计分析，包括描述统计、t检验、正态性检验等",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {
                        "type": "array",
                        "description": "数据列表",
                        "items": {"type": "number"}
                    },
                    "analysis_type": {
                        "type": "string",
                        "description": "分析类型",
                        "enum": ["describe", "ttest", "normality", "correlation"]
                    },
                    "popmean": {
                        "type": "number",
                        "description": "总体均值（用于ttest）"
                    },
                    "data2": {
                        "type": "array",
                        "description": "第二组数据（用于correlation）",
                        "items": {"type": "number"}
                    }
                },
                "required": ["data", "analysis_type"]
            }
        }
    }
]
