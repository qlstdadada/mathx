<template>
  <div class="agent-message">
    <div class="message-content">
      <div class="message-text" v-html="formattedContent"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch, nextTick } from 'vue'
import { marked } from 'marked'
import markedKatex from 'marked-katex-extension'
import hljs from 'highlight.js/lib/core'
import python from 'highlight.js/lib/languages/python'
import javascript from 'highlight.js/lib/languages/javascript'
import json from 'highlight.js/lib/languages/json'
import 'highlight.js/styles/github.css'
import 'katex/dist/katex.min.css'
import type { Message } from '@/stores/chat'

// 注册需要的语言
hljs.registerLanguage('python', python)
hljs.registerLanguage('javascript', javascript)
hljs.registerLanguage('json', json)

const props = defineProps<{
  message: Message
}>()

// 配置marked
marked.setOptions({
  breaks: true,  // 支持换行
  gfm: true      // GitHub风格Markdown
})

// 添加KaTeX扩展支持LaTeX数学公式
marked.use(markedKatex({
  throwOnError: false,  // 错误时不抛出异常
  output: 'html'       // 输出HTML格式
}))

// 自定义渲染器用于代码高亮
const renderer = {
  code({ text, lang }: { text: string; lang?: string }) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        const highlighted = hljs.highlight(text, { language: lang }).value
        return `<pre><code class="hljs language-${lang}">${highlighted}</code></pre>`
      } catch (err) {
        console.error('代码高亮错误:', err)
      }
    }
    // 默认代码块
    const escaped = text.replace(/[&<>"']/g, (char) => {
      const escapeChars: Record<string, string> = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
      }
      return escapeChars[char]
    })
    return `<pre><code>${escaped}</code></pre>`
  }
}

marked.use({ renderer })

// 使用ref存储渲染结果，便于强制更新
const renderedContent = ref('')
let renderTimer: ReturnType<typeof setTimeout> | null = null

// 渲染函数
const renderContent = async () => {
  try {
    const result = await marked.parse(props.message.content)
    renderedContent.value = result
  } catch (e) {
    console.error('Markdown解析错误:', e)
    renderedContent.value = props.message.content.replace(/\n/g, '<br>')
  }
}

// 监听content变化，使用防抖避免频繁渲染
watch(
  () => props.message.content,
  () => {
    // 清除之前的定时器
    if (renderTimer) {
      clearTimeout(renderTimer)
    }
    
    // 延迟50ms渲染，等待LaTeX公式完整
    renderTimer = setTimeout(() => {
      nextTick(() => {
        renderContent()
      })
    }, 50)
  },
  { immediate: true } // 立即执行一次
)

// 兼容computed接口
const formattedContent = computed(() => renderedContent.value)
</script>

<style scoped>
.agent-message {
  display: flex;
  justify-content: flex-start;
  width: 100%;
}

.message-content {
  max-width: 720px;
  padding: 24px;
  background: var(--color-white);
  border: var(--border-width-thin) solid var(--color-gray-200);
  border-radius: var(--border-radius);
}

.message-text {
  font-size: var(--font-size-body1);
  line-height: var(--line-height-relaxed);
  color: var(--color-gray-900);
}

/* Markdown样式 */
.message-text :deep(h1),
.message-text :deep(h2),
.message-text :deep(h3),
.message-text :deep(h4) {
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
  margin: 16px 0 8px 0;
}

.message-text :deep(h1) {
  font-size: 24px;
  border-bottom: 1px solid var(--color-gray-200);
  padding-bottom: 8px;
}

.message-text :deep(h2) {
  font-size: 20px;
}

.message-text :deep(h3) {
  font-size: 18px;
}

.message-text :deep(strong) {
  font-weight: var(--font-weight-semibold);
  color: var(--color-black);
}

.message-text :deep(em) {
  font-style: italic;
}

.message-text :deep(code) {
  background: var(--color-gray-100);
  padding: 2px 6px;
  border-radius: 3px;
  font-family: 'Consolas', 'Monaco', monospace;
  font-size: 14px;
}

.message-text :deep(pre) {
  background: var(--color-gray-100);
  padding: 16px;
  border-radius: var(--border-radius);
  overflow-x: auto;
  margin: 12px 0;
}

.message-text :deep(pre code) {
  background: none;
  padding: 0;
}

.message-text :deep(ul),
.message-text :deep(ol) {
  padding-left: 24px;
  margin: 8px 0;
}

.message-text :deep(li) {
  margin: 4px 0;
}

.message-text :deep(blockquote) {
  border-left: 4px solid var(--color-gray-300);
  padding-left: 16px;
  margin: 12px 0;
  color: var(--color-gray-700);
}

.message-text :deep(a) {
  color: var(--color-black);
  text-decoration: underline;
}

.message-text :deep(img) {
  max-width: 100%;
  height: auto;
  border-radius: var(--border-radius);
  margin: 12px 0;
}
</style>
