"""
MathX 数学工具集成模块
整合所有数学工具，提供统一的Function Call接口
"""

from .sympy_tool import SymPyTool, SYMPY_TOOLS
from .scipy_tool import SciPyTool, SCIPY_TOOLS
from .cvxpy_tool import CVXPYTool, CVXPY_TOOLS
from .matplotlib_tool import MatplotlibTool, MATPLOTLIB_TOOLS
from .code_executor import CodeExecutor, CODE_EXECUTOR_TOOLS


class MathToolkit:
    """数学工具集"""
    
    def __init__(self):
        """初始化所有工具"""
        self.sympy = SymPyTool()
        self.scipy = SciPyTool()
        self.cvxpy = CVXPYTool()
        self.matplotlib = MatplotlibTool()
        self.code_executor = CodeExecutor()
    
    def get_all_tools(self):
        """
        获取所有工具的Function Call定义
        
        Returns:
            所有工具定义的列表
        """
        return (
            SYMPY_TOOLS +
            SCIPY_TOOLS +
            CVXPY_TOOLS +
            MATPLOTLIB_TOOLS +
            CODE_EXECUTOR_TOOLS
        )
    
    def execute_tool(self, tool_name: str, **kwargs):
        """
        执行指定工具
        
        Args:
            tool_name: 工具名称
            **kwargs: 工具参数
            
        Returns:
            工具执行结果
        """
        # SymPy工具
        if tool_name == "simplify_expression":
            return self.sympy.simplify_expression(**kwargs)
        elif tool_name == "compute_derivative":
            return self.sympy.compute_derivative(**kwargs)
        elif tool_name == "compute_integral":
            return self.sympy.compute_integral(**kwargs)
        elif tool_name == "solve_equation":
            return self.sympy.solve_equation(**kwargs)
        elif tool_name == "compute_limit":
            return self.sympy.compute_limit(**kwargs)
        elif tool_name == "matrix_operation":
            return self.sympy.matrix_operation(**kwargs)
        
        # SciPy工具
        elif tool_name == "numerical_integrate":
            return self.scipy.numerical_integrate(**kwargs)
        elif tool_name == "optimize_function":
            return self.scipy.optimize_function(**kwargs)
        elif tool_name == "curve_fit":
            return self.scipy.curve_fit(**kwargs)
        elif tool_name == "solve_ode":
            return self.scipy.solve_ode(**kwargs)
        elif tool_name == "statistical_analysis":
            return self.scipy.statistical_analysis(**kwargs)
        
        # CVXPY工具
        elif tool_name == "solve_linear_program":
            return self.cvxpy.solve_linear_program(**kwargs)
        elif tool_name == "solve_quadratic_program":
            return self.cvxpy.solve_quadratic_program(**kwargs)
        
        # Matplotlib工具
        elif tool_name == "plot_function":
            return self.matplotlib.plot_function(**kwargs)
        elif tool_name == "plot_scatter":
            return self.matplotlib.plot_scatter(**kwargs)
        elif tool_name == "plot_multiple_functions":
            return self.matplotlib.plot_multiple_functions(**kwargs)
        
        # 代码执行器
        elif tool_name == "execute_python_code":
            return self.code_executor.execute_python_code(**kwargs)
        elif tool_name == "verify_with_code":
            return self.code_executor.verify_with_code(**kwargs)
        elif tool_name == "run_numerical_simulation":
            return self.code_executor.run_numerical_simulation(**kwargs)
        
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}"
            }


# 工具分类
TOOL_CATEGORIES = {
    "symbolic_computation": {
        "name": "符号计算 (SymPy)",
        "tools": ["simplify_expression", "compute_derivative", "compute_integral", 
                 "solve_equation", "compute_limit", "matrix_operation"],
        "description": "代数运算、微积分、方程求解、矩阵计算"
    },
    "numerical_computation": {
        "name": "数值计算 (SciPy)",
        "tools": ["numerical_integrate", "optimize_function", "curve_fit", 
                 "solve_ode", "statistical_analysis"],
        "description": "数值优化、积分、微分方程求解、统计分析"
    },
    "optimization": {
        "name": "优化求解 (CVXPY)",
        "tools": ["solve_linear_program", "solve_quadratic_program"],
        "description": "线性规划、二次规划、凸优化"
    },
    "visualization": {
        "name": "可视化 (Matplotlib)",
        "tools": ["plot_function", "plot_scatter", "plot_multiple_functions"],
        "description": "函数绘图、数据可视化"
    },
    "code_execution": {
        "name": "代码执行",
        "tools": ["execute_python_code", "verify_with_code", "run_numerical_simulation"],
        "description": "Python代码执行、数值验证、模拟计算"
    }
}


__all__ = [
    'MathToolkit',
    'SymPyTool',
    'SciPyTool',
    'CVXPYTool',
    'MatplotlibTool',
    'CodeExecutor',
    'TOOL_CATEGORIES'
]
