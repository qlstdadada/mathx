"""
CVXPY 凸优化工具
提供凸优化、线性规划等功能
"""

import cvxpy as cp
import numpy as np
from typing import List, Dict, Any, Optional


class CVXPYTool:
    """CVXPY凸优化工具类"""
    
    def solve_linear_program(self, c: List[float], 
                            A_ub: Optional[List[List[float]]] = None,
                            b_ub: Optional[List[float]] = None,
                            A_eq: Optional[List[List[float]]] = None,
                            b_eq: Optional[List[float]] = None,
                            bounds: Optional[List[tuple]] = None) -> Dict[str, Any]:
        """
        求解线性规划问题
        minimize c^T x
        subject to A_ub @ x <= b_ub
                  A_eq @ x == b_eq
                  bounds
        
        Args:
            c: 目标函数系数
            A_ub: 不等式约束系数矩阵
            b_ub: 不等式约束右侧
            A_eq: 等式约束系数矩阵
            b_eq: 等式约束右侧
            bounds: 变量边界 [(min, max), ...]
            
        Returns:
            包含优化结果的字典
        """
        try:
            n = len(c)
            x = cp.Variable(n)
            
            # 目标函数
            objective = cp.Minimize(c @ x)
            
            # 约束条件
            constraints = []
            
            # 不等式约束
            if A_ub is not None and b_ub is not None:
                constraints.append(np.array(A_ub) @ x <= np.array(b_ub))
            
            # 等式约束
            if A_eq is not None and b_eq is not None:
                constraints.append(np.array(A_eq) @ x == np.array(b_eq))
            
            # 边界约束
            if bounds:
                for i, (lb, ub) in enumerate(bounds):
                    if lb is not None:
                        constraints.append(x[i] >= lb)
                    if ub is not None:
                        constraints.append(x[i] <= ub)
            
            # 求解
            prob = cp.Problem(objective, constraints)
            prob.solve()
            
            return {
                "success": prob.status == cp.OPTIMAL,
                "status": prob.status,
                "optimal_value": float(prob.value) if prob.value is not None else None,
                "optimal_x": x.value.tolist() if x.value is not None else None,
                "solve_time": prob.solver_stats.solve_time if hasattr(prob, 'solver_stats') else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def solve_quadratic_program(self, P: List[List[float]], q: List[float],
                               A: Optional[List[List[float]]] = None,
                               b: Optional[List[float]] = None) -> Dict[str, Any]:
        """
        求解二次规划问题
        minimize (1/2)x^T P x + q^T x
        subject to A @ x <= b
        
        Args:
            P: 二次项系数矩阵（必须半正定）
            q: 一次项系数
            A: 约束矩阵
            b: 约束右侧
            
        Returns:
            包含优化结果的字典
        """
        try:
            n = len(q)
            x = cp.Variable(n)
            
            P_matrix = np.array(P)
            
            # 目标函数
            objective = cp.Minimize(0.5 * cp.quad_form(x, P_matrix) + q @ x)
            
            # 约束条件
            constraints = []
            if A is not None and b is not None:
                constraints.append(np.array(A) @ x <= np.array(b))
            
            # 求解
            prob = cp.Problem(objective, constraints)
            prob.solve()
            
            return {
                "success": prob.status == cp.OPTIMAL,
                "status": prob.status,
                "optimal_value": float(prob.value) if prob.value is not None else None,
                "optimal_x": x.value.tolist() if x.value is not None else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Function Call 接口定义
CVXPY_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "solve_linear_program",
            "description": "求解线性规划问题，最小化线性目标函数在线性约束下的值",
            "parameters": {
                "type": "object",
                "properties": {
                    "c": {
                        "type": "array",
                        "description": "目标函数系数向量",
                        "items": {"type": "number"}
                    },
                    "A_ub": {
                        "type": "array",
                        "description": "不等式约束系数矩阵",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    },
                    "b_ub": {
                        "type": "array",
                        "description": "不等式约束右侧向量",
                        "items": {"type": "number"}
                    },
                    "A_eq": {
                        "type": "array",
                        "description": "等式约束系数矩阵",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    },
                    "b_eq": {
                        "type": "array",
                        "description": "等式约束右侧向量",
                        "items": {"type": "number"}
                    },
                    "bounds": {
                        "type": "array",
                        "description": "变量边界，如 [[0, null], [0, 10]]",
                        "items": {
                            "type": "array",
                            "items": {"type": ["number", "null"]}
                        }
                    }
                },
                "required": ["c"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "solve_quadratic_program",
            "description": "求解二次规划问题，最小化二次目标函数在线性约束下的值",
            "parameters": {
                "type": "object",
                "properties": {
                    "P": {
                        "type": "array",
                        "description": "二次项系数矩阵（必须半正定）",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    },
                    "q": {
                        "type": "array",
                        "description": "一次项系数向量",
                        "items": {"type": "number"}
                    },
                    "A": {
                        "type": "array",
                        "description": "约束矩阵",
                        "items": {
                            "type": "array",
                            "items": {"type": "number"}
                        }
                    },
                    "b": {
                        "type": "array",
                        "description": "约束右侧向量",
                        "items": {"type": "number"}
                    }
                },
                "required": ["P", "q"]
            }
        }
    }
]
