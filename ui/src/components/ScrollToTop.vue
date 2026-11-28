<script setup lang="ts">
import { t } from '../i18n'
import { ref, onMounted, onUnmounted } from 'vue'

const visible = ref(false)
const mainEl = ref<HTMLElement | null>(null)

function onScroll() {
  visible.value = (mainEl.value?.scrollTop ?? 0) > 200
}

function scrollTop() {
  mainEl.value?.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  mainEl.value = document.querySelector('.main-content')
  mainEl.value?.addEventListener('scroll', onScroll)
})

onUnmounted(() => {
  mainEl.value?.removeEventListener('scroll', onScroll)
})
</script>

<template>
  <button v-if="visible" class="scroll-to-top" @click="scrollTop" :aria-label="t('stockView.backToTop')">
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
      <path d="M10 14V6M10 6L6 10M10 6L14 10" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
  </button>
</template>
