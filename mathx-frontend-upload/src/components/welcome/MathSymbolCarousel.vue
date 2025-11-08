<template>
  <div class="symbol-carousel">
    <Transition name="fade" mode="out-in">
      <div :key="currentSymbol" class="math-symbol">
        {{ currentSymbol }}
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

const mathSymbols = [
  '∫', '∑', '∏', '√', '∞', 'π', 'e', 'φ', '∂', '∇',
  '∆', 'Σ', '∈', '∀', '∃', '≈', '≠', '≤', '≥', '→',
  '⇒', '⊕', '⊗', '∪', '∩', '⊂', 'ℝ', 'ℂ', 'ℤ', 'ℕ'
]

const currentSymbol = ref(mathSymbols[0])
let intervalId: number | null = null
let currentIndex = 0

const durations = [2000, 3000, 5000] // 斐波那契数列时间
let durationIndex = 0

const rotateSymbol = () => {
  currentIndex = (currentIndex + 1) % mathSymbols.length
  currentSymbol.value = mathSymbols[currentIndex]
  
  // 使用不同的持续时间
  const nextDuration = durations[durationIndex % durations.length]
  durationIndex++
  
  intervalId = window.setTimeout(rotateSymbol, nextDuration)
}

onMounted(() => {
  intervalId = window.setTimeout(rotateSymbol, durations[0])
})

onUnmounted(() => {
  if (intervalId !== null) {
    clearTimeout(intervalId)
  }
})
</script>

<style scoped>
.symbol-carousel {
  height: 192px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0;
}

.math-symbol {
  font-size: 128px;
  font-family: var(--font-math);
  color: var(--color-black);
  line-height: 1;
  user-select: none;
}

/* 淡入淡出动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity var(--transition-normal) var(--ease-out);
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
