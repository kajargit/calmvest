<script setup lang="ts">
import { t } from '../i18n'
import { ref } from 'vue'
import DCACalculator from './DCACalculator.vue'
import CompareView from './CompareView.vue'

type ToolTab = 'dca' | 'compare'

const TABS: ToolTab[] = ['dca', 'compare']

const tab = ref<ToolTab>('dca')
</script>

<template>
  <div class="tabbed-view">
    <nav class="page-tabs" :aria-label="t('tools.tabsLabel')">
      <button
        v-for="id in TABS"
        :key="id"
        :class="['page-tab', { active: tab === id }]"
        :aria-pressed="tab === id"
        @click="tab = id"
      >{{ t(`tools.tabs.${id}`) }}</button>
    </nav>
    <DCACalculator v-if="tab === 'dca'" />
    <CompareView v-else />
  </div>
</template>
