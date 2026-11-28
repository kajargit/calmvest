<script setup lang="ts">
import { t } from '../i18n'
import { ref } from 'vue'
import Icon from './Icon.vue'
import BrandMark from './BrandMark.vue'
import LanguageSwitch from './LanguageSwitch.vue'
import type { AppView, IconName } from '../types'
import { changeLanguage } from '../composables/useAuth'
import type { Language } from '../i18n'

defineProps<{ active: AppView; username: string }>()
const emit = defineEmits<{ select: [view: AppView]; logout: [] }>()


const ITEMS: { view: Exclude<AppView, 'about' | 'settings'>; icon: IconName }[] = [
  { view: 'dashboard', icon: 'home' },
  { view: 'agent', icon: 'bot' },
  { view: 'portfolio', icon: 'briefcase' },
  { view: 'stocks', icon: 'trending' },
  { view: 'news', icon: 'newspaper' },
  { view: 'sectors', icon: 'pie' },
  { view: 'calendars', icon: 'calendar' },
  { view: 'tools', icon: 'calculator' },
  { view: 'learn', icon: 'book' },
]

const menuOpen = ref(false)
const languageError = ref(false)

async function onLanguage(next: Language) {
  languageError.value = false
  try {
    await changeLanguage(next)
  } catch {
    languageError.value = true
  }
}

function onLogout() {
  menuOpen.value = false
  emit('logout')
}
</script>

<template>
  <nav class="app-rail" :aria-label="t('nav.main')">
    <span class="rail-logo" title="Calmvest"><BrandMark /></span>

    <button
      v-for="item in ITEMS"
      :key="item.view"
      :class="['rail-item', { active: active === item.view }]"
      :aria-current="active === item.view ? 'page' : undefined"
      @click="emit('select', item.view)"
    >
      <Icon :name="item.icon" />
      <span class="rail-label">{{ t(`nav.${item.view}`) }}</span>
    </button>

    <button
      :class="['rail-item', 'rail-item--bottom', { active: active === 'settings' }]"
      :aria-current="active === 'settings' ? 'page' : undefined"
      @click="emit('select', 'settings')"
    >
      <Icon name="settings" />
      <span class="rail-label">{{ t('nav.settings') }}</span>
    </button>

    <button
      :class="['rail-item', { active: active === 'about' }]"
      :aria-current="active === 'about' ? 'page' : undefined"
      @click="emit('select', 'about')"
    >
      <Icon name="info" />
      <span class="rail-label">{{ t('nav.about') }}</span>
    </button>

    <div class="rail-user">
      <button
        class="rail-avatar"
        :aria-label="t('userMenu.open', { username })"
        :aria-expanded="menuOpen"
        @click="menuOpen = !menuOpen"
      >{{ username.charAt(0).toUpperCase() }}</button>
      <div v-if="menuOpen" class="rail-menu">
        <span class="rail-menu-user">{{ username }}</span>
        <div class="rail-menu-language">
          <span>{{ t('language.label') }}</span>
          <LanguageSwitch @choose="onLanguage" />
        </div>
        <p v-if="languageError" class="rail-menu-error" role="alert">{{ t('userMenu.languageSaveFailed') }}</p>
        <button class="rail-menu-item" @click="onLogout">
          <Icon name="logout" :size="16" /> {{ t('userMenu.logout') }}
        </button>
      </div>
    </div>
  </nav>
</template>
