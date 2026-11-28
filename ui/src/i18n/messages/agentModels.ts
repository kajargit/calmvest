const et = {
  conservative: { label: 'Konservatiivne', description: 'Väiksem kõikumine, rohkem võlakirju' },
  balanced: { label: 'Tasakaalus', description: 'Aktsiad ja võlakirjad tasakaalus' },
  growth: { label: 'Kasvule suunatud', description: 'Pikk periood, suurem kõikumine' },
  equity: { label: 'Ainult aktsiad', description: 'Kogu maailma aktsiaturg, võlakirju pole' },
  tickers: {
    VWCE: 'Vanguard FTSE All-World UCITS ETF (kogu maailma aktsiad, Xetra, EUR)',
    VAGF: 'Vanguard Global Aggregate Bond UCITS ETF EUR Hedged (maailma võlakirjad, Xetra, EUR)',
  },
}

const en: typeof et = {
  conservative: { label: 'Conservative', description: 'Lower volatility, more bonds' },
  balanced: { label: 'Balanced', description: 'Stocks and bonds in balance' },
  growth: { label: 'Growth', description: 'Long horizon, higher volatility' },
  equity: { label: 'Stocks only', description: 'The whole world stock market, no bonds' },
  tickers: {
    VWCE: 'Vanguard FTSE All-World UCITS ETF (world stocks, Xetra, EUR)',
    VAGF: 'Vanguard Global Aggregate Bond UCITS ETF EUR Hedged (world bonds, Xetra, EUR)',
  },
}

export default { et, en }
