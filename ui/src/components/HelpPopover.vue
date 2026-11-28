<script setup lang="ts">
import { t } from '../i18n'
import { ref, onMounted, onUnmounted } from 'vue'

defineProps<{ text: string }>()

const open = ref(false)
const btn = ref<HTMLElement | null>(null)

function toggle() { open.value = !open.value }

function onClickOutside(e: MouseEvent) {
  if (btn.value && !btn.value.contains(e.target as Node)) open.value = false
}

onMounted(() => document.addEventListener('click', onClickOutside))
onUnmounted(() => document.removeEventListener('click', onClickOutside))
</script>

<template>
  <span class="help-wrap" ref="btn">
    <button class="help-btn" @click.stop="toggle" :aria-label="t('stockView.explain')">?</button>
    <div v-if="open" class="help-popover">{{ text }}</div>
  </span>
</template>
