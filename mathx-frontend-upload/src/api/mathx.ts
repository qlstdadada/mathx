/**
 * MathX API 客户端
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export interface SolveRequest {
  problem: string
  max_iterations?: number
  provider?: 'deepseek' | 'openai' | 'claude'
  enable_thinking?: boolean  // 是否使用思考模型（如deepseek-reasoner）
}

export interface ToolCall {
  tool: string
  arguments: any
  result: any
}

export interface SolveResponse {
  success: boolean
  answer?: string
  thinking?: string  // 模型的思考过程（COT）
  error?: string
  iterations?: number
  tool_calls?: ToolCall[]
}

/**
 * 求解数学问题
 */
export async function solveProblem(request: SolveRequest): Promise<SolveResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/solve`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    })

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }

    return await response.json()
  } catch (error) {
    console.error('API调用失败:', error)
    return {
      success: false,
      error: error instanceof Error ? error.message : '未知错误'
    }
  }
}

/**
 * WebSocket 流式求解
 */
export class MathXWebSocket {
  private ws: WebSocket | null = null
  private url: string
  private messageCallback: ((data: any) => void) | null = null

  constructor() {
    this.url = API_BASE_URL.replace('http', 'ws') + '/ws/solve'
  }

  // 先设置回调，再连接
  onMessage(callback: (data: any) => void) {
    console.log('设置消息回调')
    this.messageCallback = callback
  }

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      console.log('WebSocket开始连接:', this.url)
      this.ws = new WebSocket(this.url)

      this.ws.onopen = () => {
        console.log('WebSocket已连接')
        resolve()
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket错误:', error)
        reject(error)
      }

      // 在连接时设置onmessage
      this.ws.onmessage = (event) => {
        console.log('WebSocket收到消息:', event.data)
        try {
          const data = JSON.parse(event.data)
          console.log('解析后的数据:', data)
          if (this.messageCallback) {
            this.messageCallback(data)
          } else {
            console.error('消息回调未设置！')
          }
        } catch (e) {
          console.error('解析消息失败:', e)
        }
      }
    })
  }

  send(request: SolveRequest) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      console.log('发送WebSocket消息:', request)
      this.ws.send(JSON.stringify(request))
    } else {
      throw new Error('WebSocket未连接')
    }
  }

  close() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }
}

/**
 * 获取所有可用工具
 */
export async function getTools() {
  try {
    const response = await fetch(`${API_BASE_URL}/api/tools`)
    return await response.json()
  } catch (error) {
    console.error('获取工具列表失败:', error)
    return { total: 0, tools: [] }
  }
}

/**
 * 健康检查
 */
export async function healthCheck(): Promise<boolean> {
  try {
    const response = await fetch(`${API_BASE_URL}/health`)
    const data = await response.json()
    return data.status === 'healthy'
  } catch (error) {
    return false
  }
}
