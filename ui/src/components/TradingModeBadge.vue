<script setup lang="ts">
import { t } from '../i18n'

defineProps<{ mode: string }>()
</script>

<template>
  <span
    v-if="mode === 'live'"
    class="agent-mode-badge agent-mode-badge--live"
    :title="t('agent.mode.liveHint')"
  >{{ t('agent.mode.live') }}</span>
  <span v-else class="agent-mode-badge" :title="t('agent.mode.paperHint')">{{ mode.toUpperCase() }}</span>
</template>
