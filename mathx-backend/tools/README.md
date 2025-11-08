# MathX 数学工具系统

## 概述

MathX 数学工具系统为 AI Agent 提供了完整的数学计算能力，支持符号计算、数值计算、优化求解、可视化和代码执行。所有工具都提供标准的 Function Call 接口，可直接被大模型调用。

## 工具列表

### 1. SymPy - 符号计算工具 (6个函数)

**功能**: 代数运算、微积分、方程求解、矩阵计算

- `simplify_expression` - 化简数学表达式
- `compute_derivative` - 计算导数（支持多阶）
- `compute_integral` - 计算积分（不定积分/定积分）
- `solve_equation` - 求解代数方程
- `compute_limit` - 计算极限
- `matrix_operation` - 矩阵运算（逆、转置、行列式、特征值等）

### 2. SciPy - 数值计算工具 (5个函数)

**功能**: 数值优化、积分、微分方程、统计分析

- `numerical_integrate` - 数值积分
- `optimize_function` - 函数优化（最小化）
- `curve_fit` - 曲线拟合
- `solve_ode` - 求解常微分方程
- `statistical_analysis` - 统计分析

### 3. CVXPY - 优化求解工具 (2个函数)

**功能**: 凸优化、线性规划、二次规划

- `solve_linear_program` - 线性规划
- `solve_quadratic_program` - 二次规划

### 4. Matplotlib - 可视化工具 (3个函数)

**功能**: 函数绘图、数据可视化

- `plot_function` - 绘制单个函数图像
- `plot_scatter` - 绘制散点图
- `plot_multiple_functions` - 绘制多个函数对比图

### 5. CodeExecutor - 代码执行器 (3个函数)

**功能**: Python代码执行、数值验证、模拟计算

- `execute_python_code` - 执行Python代码
- `verify_with_code` - 验证数学假设
- `run_numerical_simulation` - 运行数值模拟

## 快速开始

### 安装依赖

```bash
cd mathx-backend
pip install -r requirements.txt
```

### 运行测试示例

```bash
cd tools
python examples.py
```

## 使用示例

### 示例 1: 符号计算 - 求解方程

```python
from tools import MathToolkit

toolkit = MathToolkit()

# 求解二次方程 x^2 - 4 = 0
result = toolkit.execute_tool(
    "solve_equation",
    equation="x**2 - 4 = 0",
    variable="x"
)

print(result)
# 输出:
# {
#   "success": True,
#   "equation": "x**2 - 4 = 0",
#   "variable": "x",
#   "solutions": ["-2", "2"],
#   "solutions_latex": ["-2", "2"],
#   "count": 2
# }
```

### 示例 2: 数值计算 - 函数优化

```python
# 最小化 f(x,y) = x^2 + y^2
result = toolkit.execute_tool(
    "optimize_function",
    objective="x[0]**2 + x[1]**2",
    x0=[1.0, 1.0],
    method="BFGS"
)

print(result)
# 输出:
# {
#   "success": True,
#   "optimal_x": [0.0, 0.0],
#   "optimal_value": 0.0,
#   "iterations": 2
# }
```

### 示例 3: 可视化 - 绘制函数

```python
# 绘制 sin(x) 函数
result = toolkit.execute_tool(
    "plot_function",
    expression="np.sin(x)",
    x_range=(-3.14, 3.14),
    title="Sine Function"
)

# result["image_base64"] 包含PNG图像的base64编码
```

### 示例 4: 代码执行 - 验证数学假设

```python
# 验证平方和公式
result = toolkit.execute_tool(
    "verify_with_code",
    hypothesis="1^2 + 2^2 + ... + n^2 = n(n+1)(2n+1)/6",
    test_cases=[{"n": 5}, {"n": 10}, {"n": 100}],
    verification_code="""
def verify(test_case):
    n = test_case['n']
    sum_squares = sum(i**2 for i in range(1, n+1))
    formula = n * (n + 1) * (2 * n + 1) // 6
    return sum_squares == formula
"""
)

print(result)
# 输出:
# {
#   "success": True,
#   "all_passed": True,
#   "total_tests": 3,
#   "passed_tests": 3
# }
```

