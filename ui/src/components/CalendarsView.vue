<script setup lang="ts">
import { t } from '../i18n'
import { ref } from 'vue'
import type { IPOEvent } from '../types'
import EarningsCalendar from './EarningsCalendar.vue'
import DividendCalendar from './DividendCalendar.vue'
import IPOCalendar from './IPOCalendar.vue'

type CalendarTab = 'earnings' | 'dividends' | 'ipo'

const emit = defineEmits<{ ipoSelect: [ipo: IPOEvent] }>()

const TABS: CalendarTab[] = ['earnings', 'dividends', 'ipo']

const tab = ref<CalendarTab>('earnings')
</script>

<template>
  <div class="tabbed-view">
    <nav class="page-tabs" :aria-label="t('calendars.tabsLabel')">
      <button
        v-for="id in TABS"
        :key="id"
        :class="['page-tab', { active: tab === id }]"
        :aria-pressed="tab === id"
        @click="tab = id"
      >{{ t(`calendars.tabs.${id}`) }}</button>
    </nav>
    <EarningsCalendar v-if="tab === 'earnings'" />
    <DividendCalendar v-else-if="tab === 'dividends'" />
    <IPOCalendar v-else @select="ipo => emit('ipoSelect', ipo)" />
  </div>
</template>
