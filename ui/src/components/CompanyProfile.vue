<script setup lang="ts">
import { t } from '../i18n'
import type { CompanyProfile } from '../types'

defineProps<{ profile: CompanyProfile }>()

function formatMarketCap(val?: number) {
  if (!val) return null
  if (val >= 1000) return `${(val / 1000).toFixed(1)}T`
  return `${val.toFixed(0)}B`
}
</script>

<template>
  <div class="company-profile">
    <img v-if="profile.logo" :src="profile.logo" :alt="profile.name" class="company-logo" />
    <div class="company-info">
      <div class="company-name">{{ profile.name }}</div>
      <div class="company-meta">
        <span v-if="profile.industry">{{ profile.industry }}</span>
        <span v-if="profile.exchange">{{ profile.exchange }}</span>
        <span v-if="formatMarketCap(profile.market_cap)">
          {{ t('company.marketCap', { value: formatMarketCap(profile.market_cap) }) }}
        </span>
        <a v-if="profile.website" :href="profile.website" target="_blank" rel="noopener" class="company-link">
          {{ profile.website.replace(/^https?:\/\//, '') }}
        </a>
      </div>
    </div>
  </div>
</template>
