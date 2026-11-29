import type { Language } from '../i18n'

type Tone = 'ok' | 'warn' | 'err'

export interface AboutContent {
  title: string
  description: string
  disclaimer: string
  sourcesTitle: string
  providesTitle: string
  sources: { icon: string; name: string; sub: string; description: string; tags: [Tone, string][] }[]
  partsTitle: string
  columns: [string, string, string]
  parts: [string, string, string][]
  limitsTitle: string
  limits: { icon: string; title: string; text: string }[]
}

const et: AboutContent = {
  title: 'Calmvest — rakenduse ülevaade',
  description: 'Calmvest on isiklik investeerimisabi tööriist, mis koondab börsiteabe, AI analüüsi ja portfellijälgimise ühte kohta.',
  disclaimer: 'Calmvest on isiklik hobiprojekt ja abivahend, mitte finantsteenus. Autor ei ole investeerimisnõustaja ning rakendus ei anna investeerimis-, maksu- ega õigusnõu. Andmed võivad olla hilinenud või vigased. AI vastused ei pruugi olla 100% õiged: need võivad sisaldada vigu, puudusi või väljamõeldud fakte, nii et kontrolli olulist infot ise. Investeerimisotsuste ja kinnitatud orderite eest vastutad sina. Tarkvara antakse „nagu on“, ilma garantiita; autor ei vastuta kasutamisest tekkinud kahju eest.',
  sourcesTitle: 'Andmeallikad',
  providesTitle: 'Mida pakub',
  sources: [
    {
      icon: '📊', name: 'Finnhub', sub: 'finnhub.io · tasuta tier',
      description: 'USA börsid (NYSE, NASDAQ, AMEX). Põhiline andmeallikas USA aktsiate jaoks.',
      tags: [
        ['ok', 'Hetke hind'], ['ok', 'Ettevõtte profiil'], ['ok', 'Põhinäitajad (P/E, EPS jne)'], ['ok', 'Uudised'],
        ['ok', 'Insider tehingud'], ['ok', 'Tulemuste kalender'], ['ok', 'Dividendid'], ['ok', 'IPO kalender'],
        ['warn', 'RSI / soovitused (piiratud)'], ['err', 'Hinnagraafik (403 tasuta tieris)'],
      ],
    },
    {
      icon: '🇪🇺', name: 'Yahoo Finance (yfinance)', sub: 'pypi.org/project/yfinance · tasuta, piiranguta',
      description: 'Balti börsid, Xetra ja rahvusvahelised aktsiad. Tickeri formaat: TSM1T.TL (Tallinn), SAB.RG (Riia), TEO1L.VS (Vilnius), VWCE.DE (Xetra). Pakub ka USA aktsiate hinnasihte.',
      tags: [
        ['ok', 'Hetke hind'], ['ok', 'Ettevõtte profiil'], ['ok', 'Põhinäitajad'], ['ok', 'Dividendid'],
        ['ok', 'Analüütikute hinnasihid'], ['ok', 'Uudised (piiratud)'], ['err', 'Insider tehingud (pole)'], ['err', 'Tulemuste kalender (pole)'],
      ],
    },
    {
      icon: '🤖', name: 'Claude AI (Anthropic)', sub: 'claude-haiku-5-5 · claude-sonnet-5-5 · claude-opus-5-5 · tasuline API',
      description: 'Tehisaru analüüs kasutaja keeles (eesti või inglise). Kõik vastused genereeritakse reaalajas aktsiaanalüütiku rollis.',
      tags: [
        ['ok', 'Uudiste kokkuvõte + sentiment'], ['ok', 'Aktsia analüüsikaart (Sonnet)'], ['ok', '⚡ Miks liigub? (Haiku)'],
        ['ok', 'Põhinäitajate selgitused (Haiku)'], ['ok', 'Portfelli analüüs (Sonnet)'], ['ok', 'IPO ettevõtte kirjeldus (Haiku)'],
        ['ok', 'AI turuülevaade (Haiku)'], ['ok', 'Agendi sihtjaotuse soovitus (Opus)'],
      ],
    },
  ],
  partsTitle: 'Rakenduse osad',
  columns: ['Osa', 'Allikas', 'Märkus'],
  parts: [
    ['Jälgimisloend', 'Finnhub / yfinance', 'Hetkehinnad külgpaneelis, salvestatakse kasutaja kaupa andmebaasi'],
    ['Kompanii profiil', 'Finnhub / yfinance', 'Nimi, sektor, börs, turukapitalisatsioon, veebileht'],
    ['Põhinäitajad', 'Finnhub / yfinance', 'P/E, EPS, P/B, dividend yield, marginaalid, ROE, 52n kõrge/madal. Klikk avab AI selgituse'],
    ['Analüütikute hinnasiht', 'yfinance', 'Wall Streeti konsensuse keskmine, kõrgeim ja madalaim siht. Näitab tõusupotentsiaali hetke hinnast'],
    ['AI analüüs', 'Claude Sonnet', 'Trend, sentiment, kokkuvõte, riskid. Põhineb hetkehinnal + uudistel'],
    ['Tulemuste kalender', 'Finnhub', 'Kvartalitulemused ajalugu ja tulevased kuupäevad. Balti aktsiad puuduvad'],
    ['Dividendid', 'Finnhub / yfinance', 'Viimase 2 aasta dividendimaksed'],
    ['Insider tehingud', 'Finnhub', 'Juhtide ostu/müügitehingud. Ainult USA aktsiad'],
    ['Uudised', 'Finnhub / yfinance + Claude Haiku', 'Viimase 7 päeva uudised, AI kokkuvõte ja sentiment'],
    ['⚡ Miks liigub?', 'Claude Haiku', 'Tänase liikumise põhjendus uudiste põhjal. Nuppu tõstetakse esile kui muutus ≥ 1,5%'],
    ['Portfell', 'Finnhub / yfinance + Claude Sonnet', 'Positsioonid salvestatakse kasutaja kaupa andmebaasi. AI analüüsib hajutatust ja riske'],
    ['Aktsiate võrdlus', 'Finnhub / yfinance', 'Kaks aktsiat kõrvuti — hinnad, näitajad, marginaalid, hinnasihid. Parem väärtus on roheliselt esile tõstetud'],
    ['DCA kalkulaator', '', 'Arvutab regulaarse investeerimise lõppväärtuse ja kasumi liitintressi põhjal'],
    ['IPO kalender', 'Finnhub + Claude Haiku', 'Järgmise 90 päeva IPO-d. Klõpsates avaneb AI kirjeldus ettevõttest'],
    ['Uudisvoog', 'Finnhub / yfinance', 'Kõigi jälgitavate aktsiate viimase 3 päeva uudised ühes vaates, filtreeritavad tickeri järgi'],
    ['Sektori ülevaade', 'yfinance', '11 SPDR sektori ETF-i päeva ja nädala tootlus. Klikk avab ETF-i detailvaates'],
    ['Fear & Greed indeks', 'yfinance', 'Turu meeleolu skaalal 0–100, arvutatuna VIX-i, S&P 500 momendi ja sektori laiuse põhjal'],
    ['⚡ AI turuülevaade', 'yfinance + Finnhub + Claude Haiku', 'Igapäevane kokkuvõte turu meeleolust, liikuvatest sektoritest ja peamistest uudistest'],
  ],
  limitsTitle: 'Teadaolevad piirangud',
  limits: [
    { icon: '⚠️', title: 'Hinnagraafik puudub', text: 'Finnhub tasuta tier blokeerib ajalooliste küünlagraafikute päringud (HTTP 403). Lahendus nõuaks tasulise API võtme.' },
    { icon: '⚠️', title: 'Balti aktsiate tulemuste kalender puudub', text: 'yfinance ei paku struktureeritud earnings calendar andmeid Balti börsi jaoks.' },
    { icon: '⚠️', title: 'Balti aktsiate insider tehingud puuduvad', text: 'Finnhub ei kata Balti börsi, yfinance ei paku insider andmeid.' },
    { icon: '⚠️', title: 'Hinnasihid ainult USA aktsiatele', text: 'Analüütikute hinnasihid on saadaval ainult suurematele USA börsil noteeritud aktsiatele. Balti aktsiate ja väiksemate ettevõtete kohta andmed puuduvad.' },
    { icon: 'ℹ️', title: 'Hinnad ei ole reaalajas', text: 'Finnhub tasuta tier ja yfinance pakuvad ~15 minuti viitajaga hindu börsipäeval.' },
    { icon: 'ℹ️', title: 'Balti aktsiate otsing', text: 'Automaatne tickeri otsing töötab ainult USA aktsiatele (Finnhub). Balti aktsia lisamiseks sisesta täisticker käsitsi (nt TSM1T.TL).' },
    { icon: 'ℹ️', title: 'AI analüüs on informatiivne, mitte soovituslik', text: 'Claude ei anna ostu/müügisoovitusi. Kõik AI väljundid on ülevaatlikud ja põhinevad avalikult kättesaadaval infol.' },
  ],
}

