<script setup lang="ts">
import { t, intlLocale } from '../i18n'
import PageHeader from './PageHeader.vue'
import { ref } from 'vue'

const monthly = ref(100)
const years = ref(10)
const annualReturn = ref(8)
const initial = ref(0)

const result = ref<{
  totalInvested: number
  finalValue: number
  totalProfit: number
  profitPct: number
  rows: { year: number; invested: number; value: number; profit: number }[]
} | null>(null)

function calculate() {
  const r = annualReturn.value / 100 / 12
  const m = monthly.value
  const p = initial.value

  const rows = []
  let balance = p
  let totalInvested = p

  for (let y = 1; y <= years.value; y++) {
    for (let mo = 0; mo < 12; mo++) {
      balance = balance * (1 + r) + m
      totalInvested += m
    }
    rows.push({
      year: y,
      invested: totalInvested,
      value: balance,
      profit: balance - totalInvested,
    })
  }

  result.value = {
    totalInvested,
    finalValue: balance,
    totalProfit: balance - totalInvested,
    profitPct: totalInvested > 0 ? ((balance - totalInvested) / totalInvested) * 100 : 0,
    rows,
  }
}

function fmt(n: number) {
  return n.toLocaleString(intlLocale.value, { minimumFractionDigits: 0, maximumFractionDigits: 0 })
}
function fmtCurrency(n: number) { return `${fmt(n)} €` }
</script>

<template>
  <div class="dca-view">
    <PageHeader :title="t('tools.dca.title')" icon="calculator" :description="t('tools.dca.description')" />
    <div class="panel">
    <div class="dca-inputs">
      <div class="dca-input-group">
        <label class="dca-label">{{ t('tools.dca.initial') }}</label>
        <input v-model.number="initial" type="number" min="0" step="100" class="dca-input" @keyup.enter="calculate" />
      </div>
      <div class="dca-input-group">
        <label class="dca-label">{{ t('tools.dca.monthly') }}</label>
        <input v-model.number="monthly" type="number" min="1" step="10" class="dca-input" @keyup.enter="calculate" />
      </div>
      <div class="dca-input-group">
        <label class="dca-label">{{ t('tools.dca.years') }}</label>
        <input v-model.number="years" type="number" min="1" max="50" class="dca-input" @keyup.enter="calculate" />
      </div>
      <div class="dca-input-group">
        <label class="dca-label">{{ t('tools.dca.rate') }}</label>
        <input v-model.number="annualReturn" type="number" min="0" max="50" step="0.5" class="dca-input" @keyup.enter="calculate" />
      </div>
      <div class="dca-input-group dca-input-group--btn">
        <label class="dca-label">&nbsp;</label>
        <button class="btn-analyze-portfolio" @click="calculate">{{ t('tools.dca.calculate') }}</button>
      </div>
    </div>

    <template v-if="result">
      <div class="dca-summary">
        <div class="dca-stat">
          <span class="dca-stat-label">{{ t('tools.dca.totalInvested') }}</span>
          <span class="dca-stat-val">{{ fmtCurrency(result.totalInvested) }}</span>
        </div>
        <div class="dca-stat">
          <span class="dca-stat-label">{{ t('tools.dca.finalValue') }}</span>
          <span class="dca-stat-val dca-highlight">{{ fmtCurrency(result.finalValue) }}</span>
        </div>
        <div class="dca-stat">
          <span class="dca-stat-label">{{ t('tools.dca.profit') }}</span>
          <span class="dca-stat-val pos">+{{ fmtCurrency(result.totalProfit) }} (+{{ result.profitPct.toFixed(0) }}%)</span>
        </div>
      </div>

      <table class="insider-table dca-table">
        <thead>
          <tr>
            <th>{{ t('tools.dca.year') }}</th>
            <th>{{ t('tools.dca.invested') }}</th>
            <th>{{ t('tools.dca.portfolioValue') }}</th>
            <th>{{ t('tools.dca.profit') }}</th>
            <th>{{ t('tools.dca.return') }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in result.rows" :key="row.year">
            <td class="insider-date">{{ row.year }}. aasta</td>
            <td>{{ fmtCurrency(row.invested) }}</td>
            <td><strong>{{ fmtCurrency(row.value) }}</strong></td>
            <td class="pos">+{{ fmtCurrency(row.profit) }}</td>
            <td class="pos">+{{ row.invested > 0 ? ((row.profit / row.invested) * 100).toFixed(0) : 0 }}%</td>
          </tr>
        </tbody>
      </table>
    </template>
    </div>
  </div>
</template>
