"""
MathX FastAPI 服务器
提供HTTP API给前端调用
"""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import json
import asyncio
from agent import MathAgent
from agent.stream_agent import stream_solve

app = FastAPI(title="MathX API", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # Vue开发服务器
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SolveRequest(BaseModel):
    """求解请求"""
    problem: str
    max_iterations: Optional[int] = 20
    provider: Optional[str] = "deepseek"
    enable_thinking: Optional[bool] = False


class SolveResponse(BaseModel):
    """求解响应"""
    success: bool
    answer: Optional[str] = None
    thinking: Optional[str] = None
    error: Optional[str] = None
    iterations: Optional[int] = None
    tool_calls: Optional[List] = None


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "MathX API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.post("/api/solve", response_model=SolveResponse)
async def solve_problem(request: SolveRequest):
    """
    求解数学问题
    """
    try:
        # 创建Agent
        agent = MathAgent(
            provider=request.provider,
            enable_thinking=request.enable_thinking
        )
        
        # 求解问题
        result = agent.solve(
            problem=request.problem,
            max_iterations=request.max_iterations
        )
        
        return SolveResponse(**result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.websocket("/ws/solve")
async def websocket_solve(websocket: WebSocket):
    """
    WebSocket接口，支持流式输出
    """
    print("WebSocket连接请求...")
    await websocket.accept()
    print("WebSocket已接受")
    
    try:
        while True:
            # 接收前端消息
            print("等待前端消息...")
            data = await websocket.receive_text()
            print(f"收到消息: {data}")
            request_data = json.loads(data)
            
            problem = request_data.get("problem")
            provider = request_data.get("provider", "deepseek")
            enable_thinking = request_data.get("enable_thinking", False)
            max_iterations = request_data.get("max_iterations", 20)
            
            print(f"问题: {problem}")
            print(f"提供商: {provider}, thinking: {enable_thinking}")
            
            if not problem:
                await websocket.send_json({
                    "type": "error",
                    "message": "Problem is required"
                })
                continue
            
            # 发送开始信号
            print("发送开始信号")
            await websocket.send_json({
                "type": "start",
                "message": "开始求解..."
            })
            
            try:
                # 创建Agent
                print("创建Agent...")
                agent = MathAgent(
                    provider=provider,
                    enable_thinking=enable_thinking
                )
                
                # 流式求解问题
                print("开始流式求解...")
                async for event in stream_solve(agent, problem, max_iterations):
                    print(f"发送事件: {event.get('type')}")
                    # 发送每个事件到前端
                    await websocket.send_json(event)
                
                print("求解完成")
                
            except Exception as e:
                print(f"错误: {e}")
                import traceback
                traceback.print_exc()
                await websocket.send_json({
                    "type": "error",
                    "message": str(e)
                })
                
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")


@app.get("/api/tools")
async def list_tools():
    """
    获取所有可用工具列表
    """
    from tools.sympy_tool import SYMPY_TOOLS
    from tools.scipy_tool import SCIPY_TOOLS
    from tools.cvxpy_tool import CVXPY_TOOLS
    from tools.matplotlib_tool import MATPLOTLIB_TOOLS
    from tools.code_executor import CODE_EXECUTOR_TOOLS
    
    all_tools = (
        SYMPY_TOOLS +
        SCIPY_TOOLS +
        CVXPY_TOOLS +
        MATPLOTLIB_TOOLS +
        CODE_EXECUTOR_TOOLS
    )
    
    return {
        "total": len(all_tools),
        "tools": all_tools
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "server:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
