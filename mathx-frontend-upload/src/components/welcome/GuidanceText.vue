<template>
  <div class="guidance-text">
    <Transition name="slide-fade" mode="out-in">
      <p :key="currentText">{{ currentText }}</p>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

const guidanceTexts = [
  '尝试向我询问千禧年七大数学难题',
  '探索 P versus NP 问题的奥秘',
  '了解黎曼假设的深刻含义',
  '讨论霍奇猜想的几何意义',
  '求解任意微分方程',
  '计算复杂函数的积分',
  '寻找优化问题的最优解',
  '验证数学定理的证明',
  '探索线性代数的世界',
  '深入理解微积分的本质',
  '学习概率论与统计',
  '研究数论的奥秘',
  '解决实际优化问题',
  '建立数学模型',
  '进行数值模拟',
  '分析数据统计',
  '求解 y\'\' + 2y\' + y = 0',
  '计算 ∫₀¹ x² dx',
  '求函数 f(x) = x² + y² 在约束 x + y ≥ 1 下的最小值',
  '验证欧拉公式 e^(iπ) + 1 = 0',
  '探索欧几里得几何',
  '理解拓扑空间的性质',
  '研究流形与微分几何',
  '解多项式方程',
  '研究群论基础',
  '探索环与域',
  '理解傅里叶分析',
  '学习复变函数',
  '研究泛函分析',
  '设计一个数学游戏',
  '创建美丽的数学可视化',
  '发现数学中的模式',
  '学习数学证明技巧',
  '理解数学直觉',
  '培养数学思维'
]

const currentText = ref(guidanceTexts[0])
let intervalId: number | null = null
let currentIndex = 0

const durations = [3000, 4000, 5000] // 不同持续时间
let durationIndex = 0

const rotateText = () => {
  currentIndex = (currentIndex + 1) % guidanceTexts.length
  currentText.value = guidanceTexts[currentIndex]
  
  const nextDuration = durations[durationIndex % durations.length]
  durationIndex++
  
  intervalId = window.setTimeout(rotateText, nextDuration)
}

onMounted(() => {
  intervalId = window.setTimeout(rotateText, durations[0])
})

onUnmounted(() => {
  if (intervalId !== null) {
    clearTimeout(intervalId)
  }
})
</script>

<style scoped>
.guidance-text {
  margin: var(--spacing-sm) 0 var(--spacing-lg) 0;
  text-align: center;
  min-height: 56px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.guidance-text p {
  font-size: var(--font-size-h4);
  font-weight: var(--font-weight-medium);
  color: var(--color-gray-600);
  line-height: var(--line-height-tight);
  letter-spacing: -0.02em;
  margin: 0;
  max-width: 600px;
}

/* 滑动淡入淡出动画 */
.slide-fade-enter-active {
  transition: all var(--transition-normal) var(--ease-in);
}

.slide-fade-leave-active {
  transition: all var(--transition-normal) var(--ease-out);
}

.slide-fade-enter-from {
  transform: translateY(20px);
  opacity: 0;
}

.slide-fade-leave-to {
  transform: translateY(-20px);
  opacity: 0;
}
</style>
