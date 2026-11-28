<script setup lang="ts">
import { t, language } from '../i18n'
import { ref, computed } from 'vue'
import type { AppView } from '../types'
import { LEARN } from '../learn'
import Icon from './Icon.vue'
import PageHeader from './PageHeader.vue'

const emit = defineEmits<{ select: [view: AppView] }>()

const root = ref<HTMLElement | null>(null)
const index = ref<number | null>(null)
const content = computed(() => LEARN[language.value])
const chapter = computed(() => (index.value === null ? null : content.value.chapters[index.value]))
const next = computed(() => (index.value === null ? null : content.value.chapters[index.value + 1] ?? null))

function open(i: number | null) {
  index.value = i
  root.value?.scrollIntoView({ block: 'start' })
}
</script>

<template>
  <div ref="root" class="learn-view">
    <template v-if="chapter === null || index === null">
      <PageHeader :title="t('learn.title')" icon="book" :description="t('learn.description')" />
      <div class="learn-cards">
        <button v-for="(c, i) in content.chapters" :key="c.id" type="button" class="learn-card" @click="open(i)">
          <span class="page-icon"><Icon :name="c.icon" :size="22" /></span>
          <strong class="learn-card-title">{{ c.title }}</strong>
          <span class="learn-card-lead">{{ c.lead }}</span>
          <span class="learn-card-meta">{{ t('learn.sections', { count: c.sections.length }) }}</span>
        </button>
      </div>
    </template>

    <template v-else>
      <button type="button" class="learn-back" @click="open(null)">{{ t('learn.allChapters') }}</button>
      <PageHeader :title="chapter.title" :icon="chapter.icon" :description="chapter.lead" />
      <div class="panel learn-chapter">
        <p class="learn-disclaimer">{{ content.disclaimer }}</p>

        <section v-for="s in chapter.sections" :key="s.title" class="learn-section">
          <h3 class="learn-section-title">{{ s.title }}</h3>
          <template v-for="(b, i) in s.blocks" :key="i">
            <p v-if="b.kind === 'text'" class="learn-text">{{ b.text }}</p>
            <p v-else-if="b.kind === 'tip'" class="learn-tip">{{ b.text }}</p>
            <div v-else-if="b.kind === 'example'" class="learn-example">
              <div class="learn-example-title">{{ b.title }}</div>
              <dl class="learn-example-rows">
                <template v-for="[label, value] in b.rows" :key="label">
                  <dt>{{ label }}</dt>
                  <dd>{{ value }}</dd>
                </template>
              </dl>
              <p v-if="b.note" class="dash-muted">{{ b.note }}</p>
            </div>
            <div v-else-if="b.kind === 'steps'" class="learn-example">
              <div class="learn-example-title">{{ b.title }}</div>
              <ol class="learn-steps">
                <li v-for="item in b.items" :key="item">{{ item }}</li>
              </ol>
              <p v-if="b.note" class="dash-muted">{{ b.note }}</p>
            </div>
            <dl v-else class="learn-terms">
              <template v-for="t in b.items" :key="t.term">
                <dt>{{ t.term }}</dt>
                <dd>{{ t.text }}</dd>
              </template>
            </dl>
          </template>
        </section>

        <section class="learn-section">
          <h3 class="learn-section-title">{{ t('learn.howAppHelps') }}</h3>
          <div class="learn-links">
            <button v-for="l in chapter.appLinks" :key="l.label" type="button" class="learn-link" @click="emit('select', l.view)">
              <strong>{{ l.label }} →</strong>
              <span class="dash-muted">{{ l.text }}</span>
            </button>
          </div>
        </section>

        <nav class="learn-pager" :aria-label="t('learn.pager')">
          <button type="button" class="btn-secondary-sm" @click="open(null)">{{ t('learn.allChapters') }}</button>
          <button v-if="next" type="button" class="btn-primary" @click="open(index + 1)">{{ t('learn.next', { title: next.title }) }}</button>
        </nav>
      </div>
    </template>
  </div>
</template>
