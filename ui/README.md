# calmvest-ui

Vue 3 frontend Calmvest rakendusele. Isiklik investeerimisabi rakendus eesti ja inglise keeles.

## Tehnoloogiad

- **Vue 3** + **TypeScript** — komponentpõhine UI
- **Vite** — arendusserver ja build tööriist
- **Axios** — HTTP päringud backendile
- **vue-i18n** — keeletugi (eesti vaikimisi, inglise valikuna)

## Keeletugi

- Tõlked on kaustas `src/i18n/messages/` teemade kaupa; igas failis `et` ja `en` kõrvuti, `en` peab vastama
  `et` struktuurile (puuduv tõlge = buildi viga).
- Kasuta `t` funktsiooni failist `src/i18n` (`import { t } from '../i18n'`): see lubab ainult olemasolevaid võtmeid.
- Numbrite ja kuupäevade vorming: `intlLocale` (`et-EE` / `en-GB`).
- Pikem sisu (Õpi peatükid, Info-vaade) on failides `src/learn.ts`, `src/content/learn.en.ts`, `src/content/about.ts`.
- Serveri teated (`{code, params}`) teeb tekstiks `src/serverMessages.ts`.

## Kiire alustamine

```bash
cd ui

# Installi sõltuvused
npm install

# Käivita arendusserver
npm run dev
```

Rakendus töötab aadressil **http://localhost:5180**

Eeldab, et backend (`api/`) töötab aadressil `http://localhost:8000`.

## Skriptid

```bash
npm run dev      # arendusserver koos hot-reloadiga
npm run build    # tootmisbuild (dist/ kausta)
npm run preview  # eelvaade buildi tulemusest
```

## Projekti struktuur

```
ui/
├── src/
│   ├── main.ts                    # Vue rakenduse sisenemispunkt
│   ├── App.vue                    # Juurkomponent: vaated (`view`), aktsia detailvaade
│   ├── api.ts                     # Kõik API kutsed backendile (Axios; `dashboardApi` ilma laadimisekraanita)
│   ├── types.ts                   # TypeScript tüübid
│   ├── style.css                  # Kõik stiilid ühes failis
│   ├── composables/               # useAuth, useWatchlist, usePortfolioTotals, useLoadingOverlay, useBrokerStatus, useMissingApiKey
│   └── components/
│       ├── AppRail.vue            # Ikoonirada vasakul (navigatsioon, kasutaja menüü)
│       ├── Icon.vue               # Joonikoonid
│       ├── DashboardView.vue      # Avaleht (portfell, agent, turg, jälgimisloend, sündmused, uudised)
│       ├── AgentView.vue          # Agent: ühenduse olek, raha, positsioonid, sakid
│       ├── SettingsView.vue       # Seaded: API võtmed, IBKR ühendus, automaatika, seadete logi
│       ├── PortfolioView.vue      # Portfell (käsitsi + IBKR, valuutad, P&L, AI analüüs)
│       ├── WatchlistView.vue      # Jälgimisloend (lisamine, haldus)
│       ├── WatchlistSidebar.vue   # Kompaktne jälgimisloend aktsia detailvaate kõrval
│       ├── WatchlistFeed.vue      # Uudisvoog
│       ├── SectorOverview.vue     # Sektorid, Fear & Greed, AI turuülevaade
│       ├── CalendarsView.vue      # Kalendrid: tulemused, dividendid, IPO
│       └── ToolsView.vue          # Tööriistad: DCA kalkulaator, aktsiate võrdlus
├── index.html
├── vite.config.ts
└── tsconfig.json
```

## Funktsioonid

**Avaleht** — portfelli kogusumma, agendi olek, Fear & Greed, indeksid, jälgimisloendi suurimad liikujad, portfelli jaotus, tulevad sündmused ja uudised. Iga kaart laeb eraldi.

**Agent** — IBKR konto ühendus (paper), raha ja positsioonid.

**Jälgimisloend** — lisa tickereid ja jälgi hetkehindu ning päevast muutust.

**Aktsia detailvaade** — ettevõtte profiil, põhinäitajad (P/E, EPS, P/B, marginaalid), dividendid, insider tehingud, tulemuste kalender, hinnasihid, AI analüüsikaart, uudised AI kokkuvõttega, päeva hinnaliikumise selgitus.

**Portfell** — positsioonide haldus USD ja EUR valuutas. Näitab hetke hinda, väärtust, kulu, P&L ja P&L% iga positsiooni kohta. Segaportfellil (USD + EUR) arvutatakse kogu portfelli väärtus mõlemas valuutas koos reaalajas EURUSD kursiga. AI portfelli analüüs.

**Turu ülevaade** — S&P 500, Nasdaq 100, Dow Jones indeksid; 11 sektori ETF-ide liikumine; Fear & Greed indeks (VIX + momentum + breadth); AI turuülevaade.

**Uudisvoog** — üldised turuuudised.

**Aktsiate võrdlus** — kõrvuta kuni 4 aktsiat näitajate järgi.

**DCA kalkulaator** — arvuta dollari kulude keskmistamise strateegia tulemus.

**IPO kalender** — eelseisvad börsilejõudmised AI kirjeldusega.

## Balti aktsiad

Tickeri formaat: `TSM1T.TL` (Tallinn), `SAB.RG` (Riia), `TEO1L.VS` (Vilnius), Xetra `VWCE.DE`.

Tickerid lisatakse käsitsi jälgimisloendi vaates või portfelli lisamisel (otsingukasti UI-s ei ole).

## Portfelli valuutatugi

Portfelli positsioonil saab valida USD või EUR valuuta. Kui aktsia kaubeldakse USD-s aga positsioon on EUR-is (nt Nokia NOK), konverteeritakse hetke hind automaatselt EURUSD kursi põhjal.
