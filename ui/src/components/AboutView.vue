<script setup lang="ts">
import { computed } from 'vue'
import PageHeader from './PageHeader.vue'
import { language } from '../i18n'
import { ABOUT } from '../content/about'

const content = computed(() => ABOUT[language.value])
</script>

<template>
  <div class="about-view">
    <PageHeader :title="content.title" icon="info" :description="content.description" />

    <p class="disclaimer">{{ content.disclaimer }}</p>

    <div class="about-section">
      <h3 class="about-section-title">{{ content.sourcesTitle }}</h3>
      <div class="about-cards">
        <div v-for="source in content.sources" :key="source.name" class="about-card">
          <div class="about-card-header">
            <span class="about-card-icon">{{ source.icon }}</span>
            <div>
              <div class="about-card-name">{{ source.name }}</div>
              <div class="about-card-sub">{{ source.sub }}</div>
            </div>
          </div>
          <p class="about-card-desc">{{ source.description }}</p>
          <div class="about-card-provides">
            <div class="about-provides-title">{{ content.providesTitle }}</div>
            <div class="about-tags">
              <span v-for="[tone, label] in source.tags" :key="label" :class="['tag', `tag--${tone}`]">{{ label }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="about-section">
      <h3 class="about-section-title">{{ content.partsTitle }}</h3>
      <table class="about-table">
        <thead>
          <tr>
            <th v-for="column in content.columns" :key="column">{{ column }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="[part, source, note] in content.parts" :key="part">
            <td><strong>{{ part }}</strong></td>
            <td>{{ source }}</td>
            <td>{{ note }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="about-section">
      <h3 class="about-section-title">{{ content.limitsTitle }}</h3>
      <div class="about-limits">
        <div v-for="limit in content.limits" :key="limit.title" class="about-limit-item">
          <span class="about-limit-icon">{{ limit.icon }}</span>
          <div>
            <strong>{{ limit.title }}</strong> — {{ limit.text }}
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
