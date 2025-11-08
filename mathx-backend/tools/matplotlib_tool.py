"""
Matplotlib 可视化工具
提供函数绘图、数据可视化等功能
"""

import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端
import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict, Any, Optional
import base64
from io import BytesIO


class MatplotlibTool:
    """Matplotlib可视化工具类"""
    
    def __init__(self):
        """初始化绘图工具"""
        # 设置中文字体支持（如果需要）
        plt.rcParams['font.sans-serif'] = ['Arial']
        plt.rcParams['axes.unicode_minus'] = False
    
    def plot_function(self, expression: str, x_range: tuple, 
                     points: int = 1000,
                     title: Optional[str] = None,
                     xlabel: str = "x",
                     ylabel: str = "y") -> Dict[str, Any]:
        """
        绘制函数图像
        
        Args:
            expression: 函数表达式，如 "np.sin(x)" 或 "x**2"
            x_range: x范围 (min, max)
            points: 采样点数
            title: 图表标题
            xlabel: x轴标签
            ylabel: y轴标签
            
        Returns:
            包含base64编码图像的字典
        """
        try:
            # 生成x值
            x = np.linspace(x_range[0], x_range[1], points)
            
            # 计算y值
            func = eval(f"lambda x: {expression}", {"np": np, "numpy": np})
            y = func(x)
            
            # 创建图表
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.plot(x, y, 'b-', linewidth=2)
            ax.grid(True, alpha=0.3)
            ax.axhline(y=0, color='k', linewidth=0.5)
            ax.axvline(x=0, color='k', linewidth=0.5)
            
            if title:
                ax.set_title(title, fontsize=14)
            ax.set_xlabel(xlabel, fontsize=12)
            ax.set_ylabel(ylabel, fontsize=12)
            
            # 转换为base64
            buf = BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            return {
                "success": True,
                "expression": expression,
                "x_range": x_range,
                "image_base64": img_base64,
                "image_format": "png"
            }
        except Exception as e:
            plt.close('all')
            return {
                "success": False,
                "error": str(e)
            }
    
    def plot_scatter(self, x_data: List[float], y_data: List[float],
                    title: Optional[str] = None,
                    xlabel: str = "x",
                    ylabel: str = "y",
                    color: str = "blue") -> Dict[str, Any]:
        """
        绘制散点图
        
        Args:
            x_data: x数据点
            y_data: y数据点
            title: 图表标题
            xlabel: x轴标签
            ylabel: y轴标签
            color: 点的颜色
            
        Returns:
            包含base64编码图像的字典
        """
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.scatter(x_data, y_data, c=color, alpha=0.6, s=50)
            ax.grid(True, alpha=0.3)
            
            if title:
                ax.set_title(title, fontsize=14)
            ax.set_xlabel(xlabel, fontsize=12)
            ax.set_ylabel(ylabel, fontsize=12)
            
            # 转换为base64
            buf = BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            return {
                "success": True,
                "data_points": len(x_data),
                "image_base64": img_base64,
                "image_format": "png"
            }
        except Exception as e:
            plt.close('all')
            return {
                "success": False,
                "error": str(e)
            }
    
    def plot_multiple_functions(self, expressions: List[str], x_range: tuple,
                               labels: Optional[List[str]] = None,
                               title: Optional[str] = None) -> Dict[str, Any]:
        """
        绘制多个函数图像
        
        Args:
            expressions: 函数表达式列表
            x_range: x范围
            labels: 函数标签列表
            title: 图表标题
            
        Returns:
            包含base64编码图像的字典
        """
        try:
            x = np.linspace(x_range[0], x_range[1], 1000)
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            colors = ['blue', 'red', 'green', 'orange', 'purple']
            
            for i, expr in enumerate(expressions):
                func = eval(f"lambda x: {expr}", {"np": np, "numpy": np})
                y = func(x)
                label = labels[i] if labels and i < len(labels) else f"f{i+1}(x)"
                ax.plot(x, y, color=colors[i % len(colors)], linewidth=2, label=label)
            
            ax.grid(True, alpha=0.3)
            ax.axhline(y=0, color='k', linewidth=0.5)
            ax.axvline(x=0, color='k', linewidth=0.5)
            ax.legend(fontsize=10)
            
            if title:
                ax.set_title(title, fontsize=14)
            ax.set_xlabel("x", fontsize=12)
            ax.set_ylabel("y", fontsize=12)
            
            # 转换为base64
            buf = BytesIO()
            plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
            buf.seek(0)
            img_base64 = base64.b64encode(buf.read()).decode('utf-8')
            plt.close(fig)
            
            return {
                "success": True,
                "functions_count": len(expressions),
                "image_base64": img_base64,
                "image_format": "png"
            }
        except Exception as e:
            plt.close('all')
            return {
                "success": False,
                "error": str(e)
            }


# Function Call 接口定义
MATPLOTLIB_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "plot_function",
            "description": "绘制单个函数的图像",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "函数表达式，使用numpy函数，如 'np.sin(x)' 或 'x**2 + 2*x + 1'"
                    },
                    "x_range": {
                        "type": "array",
                        "description": "x轴范围 [min, max]",
                        "items": {"type": "number"}
                    },
                    "points": {
                        "type": "integer",
                        "description": "采样点数",
                        "default": 1000
                    },
                    "title": {
                        "type": "string",
                        "description": "图表标题"
                    },
                    "xlabel": {
                        "type": "string",
                        "description": "x轴标签",
                        "default": "x"
                    },
                    "ylabel": {
                        "type": "string",
                        "description": "y轴标签",
                        "default": "y"
                    }
                },
                "required": ["expression", "x_range"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plot_scatter",
            "description": "绘制散点图",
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
                    "title": {
                        "type": "string",
                        "description": "图表标题"
                    },
                    "xlabel": {
                        "type": "string",
                        "description": "x轴标签",
                        "default": "x"
                    },
                    "ylabel": {
                        "type": "string",
                        "description": "y轴标签",
                        "default": "y"
                    },
                    "color": {
                        "type": "string",
                        "description": "点的颜色",
                        "default": "blue"
                    }
                },
                "required": ["x_data", "y_data"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "plot_multiple_functions",
            "description": "在同一图表中绘制多个函数",
            "parameters": {
                "type": "object",
                "properties": {
                    "expressions": {
                        "type": "array",
                        "description": "函数表达式列表",
                        "items": {"type": "string"}
                    },
                    "x_range": {
                        "type": "array",
                        "description": "x轴范围 [min, max]",
                        "items": {"type": "number"}
                    },
                    "labels": {
                        "type": "array",
                        "description": "函数标签列表",
                        "items": {"type": "string"}
                    },
                    "title": {
                        "type": "string",
                        "description": "图表标题"
                    }
                },
                "required": ["expressions", "x_range"]
            }
        }
    }
]
