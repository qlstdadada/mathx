import { defineStore } from 'pinia'
import { ref } from 'vue'
import { MathXWebSocket } from '@/api/mathx'

export interface Message {
  id: string
  type: 'user' | 'agent' | 'thinking' | 'tool_call'
  content: string
  timestamp: number
  toolName?: string
  toolStatus?: 'running' | 'completed' | 'failed'
}

// Python表达式转LaTeX
const pythonToLatex = (expr: string): string => {
  let latex = expr
  // 移除numpy前缀
  latex = latex.replace(/np\./g, '')
  // 三角函数
  latex = latex.replace(/\b(sin|cos|tan|arcsin|arccos|arctan)\(/g, '\\$1(')
  // 幂运算
  latex = latex.replace(/\*\*/g, '^')
  // 乘号
  latex = latex.replace(/\*/g, '\\cdot ')
  return `$${latex}$`
}

// 打字机效果函数
const typeWriter = async (message: Message, text: string, speed: number = 10) => {
  const lines = text.split('\n')
  for (const line of lines) {
    for (const char of line) {
      message.content += char
      await new Promise(resolve => setTimeout(resolve, speed))
    }
    message.content += '\n'
  }
}

export const useChatStore = defineStore('chat', () => {
  const messages = ref<Message[]>([])
  const isAgentRunning = ref(false)
  const currentInput = ref('')

  // 添加消息
  const addMessage = (message: Omit<Message, 'id' | 'timestamp'>) => {
    messages.value.push({
      ...message,
      id: Date.now().toString() + Math.random(),
      timestamp: Date.now()
    })
  }

  // 清空消息
  const clearMessages = () => {
    messages.value = []
  }

  // 设置Agent运行状态
  const setAgentRunning = (running: boolean) => {
    isAgentRunning.value = running
  }

  // Agent响应（WebSocket流式）
  const simulateAgentResponse = async (userMessage: string) => {
    isAgentRunning.value = true

    // 添加用户消息
    addMessage({
      type: 'user',
      content: userMessage
    })

    // 添加loading提示
    const loadingMessage = {
      id: Date.now().toString() + Math.random(),
      type: 'agent' as const,
      content: '正在思考中...',
      timestamp: Date.now()
    }
    messages.value.push(loadingMessage)

    try {
      // 创建WebSocket连接
      const ws = new MathXWebSocket()
      let hasReceivedContent = false  // 标记是否已收到内容
      
      // 先设置消息监听器
      ws.onMessage((event) => {
        console.log('===== WebSocket事件 =====', event)
        console.log('事件类型:', event.type)
        console.log('当前消息数:', messages.value.length)

        switch (event.type) {
          case 'start':
            // 开始求解
            break

          case 'thinking_chunk':
            // 流式思考内容（逐字添加）
            const lastThinking = messages.value[messages.value.length - 1]
            if (lastThinking && lastThinking.type === 'thinking') {
              lastThinking.content += event.content
            } else {
              addMessage({
                type: 'thinking',
                content: event.content
              })
            }
            break

          case 'thinking':
            // 思考完成（兼容旧版）
            console.log('添加thinking消息:', event.content)
            addMessage({
              type: 'thinking',
              content: event.content
            })
            console.log('消息数变为:', messages.value.length)
            break

          case 'content_chunk':
            // 流式答案内容（逐字添加）
            const lastAgent = messages.value[messages.value.length - 1]
            
            // 第一次收到内容时，替换掉loading消息
            if (!hasReceivedContent && lastAgent && lastAgent.content === '正在思考中...') {
              lastAgent.content = event.content
              hasReceivedContent = true
            } else if (lastAgent && lastAgent.type === 'agent') {
              lastAgent.content += event.content
            } else {
              addMessage({
                type: 'agent',
                content: event.content
              })
            }
            break

          case 'tool_call_start':
            // 工具调用开始，显示工具名和参数
            console.log('添加tool_call消息:', event.tool)
            let toolDesc = `🔧 **调用工具**: ${event.tool}\n`
            
            // 显示关键参数（数学公式格式）
            if (event.arguments) {
              const args = event.arguments
              if (args.expression) {
                toolDesc += `📝 **表达式**: ${pythonToLatex(args.expression)}\n`
              }
              if (args.equation) {
                toolDesc += `📝 **方程**: ${pythonToLatex(args.equation)}\n`
              }
              if (args.function_str) {
                toolDesc += `📝 **函数**: ${pythonToLatex(args.function_str)}\n`
              }
              if (args.variable) {
                toolDesc += `📌 **变量**: $${args.variable}$\n`
              }
              if (args.lower_bound !== undefined) {
                toolDesc += `📍 **下界**: $${args.lower_bound}$\n`
              }
              if (args.upper_bound !== undefined) {
                toolDesc += `📍 **上界**: $${args.upper_bound}$\n`
              }
            }
            
            addMessage({
              type: 'tool_call',
              content: toolDesc,
              toolName: event.tool,
              toolStatus: 'running'
            })
            console.log('消息数变为:', messages.value.length)
            break

          case 'tool_call_result':
            // 更新工具状态并流式显示结果
            const lastToolCall = messages.value[messages.value.length - 1]
            if (lastToolCall && lastToolCall.type === 'tool_call') {
              lastToolCall.toolStatus = event.result.success ? 'completed' : 'failed'
              
              // 添加工具结果显示
              if (event.result.success) {
                let resultContent = ''
                
                // 特殊处理：可视化工具（Matplotlib）
                if (event.tool.includes('plot') && event.result.image_base64) {
                  resultContent = `![图表](data:image/png;base64,${event.result.image_base64})`
                  lastToolCall.content += '\n\n**结果：**\n' + resultContent
                }
                // 特殊处理：代码执行结果（支持图像和文本）
                else if (event.tool === 'execute_python_code') {
                  lastToolCall.content += '\n\n**结果：**\n'
                  
                  // 如果有图像，显示图像
                  if (event.result.image_base64) {
                    lastToolCall.content += `![可视化结果](data:image/png;base64,${event.result.image_base64})\n\n`
                  }
                  
                  // 显示文本输出
                  if (event.result.output || event.result.result) {
                    resultContent = (event.result.output || event.result.result || '执行成功')
                    lastToolCall.content += '```\n'
                    typeWriter(lastToolCall, resultContent, 5).then(() => {
                      lastToolCall.content += '\n```'
                    })
                  } else if (!event.result.image_base64) {
                    lastToolCall.content += '✅ 执行成功'
                  }
                }
                // 通用格式化（中文语义化显示）
                else {
                  const result = event.result
                  let displayContent = '\n### ✨ 工具返回结果\n\n'
                  
                  // 符号计算结果
                  if (result.result) {
                    displayContent += `📊 **结果**: \`${result.result}\`\n\n`
                  }
                  if (result.latex) {
                    displayContent += `📐 **LaTeX**: $${result.latex}$\n\n`
                  }
                  if (result.simplified) {
                    displayContent += `🔄 **化简**: \`${result.simplified}\`\n\n`
                  }
                  if (result.original) {
                    displayContent += `📝 **原式**: \`${result.original}\`\n\n`
                  }
                  if (result.solutions) {
                    displayContent += `✅ **方程的解**: ${JSON.stringify(result.solutions)}\n\n`
                  }
                  if (result.derivative) {
                    displayContent += `📈 **导数**: \`${result.derivative}\`\n\n`
                  }
                  if (result.integral) {
                    displayContent += `∫ **积分**: \`${result.integral}\`\n\n`
                  }
                  if (result.limit) {
                    displayContent += `🎯 **极限**: \`${result.limit}\`\n\n`
                  }
                  
                  // 如果没有提取到任何内容，显示简化的JSON
                  if (displayContent === '\n### ✨ 工具返回结果\n\n') {
                    displayContent = '```json\n' + JSON.stringify(result, null, 2) + '\n```'
                  }
                  
                  lastToolCall.content += displayContent
                }
              } else {
                lastToolCall.content += '\n\n**错误：** ' + (event.result.error || '未知错误')
              }
            }
            break

          case 'answer':
            // 显示最终答案（非流式模式）
            console.log('添加answer消息:', event.content)
            const lastMsg = messages.value[messages.value.length - 1]
            // 如果还是loading状态，替换它
            if (lastMsg && lastMsg.content === '正在思考中...') {
              lastMsg.content = event.content
            } else {
              addMessage({
                type: 'agent',
                content: event.content
              })
            }
            console.log('消息数变为:', messages.value.length)
            break

          case 'complete':
            // 求解完成
            console.log('求解完成:', event)
            if (!event.success) {
              addMessage({
                type: 'agent',
                content: `求解失败: ${event.error || '未知错误'}`
              })
            }
            console.log('设置isAgentRunning=false')
            isAgentRunning.value = false
            ws.close()
            break

          default:
            console.warn('未处理的事件类型:', event.type)
            break

          case 'error':
            // 错误处理
            const errorMsg = messages.value[messages.value.length - 1]
            // 如果还是loading状态，替换它
            if (errorMsg && errorMsg.content === '正在思考中...') {
              errorMsg.content = `错误: ${event.error}`
            } else {
              addMessage({
                type: 'agent',
                content: `错误: ${event.error}`
              })
            }
            isAgentRunning.value = false
            ws.close()
            break
        }
      })

      // 然后连接
      await ws.connect()

      // 发送求解请求
      ws.send({
        problem: userMessage,
        provider: 'deepseek',
        enable_thinking: false,  // deepseek-chat不需要thinking，只有deepseek-reasoner才需要
        max_iterations: 20
      })

    } catch (error) {
      addMessage({
        type: 'agent',
        content: `系统错误: ${error instanceof Error ? error.message : '无法连接到后端服务'}`
      })
      isAgentRunning.value = false
    }
  }

  return {
    messages,
    isAgentRunning,
    currentInput,
    addMessage,
    clearMessages,
    setAgentRunning,
    simulateAgentResponse
  }
})
