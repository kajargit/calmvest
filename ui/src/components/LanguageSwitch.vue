<script setup lang="ts">
import { t, LANGUAGES, language, type Language } from '../i18n'

const emit = defineEmits<{ choose: [language: Language] }>()
</script>

<template>
  <div class="language-switch" role="group" :aria-label="t('language.label')">
    <button
      v-for="l in LANGUAGES"
      :key="l"
      type="button"
      :class="['language-switch-btn', { active: language === l }]"
      :aria-pressed="language === l"
      :title="t(`language.${l}`)"
      @click="emit('choose', l)"
    >{{ l.toUpperCase() }}</button>
  </div>
</template>
