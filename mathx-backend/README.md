# MathX 后端系统

## 概述

MathX 后端基于 **ReAct (Reasoning + Acting)** 框架实现，支持 GPT-4、DeepSeek、Claude 三种大模型，提供完整的数学问题求解能力。

## 系统架构

```
mathx-backend/
├── llm/                    # 大模型客户端
│   ├── config.py          # 配置管理
│   ├── openai_client.py   # OpenAI客户端
│   ├── deepseek_client.py # DeepSeek客户端
│   ├── claude_client.py   # Claude客户端
│   └── llm_manager.py     # 统一管理器
├── prompts/               # 提示词
│   └── system_prompt.py   # 系统提示词
├── tools/                 # 数学工具（19个）
│   ├── sympy_tool.py     # 符号计算
│   ├── scipy_tool.py     # 数值计算
│   ├── cvxpy_tool.py     # 优化
│   ├── matplotlib_tool.py # 可视化
│   └── code_executor.py  # 代码执行
└── agent/                # Agent执行器
    └── agent_executor.py # ReAct循环实现
```

## 快速开始

### 1. 安装依赖

```bash
cd mathx-backend
py -m pip install -r requirements.txt
```

### 2. 配置API密钥

复制 `.env.example` 为 `.env`：

```bash
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac
```

编辑 `.env` 文件，填入你的API密钥：

```env
# 至少配置一个
OPENAI_API_KEY=sk-xxxxx
# 或
DEEPSEEK_API_KEY=sk-xxxxx
# 或
ANTHROPIC_API_KEY=sk-ant-xxxxx

# 设置默认使用的模型
DEFAULT_PROVIDER=openai
```

### 3. 运行示例

```bash
py example_agent.py
```

## 使用方法

### 基础用法

```python
from agent import MathAgent

# 创建Agent
agent = MathAgent(provider="openai", enable_thinking=True)

# 求解问题
result = agent.solve("求解方程 x^2 - 4 = 0")

if result["success"]:
    print(result["answer"])
else:
    print(result["error"])
```

### 支持的大模型

#### 1. OpenAI GPT-4

```python
agent = MathAgent(provider="openai")
```

**特点**：
- 最强推理能力
- 支持thinking模式
- Function Calling成熟稳定

#### 2. DeepSeek

```python
agent = MathAgent(provider="deepseek")
```

**特点**：
- 性价比高
- API兼容OpenAI格式
- 支持Function Calling

#### 3. Claude 3.7

```python
agent = MathAgent(provider="claude")
```

**特点**：
- 推理能力强
- 长上下文支持（200K tokens）
- Tool Use功能完善

### 切换模型

```python
from llm import LLMManager

llm = LLMManager(provider="openai")
llm.switch_provider("deepseek")  # 切换到DeepSeek
```

## 核心功能

### 1. ReAct 循环

Agent 遵循 **Thought → Action → Observation → Reflection** 循环：

```
1. Thought (思考)
   ↓
2. Action (选择并调用工具)
   ↓
3. Observation (观察工具结果)
   ↓
4. Reflection (评估结果，决定下一步)
   ↓
5. 重复或终止
```

### 2. 19个数学工具

| 类别 | 工具名称 | 功能 |
|-----|---------|------|
| **符号计算** | simplify_expression | 化简表达式 |
| | compute_derivative | 求导数 |
| | compute_integral | 计算积分 |
| | solve_equation | 解方程 |
| | compute_limit | 计算极限 |
| | matrix_operation | 矩阵运算 |
| **数值计算** | numerical_integrate | 数值积分 |
| | optimize_function | 函数优化 |
| | curve_fit | 曲线拟合 |
| | solve_ode | 求解ODE |
| | statistical_analysis | 统计分析 |
| **优化** | solve_linear_program | 线性规划 |
| | solve_quadratic_program | 二次规划 |
| **可视化** | plot_function | 绘制函数 |
| | plot_scatter | 散点图 |
| | plot_multiple_functions | 多函数对比 |
| **代码执行** | execute_python_code | 执行代码 |
| | verify_with_code | 验证假设 |
| | run_numerical_simulation | 数值模拟 |

### 3. Thinking模式

启用思考模式，Agent会在回答前展示详细推理过程：