const en: AboutContent = {
  title: 'Calmvest — app overview',
  description: 'Calmvest is a personal investment assistant that brings market data, AI analysis and portfolio tracking together in one place.',
  disclaimer: 'Calmvest is a personal hobby project and a research tool, not a financial service. The author is not a licensed financial adviser, and the app does not give investment, tax or legal advice. Data can be delayed or wrong. AI answers are not always correct: they can contain errors, gaps or made-up facts, so check important information yourself. You are responsible for your investment decisions and for every order you confirm. The software is provided "as is", without warranty; the author is not liable for any losses from its use.',
  sourcesTitle: 'Data sources',
  providesTitle: 'What it provides',
  sources: [
    {
      icon: '📊', name: 'Finnhub', sub: 'finnhub.io · free tier',
      description: 'US exchanges (NYSE, NASDAQ, AMEX). The main data source for US stocks.',
      tags: [
        ['ok', 'Current price'], ['ok', 'Company profile'], ['ok', 'Key metrics (P/E, EPS etc.)'], ['ok', 'News'],
        ['ok', 'Insider transactions'], ['ok', 'Earnings calendar'], ['ok', 'Dividends'], ['ok', 'IPO calendar'],
        ['warn', 'RSI / recommendations (limited)'], ['err', 'Price chart (403 on the free tier)'],
      ],
    },
    {
      icon: '🇪🇺', name: 'Yahoo Finance (yfinance)', sub: 'pypi.org/project/yfinance · free, no limits',
      description: 'Baltic exchanges, Xetra and international stocks. Ticker format: TSM1T.TL (Tallinn), SAB.RG (Riga), TEO1L.VS (Vilnius), VWCE.DE (Xetra). Also provides price targets for US stocks.',
      tags: [
        ['ok', 'Current price'], ['ok', 'Company profile'], ['ok', 'Key metrics'], ['ok', 'Dividends'],
        ['ok', 'Analyst price targets'], ['ok', 'News (limited)'], ['err', 'Insider transactions (none)'], ['err', 'Earnings calendar (none)'],
      ],
    },
    {
      icon: '🤖', name: 'Claude AI (Anthropic)', sub: 'claude-haiku-5-5 · claude-sonnet-5-5 · claude-opus-5-5 · paid API',
      description: 'AI analysis in the user’s language (Estonian or English). All answers are generated in real time in the role of a stock analyst.',
      tags: [
        ['ok', 'News summary + sentiment'], ['ok', 'Stock analysis card (Sonnet)'], ['ok', '⚡ Why is it moving? (Haiku)'],
        ['ok', 'Metric explanations (Haiku)'], ['ok', 'Portfolio analysis (Sonnet)'], ['ok', 'IPO company description (Haiku)'],
        ['ok', 'AI market overview (Haiku)'], ['ok', 'Agent allocation suggestion (Opus)'],
      ],
    },
  ],
  partsTitle: 'Parts of the app',
  columns: ['Part', 'Source', 'Note'],
  parts: [
    ['Watchlist', 'Finnhub / yfinance', 'Current prices in the side panel, stored per user in the database'],
    ['Company profile', 'Finnhub / yfinance', 'Name, sector, exchange, market cap, website'],
    ['Key metrics', 'Finnhub / yfinance', 'P/E, EPS, P/B, dividend yield, margins, ROE, 52w high/low. Click for an AI explanation'],
    ['Analyst price target', 'yfinance', 'Wall Street consensus mean, highest and lowest target. Shows the upside from the current price'],
    ['AI analysis', 'Claude Sonnet', 'Trend, sentiment, summary, risks. Based on the current price + news'],
    ['Earnings calendar', 'Finnhub', 'History of quarterly results and upcoming dates. Baltic stocks not covered'],
    ['Dividends', 'Finnhub / yfinance', 'Dividend payments of the last 2 years'],
    ['Insider transactions', 'Finnhub', 'Executive buys and sells. US stocks only'],
    ['News', 'Finnhub / yfinance + Claude Haiku', 'News from the last 7 days, AI summary and sentiment'],
    ['⚡ Why is it moving?', 'Claude Haiku', 'Explanation of today’s move based on the news. The button is highlighted when the change is ≥ 1.5%'],
    ['Portfolio', 'Finnhub / yfinance + Claude Sonnet', 'Positions are stored per user in the database. The AI analyses diversification and risks'],
    ['Stock comparison', 'Finnhub / yfinance', 'Two stocks side by side — prices, metrics, margins, price targets. The better value is highlighted in green'],
    ['DCA calculator', '', 'Calculates the final value and profit of regular investing with compound interest'],
    ['IPO calendar', 'Finnhub + Claude Haiku', 'IPOs in the next 90 days. Clicking opens an AI description of the company'],
    ['News feed', 'Finnhub / yfinance', 'News from the last 3 days for all followed stocks in one view, filterable by ticker'],
    ['Sector overview', 'yfinance', 'Day and week return of 11 SPDR sector ETFs. Click to open the ETF details'],
    ['Fear & Greed index', 'yfinance', 'Market sentiment on a 0–100 scale, calculated from VIX, S&P 500 momentum and sector breadth'],
    ['⚡ AI market overview', 'yfinance + Finnhub + Claude Haiku', 'A daily summary of market sentiment, moving sectors and the main news'],
  ],
  limitsTitle: 'Known limitations',
  limits: [
    { icon: '⚠️', title: 'No price chart', text: 'The Finnhub free tier blocks historical candle requests (HTTP 403). A fix would need a paid API key.' },
    { icon: '⚠️', title: 'No earnings calendar for Baltic stocks', text: 'yfinance does not provide structured earnings calendar data for the Baltic exchanges.' },
    { icon: '⚠️', title: 'No insider transactions for Baltic stocks', text: 'Finnhub does not cover the Baltic exchanges, yfinance does not provide insider data.' },
    { icon: '⚠️', title: 'Price targets for US stocks only', text: 'Analyst price targets are only available for larger stocks listed in the US. There is no data for Baltic stocks and smaller companies.' },
    { icon: 'ℹ️', title: 'Prices are not real time', text: 'The Finnhub free tier and yfinance provide prices with a ~15 minute delay on trading days.' },
    { icon: 'ℹ️', title: 'Searching Baltic stocks', text: 'Automatic ticker search only works for US stocks (Finnhub). To add a Baltic stock, enter the full ticker manually (e.g. TSM1T.TL).' },
    { icon: 'ℹ️', title: 'AI analysis is informative, not advice', text: 'Claude does not give buy or sell recommendations. All AI output is an overview based on publicly available information.' },
  ],
}

export const ABOUT: Record<Language, AboutContent> = { et, en }
