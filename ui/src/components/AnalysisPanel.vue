<script setup lang="ts">
import { t } from '../i18n'
import type { StockAnalysis } from '../types'
import HelpPopover from './HelpPopover.vue'

defineProps<{ data: StockAnalysis }>()
</script>

<template>
  <div class="panel">
    <h3 class="panel-title">{{ t('stockView.analysisTitle') }} <HelpPopover :text="t('stockView.analysisHelp')" /></h3>

    <div class="analysis-grid">
      <div class="analysis-card">
        <span class="analysis-label">{{ t('stockView.trend') }}</span>
        <span :class="['analysis-value', data.trend === 'up' ? 'pos' : data.trend === 'down' ? 'neg' : '']">
          {{ t(`stockView.trends.${data.trend}`) }}
        </span>
      </div>
      <div class="analysis-card">
        <span class="analysis-label">{{ t('stockView.sentiment') }}</span>
        <span :class="['analysis-value', data.sentiment === 'positive' ? 'pos' : data.sentiment === 'negative' ? 'neg' : '']">
          {{ t(`stockView.sentiments.${data.sentiment}`) }}
        </span>
      </div>
      <div v-if="data.rsi" class="analysis-card">
        <span class="analysis-label">RSI (14)</span>
        <span :class="['analysis-value', data.rsi > 70 ? 'neg' : data.rsi < 30 ? 'pos' : '']">
          {{ data.rsi }}
          <small v-if="data.rsi > 70">{{ t('stockView.overbought') }}</small>
          <small v-else-if="data.rsi < 30">{{ t('stockView.oversold') }}</small>
        </span>
      </div>
    </div>

    <div class="analysis-section">
      <h4>{{ t('stockView.summary') }}</h4>
      <p>{{ data.summary }}</p>
    </div>
    <div class="analysis-section">
      <h4>{{ t('stockView.risks') }}</h4>
      <p>{{ data.risks }}</p>
    </div>
    <div class="analysis-section">
      <h4>{{ t('stockView.overview') }}</h4>
      <p>{{ data.recommendation }}</p>
    </div>
  </div>
</template>