```python
agent = MathAgent(enable_thinking=True)
```

输出示例：
```
<thinking>
1. 问题分析：这是一个二次方程问题
2. 策略制定：使用 solve_equation 工具
3. 预期结果：应该有两个解
</thinking>

[然后调用工具并给出答案]
```

## 高级功能

### 1. 流式输出

```python
from llm import LLMManager

llm = LLMManager()
for chunk in llm.chat(messages, tools, stream=True):
    print(chunk["content"], end="")
```

### 2. 自定义迭代次数

```python
result = agent.solve(problem, max_iterations=30)
```

### 3. 查看工具调用历史

```python
result = agent.solve(problem)
for tool_call in result["tool_calls"]:
    print(f"Tool: {tool_call['tool']}")
    print(f"Args: {tool_call['arguments']}")
    print(f"Result: {tool_call['result']}")
```

### 4. 重置对话

```python
agent.reset()  # 清空对话历史
```

## 示例

### 示例1：求解方程并可视化

```python
agent = MathAgent()
result = agent.solve("""
求解方程 x^2 - 4 = 0，并绘制函数图像验证
""")
```

### 示例2：微积分问题

```python
result = agent.solve("""
对函数 f(x) = x^3 + 2x^2 + x:
1. 求一阶导数
2. 求二阶导数
3. 计算定积分从0到1
""")
```

### 示例3：优化问题

```python
result = agent.solve("""
求函数 f(x,y) = x^2 + y^2 + 2x - 4y + 5 的最小值点
""")
```

### 示例4：统计分析

```python
result = agent.solve("""
给定数据 [1,2,3,4,5,6,7,8,9,10]，进行：
1. 描述统计
2. 正态性检验
3. 绘制直方图
""")
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|-------|------|--------|
| OPENAI_API_KEY | OpenAI API密钥 | - |
| OPENAI_MODEL | OpenAI模型 | gpt-4o |
| DEEPSEEK_API_KEY | DeepSeek API密钥 | - |
| DEEPSEEK_MODEL | DeepSeek模型 | deepseek-chat |
| ANTHROPIC_API_KEY | Anthropic API密钥 | - |
| ANTHROPIC_MODEL | Claude模型 | claude-3-7-sonnet-20250219 |
| DEFAULT_PROVIDER | 默认提供商 | openai |
| MAX_ITERATIONS | 最大迭代次数 | 20 |
| ENABLE_THINKING | 启用思考模式 | true |

## API密钥获取

### OpenAI
1. 访问：https://platform.openai.com/api-keys
2. 创建API密钥
3. 费用：按token计费

### DeepSeek
1. 访问：https://platform.deepseek.com/
2. 注册并获取API密钥
3. 费用：性价比高，比OpenAI便宜

### Anthropic Claude
1. 访问：https://console.anthropic.com/
2. 申请API访问
3. 费用：按token计费

## 注意事项

1. **API密钥安全**：不要提交 `.env` 文件到版本控制
2. **费用控制**：设置合理的 `MAX_ITERATIONS` 避免过多API调用
3. **超时设置**：工具执行有30秒超时限制
4. **网络要求**：需要能访问对应的API服务

## 故障排除

### 问题1：ImportError

```bash
# 确保安装了所有依赖
py -m pip install -r requirements.txt
```

### 问题2：API密钥错误

```bash
# 检查 .env 文件是否存在且配置正确
# 确保API密钥有效
```

### 问题3：工具执行失败

查看工具返回的错误信息，通常是参数格式问题。

## 开发

### 添加新工具

1. 在 `tools/` 创建新工具文件
2. 定义工具类和Function Call接口
3. 在 `agent_executor.py` 的 `_execute_tool` 中注册

### 修改系统提示词

编辑 `prompts/system_prompt.py`

### 自定义LLM

实现 `BaseLLMClient` 接口，添加到 `llm_manager.py`

## 技术栈

- **Python 3.13**
- **OpenAI SDK 1.54.0** - GPT-4 / DeepSeek
- **Anthropic SDK 0.39.0** - Claude
- **数学库**：SymPy, NumPy, SciPy, CVXPY, Matplotlib

## 许可证

MIT License

## 贡献

欢迎提交Issue和PR！

---

**MathX - 让数学求解变得简单** 🎯
