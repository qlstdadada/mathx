"""
MathX Agent 使用示例
展示如何使用Agent求解数学问题
"""

import os
from agent import MathAgent


def example1_simple_equation():
    """示例1：求解简单方程"""
    print("\n" + "="*60)
    print("示例1：求解方程 x^2 - 4 = 0")
    print("="*60)
    
    agent = MathAgent(provider="openai", enable_thinking=True)
    result = agent.solve("求解方程 x^2 - 4 = 0，并绘制函数图像")
    
    if result["success"]:
        print(f"\n✅ 成功！迭代次数: {result['iterations']}")
        print(f"\n答案:\n{result['answer']}")
        print(f"\n工具调用次数: {len(result['tool_calls'])}")
    else:
        print(f"\n❌ 失败: {result['error']}")


def example2_calculus():
    """示例2：微积分问题"""
    print("\n" + "="*60)
    print("示例2：计算函数的导数和积分")
    print("="*60)
    
    agent = MathAgent(provider="openai")
    result = agent.solve("对于函数 f(x) = x^3 + 2x^2 + x，求：1. 一阶导数 2. 定积分从0到1")
    
    if result["success"]:
        print(f"\n✅ 成功！")
        print(f"\n答案:\n{result['answer']}")
    else:
        print(f"\n❌ 失败: {result['error']}")


def example3_optimization():
    """示例3：优化问题"""
    print("\n" + "="*60)
    print("示例3：函数优化")
    print("="*60)
    
    agent = MathAgent()
    result = agent.solve("求函数 f(x,y) = x^2 + y^2 的最小值点")
    
    if result["success"]:
        print(f"\n✅ 成功！")
        print(f"\n答案:\n{result['answer']}")
    else:
        print(f"\n❌ 失败: {result['error']}")


def example4_code_execution():
    """示例4：使用代码验证数学假设"""
    print("\n" + "="*60)
    print("示例4：验证数学假设")
    print("="*60)
    
    agent = MathAgent()
    problem = """
    验证以下数学公式是否正确：
    1^2 + 2^2 + 3^2 + ... + n^2 = n(n+1)(2n+1)/6
    用代码测试 n=10, 50, 100 的情况
    """
    
    result = agent.solve(problem)
    
    if result["success"]:
        print(f"\n✅ 成功！")
        print(f"\n答案:\n{result['answer']}")
    else:
        print(f"\n❌ 失败: {result['error']}")


def main():
    """运行所有示例"""
    # 检查环境变量
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ 错误：请先设置 OPENAI_API_KEY 环境变量")
        print("在 .env 文件中设置或运行：")
        print("  export OPENAI_API_KEY=your_key_here  # Linux/Mac")
        print("  set OPENAI_API_KEY=your_key_here     # Windows")
        return
    
    print("\n" + "="*60)
    print("MathX Agent 示例程序")
    print("="*60)
    
    try:
        # 运行示例
        example1_simple_equation()
        
        # 可以取消注释运行其他示例
        # example2_calculus()
        # example3_optimization()
        # example4_code_execution()
        
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