## Function Call 接口

所有工具都提供标准的 Function Call 接口定义，可以直接传递给大模型：

```python
toolkit = MathToolkit()

# 获取所有工具的定义
all_tools = toolkit.get_all_tools()

# all_tools 是一个列表，包含所有工具的完整定义
# 可以直接用于 OpenAI API 的 tools 参数
```

## 工具调用策略

Agent 应根据问题特征选择合适的工具：

| 问题类型 | 推荐工具 | 示例 |
|---------|---------|------|
| 符号计算 | SymPy | 求导、积分、化简表达式 |
| 数值计算 | SciPy | 数值积分、优化、曲线拟合 |
| 优化问题 | CVXPY | 线性规划、二次规划 |
| 可视化 | Matplotlib | 绘制函数图像 |
| 自定义算法 | CodeExecutor | 编写代码验证猜想 |

## 工具组合使用

复杂问题可以通过组合多个工具解决：

**示例：求解并可视化方程**

1. 使用 SymPy 求解方程得到解析解
2. 使用 Matplotlib 绘制函数图像验证
3. 使用 SciPy 进行数值验证

```python
# Step 1: 符号求解
solution = toolkit.execute_tool(
    "solve_equation",
    equation="x**2 - 2*x - 3 = 0",
    variable="x"
)

# Step 2: 可视化
plot = toolkit.execute_tool(
    "plot_function",
    expression="x**2 - 2*x - 3",
    x_range=(-2, 4)
)

# Step 3: 数值验证
verify_code = f"""
solutions = {solution['solutions']}
equation = lambda x: x**2 - 2*x - 3
errors = [abs(equation(float(sol))) for sol in solutions]
print(f"验证误差: {{errors}}")
all_valid = all(err < 1e-10 for err in errors)
result = all_valid
"""

verification = toolkit.execute_tool(
    "execute_python_code",
    code=verify_code
)
```

## 返回结果格式

所有工具都遵循统一的返回格式：

```python
{
    "success": True/False,      # 执行是否成功
    "result": ...,              # 主要结果
    "error": "...",             # 错误信息（如果失败）
    # ... 其他工具特定的字段
}
```

## 注意事项

### 1. 安全性

- CodeExecutor 在沙箱环境中执行代码
- 限制了文件系统访问
- 设置了执行超时（默认30秒）
- 禁止危险操作（网络请求、系统调用等）

### 2. 性能

- 符号计算适合精确计算
- 数值计算适合大规模数据
- 优化工具适合凸优化问题
- 可视化工具返回base64图像

### 3. 错误处理

- 所有工具都包含完善的错误处理
- 返回结果始终包含 success 字段
- 失败时提供详细的错误信息

## 扩展开发

### 添加新工具

1. 在 `tools/` 目录创建新的工具文件
2. 实现工具类和Function Call定义
3. 在 `__init__.py` 中注册工具
4. 在 `examples.py` 中添加测试用例

### 工具模板

```python
"""
新工具模块
"""

class NewTool:
    def tool_function(self, param: str) -> dict:
        try:
            # 工具实现
            result = ...
            return {
                "success": True,
                "result": result
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

# Function Call 定义
NEW_TOOL_FUNCTIONS = [
    {
        "type": "function",
        "function": {
            "name": "tool_function",
            "description": "工具描述",
            "parameters": {
                "type": "object",
                "properties": {
                    "param": {
                        "type": "string",
                        "description": "参数描述"
                    }
                },
                "required": ["param"]
            }
        }
    }
]
```

## 技术栈

- **SymPy 1.12** - 符号计算
- **NumPy 1.26.3** - 数值数组
- **SciPy 1.12.0** - 科学计算
- **CVXPY 1.4.2** - 凸优化
- **Matplotlib 3.8.2** - 可视化
- **Jupyter-Client 8.6.0** - 代码执行

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

- 项目：MathX 数学求解器
- 开发：无理数工作室
