const et = {
  title: 'Põhinäitajad',
  help: 'Ettevõtte fundamentaalsed finantsnäitajad: P/E näitab kui palju maksad iga kasumi euro eest, EPS on kasum aktsia kohta, P/B võrdleb turuhinda raamatupidamisväärtusega, marginaalid näitavad kui palju käibest kasumiks jääb.',
  clickForAi: 'Kliki AI selgituse jaoks',
  hint: 'ⓘ kliki selgituse jaoks',
  loadingExplanation: 'Laadin AI selgitust...',
  pe: { label: 'P/E', full: 'P/E suhe', desc: 'Hind / kasum' },
  eps: { label: 'EPS', full: 'EPS (kasum aktsia kohta)', desc: 'Kasum aktsia kohta' },
  pb: { label: 'P/B', full: 'P/B suhe', desc: 'Hind / raamatupidamisväärtus' },
  div: { label: 'Dividend', full: 'Dividendimäär', desc: 'Dividendimäär' },
  gm: { label: 'Brutomarginaal', full: 'Brutomarginaal', desc: 'Gross margin (TTM)' },
  nm: { label: 'Puhasmarginaal', full: 'Puhasmarginaal', desc: 'Net margin (TTM)' },
  roe: { label: 'ROE', full: 'ROE (omakapitali tootlus)', desc: 'Omakapitali tootlus' },
  rg: { label: 'Käibe kasv', full: 'Käibe kasv aastas', desc: 'YoY (TTM)' },
  high52: { label: '52n kõrge', desc: '52 nädala kõrge' },
  low52: { label: '52n madal', desc: '52 nädala madal' },
}

const en: typeof et = {
  title: 'Key metrics',
  help: 'The company\'s fundamental financial metrics: P/E shows how much you pay for each unit of profit, EPS is profit per share, P/B compares the market price with book value, margins show how much of revenue remains as profit.',
  clickForAi: 'Click for an AI explanation',
  hint: 'ⓘ click for an explanation',
  loadingExplanation: 'Loading AI explanation...',
  pe: { label: 'P/E', full: 'P/E ratio', desc: 'Price / earnings' },
  eps: { label: 'EPS', full: 'EPS (earnings per share)', desc: 'Earnings per share' },
  pb: { label: 'P/B', full: 'P/B ratio', desc: 'Price / book value' },
  div: { label: 'Dividend', full: 'Dividend yield', desc: 'Dividend yield' },
  gm: { label: 'Gross margin', full: 'Gross margin', desc: 'Gross margin (TTM)' },
  nm: { label: 'Net margin', full: 'Net margin', desc: 'Net margin (TTM)' },
  roe: { label: 'ROE', full: 'ROE (return on equity)', desc: 'Return on equity' },
  rg: { label: 'Revenue growth', full: 'Annual revenue growth', desc: 'YoY (TTM)' },
  high52: { label: '52w high', desc: '52-week high' },
  low52: { label: '52w low', desc: '52-week low' },
}

export default { et, en }
