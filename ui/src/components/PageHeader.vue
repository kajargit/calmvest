<script setup lang="ts">
import type { IconName } from '../types'
import Icon from './Icon.vue'

defineProps<{ title: string; icon: IconName; description?: string }>()
</script>

<template>
  <header class="page-header">
    <div class="page-header-main">
      <span class="page-icon"><Icon :name="icon" :size="22" /></span>
      <div class="page-header-text">
        <div class="page-header-title-row">
          <h2 class="page-title">{{ title }}</h2>
          <slot name="meta" />
        </div>
        <p v-if="description" class="page-description">{{ description }}</p>
      </div>
    </div>
    <div v-if="$slots.default" class="page-header-actions"><slot /></div>
  </header>
</template>
