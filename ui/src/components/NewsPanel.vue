<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import type { NewsWithAnalysis } from '../types'
import HelpPopover from './HelpPopover.vue'

defineProps<{ data: NewsWithAnalysis }>()

function formatDate(ts: number) {
  return new Date(ts * 1000).toLocaleDateString(intlLocale.value, { day: '2-digit', month: '2-digit', year: 'numeric' })
}
</script>

<template>
  <div class="panel">
    <h3 class="panel-title">{{ t('stockView.newsTitle') }} <HelpPopover :text="t('stockView.newsHelp')" /></h3>

    <div :class="['ai-summary', data.sentiment]">
      <div class="sentiment-badge">{{ t(`stockView.sentiments.${data.sentiment}`) }}</div>
      <p>{{ data.ai_summary }}</p>
    </div>

    <ul class="news-list">
      <li v-for="item in data.news" :key="item.id" class="news-item">
        <a :href="item.url" target="_blank" rel="noopener" class="news-headline">{{ item.headline }}</a>
        <div class="news-meta">{{ item.source }} · {{ formatDate(item.datetime) }}</div>
        <p v-if="item.summary" class="news-summary">{{ item.summary }}</p>
      </li>
    </ul>
  </div>
</template>
