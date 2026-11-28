const et = {
  budget_total_eur: { label: 'Eelarve kokku', hint: 'Kui palju agent tohib kokku investeerida' },
  monthly_max_eur: { label: 'Kuu maksimum', hint: 'Uute ostude summa kalendrikuus' },
  trade_max_eur: { label: 'Tehingu maksimum', hint: 'Ühe orderi suurim summa' },
  max_position_pct: { label: 'Ühe instrumendi osakaal', hint: 'Suurim osa eelarvest ühes tickeris' },
  max_trades_per_day: { label: 'Tehinguid päevas', hint: 'Kaitse vigase tsükli vastu' },
  max_price_deviation_pct: { label: 'Hinnahälve', hint: 'Limiithinna lubatud erinevus viimasest hinnast' },
}

const en: typeof et = {
  budget_total_eur: { label: 'Total budget', hint: 'How much the agent may invest in total' },
  monthly_max_eur: { label: 'Monthly maximum', hint: 'Total of new purchases in a calendar month' },
  trade_max_eur: { label: 'Trade maximum', hint: 'The largest amount of a single order' },
  max_position_pct: { label: 'Single instrument share', hint: 'The largest share of the budget in one ticker' },
  max_trades_per_day: { label: 'Trades per day', hint: 'Protection against a faulty loop' },
  max_price_deviation_pct: { label: 'Price deviation', hint: 'Allowed difference of the limit price from the last price' },
}

export default { et, en }
