import type { AppView, IconName } from './types'
import type { Language } from './i18n'
import { LEARN_CHAPTERS_EN, LEARN_DISCLAIMER_EN } from './content/learn.en'

export type LearnBlock =
  | { kind: 'text'; text: string }
  | { kind: 'tip'; text: string }
  | { kind: 'example'; title: string; rows: [string, string][]; note?: string }
  | { kind: 'steps'; title: string; items: string[]; note?: string }
  | { kind: 'terms'; items: { term: string; text: string }[] }

export interface LearnSection {
  title: string
  blocks: LearnBlock[]
}

export interface LearnAppLink {
  view: AppView
  label: string
  text: string
}

export interface LearnChapter {
  id: string
  title: string
  icon: IconName
  lead: string
  sections: LearnSection[]
  appLinks: LearnAppLink[]
}

export const LEARN_DISCLAIMER =
  'See on üldine teave investeerimise põhimõtetest, mitte isiklik investeerimisnõu. Otsuseid tehes arvesta oma olukorda ja vajadusel küsi nõu asjatundjalt.'

export const LEARN_CHAPTERS: LearnChapter[] = [
  {
    id: 'basics',
    title: 'Alused',
    icon: 'layers',
    lead: 'Mis on investeerimine, millest see koosneb ja miks aeg on investori kõige tähtsam liitlane.',
    sections: [
      {
        title: 'Mis on investeerimine?',
        blocks: [
          { kind: 'text', text: 'Investeerimine tähendab, et paned raha tööle: ostad vara, mis võib aja jooksul väärtust juurde saada või tulu tuua. Tulu tuleb kas vara hinnatõusust (ostad 100 € eest ja hiljem on see 120 € väärt) või väljamaksetest (näiteks dividend või intress).' },
          { kind: 'text', text: 'Hoius pangas on turvaline, aga selle intress jääb sageli hinnatõusule ehk inflatsioonile alla. Kui hinnad tõusevad aastas 3 % ja hoius annab 1 %, siis saad aasta pärast sama raha eest vähem osta kui täna. Investeerimise eesmärk on, et raha ostujõud pika aja jooksul kasvaks.' },
          { kind: 'text', text: 'Hinnaks on risk: investeeringu väärtus kõigub ja võib ajutiselt või ka lõplikult langeda. Seepärast investeeritakse raha, mida lähiaastatel vaja ei lähe, ja hajutatakse see paljude varade vahel.' },
          { kind: 'tip', text: 'Rusikareegel: raha, mida võid vajada järgmise 1–3 aasta jooksul (näiteks ootamatute kulude puhver või korteri sissemakse), hoia pigem hoiusel. Investeeri raha, mille kasutamiseni on vähemalt 5 aastat.' },
        ],
      },
      {
        title: 'Aktsia: osa ettevõttest',
        blocks: [
          { kind: 'text', text: 'Aktsia on osa ettevõtte omandist. Kui ostad ühe Apple\'i aktsia, oled väga väikese osaga Apple\'i omanik. Aktsionärina saad osa ettevõtte kasumist: kas dividendina või selle kaudu, et ettevõte investeerib kasumi kasvu ja aktsia väärtus tõuseb.' },
          { kind: 'text', text: 'Aktsia hind sõltub sellest, kui palju investorid on valmis ettevõtte tulevikukasumi eest maksma. Seepärast liigub hind iga päev: uudised, majandustulemused, intressimäärad ja turu meeleolu muudavad ootusi. Ühe ettevõtte aktsia võib aastaga kahekordistuda, aga ka poole väärtusest kaotada.' },
          { kind: 'text', text: 'Üksikaktsia risk on suur, sest kõik sõltub ühest ettevõttest. Ka suured ja tuntud firmad on läinud pankrotti või kaotanud aastateks suure osa väärtusest. Kui aktsiaid on palju erinevaid, tasakaalustavad ühe ettevõtte probleemid teiste edu.' },
        ],
      },
      {
        title: 'Võlakiri: laen, mille annad sina',
        blocks: [
          { kind: 'text', text: 'Võlakiri on laen, mille investor annab riigile või ettevõttele. Vastu saad regulaarset intressi (kupongi) ja tähtaja lõpus raha tagasi. Näiteks 1000 € väärtusega 5-aastane võlakiri 3 % intressiga maksab igal aastal 30 € ja viie aasta pärast 1000 € tagasi.' },
          { kind: 'text', text: 'Võlakirjad kõiguvad tavaliselt vähem kui aktsiad ja nende tulu on ennustatavam, aga pikas plaanis on oodatav tootlus ka väiksem. Portfellis on nende roll pehmendada aktsiaturu langusi.' },
          { kind: 'text', text: 'Ka võlakirjal on risk. Laenuvõtja ei pruugi suuta tagasi maksta (krediidirisk) ja kui turu intressimäärad tõusevad, langeb varem välja antud madalama intressiga võlakirjade hind (intressirisk). Riigi ja suurte ettevõtete võlakirjad on üldiselt turvalisemad kui väikeste ja nõrgemate laenuvõtjate omad.' },
        ],
      },
      {
        title: 'Fond, ETF ja indeksifond',
        blocks: [
          { kind: 'text', text: 'Fond kogub paljude investorite raha kokku ja ostab selle eest korraga palju erinevaid aktsiaid või võlakirju. Ühe fondiosakuga omad väikest tükki kõigist neist. Nii saad juba väikese summaga laia hajutuse, mida üksikaktsiatega oleks väga kallis ja tülikas ise ehitada.' },
          { kind: 'text', text: 'ETF (Exchange Traded Fund) on fond, millega kaubeldakse börsil nagu aktsiaga: hind muutub päeva jooksul ja osta saab maakleri kaudu igal börsipäeval. ETF-id on enamasti madalate kuludega.' },
          { kind: 'text', text: 'Indeksifond ei proovi valida "parimaid" aktsiaid, vaid ostab kõik aktsiad mingist indeksist. Indeks on nimekiri, mis kirjeldab turgu: näiteks S&P 500 hõlmab 500 suurt USA ettevõtet ja FTSE All-World tuhandeid ettevõtteid üle maailma. Indeksifond saab turu keskmise tootluse, miinus väikesed kulud.' },
          { kind: 'text', text: 'Miks see algajale sobib? Uuringud näitavad järjepidevalt, et enamik aktiivselt juhitud fonde jääb pika aja jooksul pärast kulusid oma võrdlusindeksile alla. Laia indeksifondiga ei pea arvama, milline ettevõte võidab, sest omad neid kõiki.' },
          { kind: 'tip', text: 'Üks laia maailma aktsiaturu ETF (näiteks VWCE) sisaldab ligi 3800 ettevõtet peaaegu 50 riigist (2026. aasta seisuga). See on lihtsaim viis alustada laia hajutusega.' },
        ],
      },
      {
        title: 'Dividend ning koguv ja väljamaksev fond',
        blocks: [
          { kind: 'text', text: 'Dividend on osa ettevõtte kasumist, mille ettevõte maksab aktsionäridele välja, tavaliselt kord kvartalis või aastas. Kõik ettevõtted dividendi ei maksa: kasvavad firmad investeerivad kasumi sageli tagasi ärisse.' },
          { kind: 'text', text: 'Fondid on kahte tüüpi. Väljamaksev fond (Distributing, nimes "Dist") kannab saadud dividendid investori kontole. Koguv fond (Accumulating, nimes "Acc") investeerib dividendid automaatselt fondi tagasi, nii et osaku väärtus kasvab.' },
          { kind: 'text', text: 'Kui sul pole dividende praegu vaja, on koguv fond lihtsam: raha töötab edasi ilma, et peaksid ise midagi tegema. Väljamaksev fond sobib, kui soovid investeeringust regulaarset sissetulekut.' },
        ],
      },
      {
        title: 'Liitintress: miks aeg on nii tähtis',
        blocks: [
          { kind: 'text', text: 'Liitintress tähendab, et tulu teenib omakorda tulu. Kui 1000 € kasvab aastaga 6 % ehk 1060 euroni, kasvab järgmisel aastal juba 1060 €. Alguses on vahe väike, aga aastakümnetega muutub see väga suureks.' },
          {
            kind: 'example',
            title: '10 000 € ühekordne investeering, 6 % aastas',
            rows: [['10 aasta pärast', '≈ 17 908 €'], ['20 aasta pärast', '≈ 32 071 €'], ['30 aasta pärast', '≈ 57 435 €']],
            note: 'Teisel kümnendil kasvab summa rohkem kui esimesel ja kolmandal veel rohkem, kuigi juurde ei lisata ühtki eurot.',
          },
          {
            kind: 'example',
            title: '100 € kuus 20 aastat, 6 % aastas',
            rows: [['Ise sisse makstud', '24 000 €'], ['Väärtus 20 aasta pärast', '≈ 46 204 €'], ['Sellest tulu', '≈ 22 204 €']],
            note: '6 % on näite eeldus, mitte lubadus. Tegelik tootlus kõigub aastati tugevalt: on aastaid +25 % ja aastaid −20 %. Arvutus ei arvesta kulusid ega makse.',
          },
          { kind: 'text', text: 'Järeldus: varakult alustamine on olulisem kui suur summa. Isegi väike igakuine summa, mida investeeritakse järjepidevalt aastaid, kasvab märkimisväärseks.' },
        ],
      },
      {
        title: 'Mõisted lühidalt',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Aktsia', text: 'Osa ettevõtte omandist. Tulu tuleb hinnatõusust ja dividendidest.' },
              { term: 'Võlakiri', text: 'Laen riigile või ettevõttele. Tulu tuleb intressist.' },
              { term: 'Fond', text: 'Ühine rahakott, mis investeerib paljudesse varadesse korraga.' },
              { term: 'ETF', text: 'Börsil kaubeldav fond, mida saab osta nagu aktsiat.' },
              { term: 'Indeks', text: 'Turu osa kirjeldav nimekiri (näiteks S&P 500, FTSE All-World).' },
              { term: 'Indeksifond', text: 'Fond, mis ostab kõik indeksi väärtpaberid ega proovi turgu üle kavaldada.' },
              { term: 'Dividend', text: 'Ettevõtte kasumist aktsionäridele makstav osa.' },
              { term: 'Acc / Dist', text: 'Koguv fond investeerib dividendid tagasi, väljamaksev maksab need välja.' },
              { term: 'Inflatsioon', text: 'Hindade üldine tõus, mis vähendab raha ostujõudu.' },
              { term: 'Liitintress', text: 'Tulu, mis teenib omakorda tulu. Mõju kasvab ajaga.' },
              { term: 'Maakler', text: 'Ettevõte, mille kaudu väärtpabereid ostetakse ja hoitakse (näiteks Interactive Brokers).' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'tools', label: 'DCA kalkulaator', text: 'Arvuta, kuhu regulaarne igakuine investeerimine sinu summa ja perioodiga jõuab.' },
      { view: 'agent', label: 'Agendi mudelportfellid', text: 'Valmis jaotused laia maailma aktsia- ja võlakirjafondiga (Strateegia sakk).' },
      { view: 'portfolio', label: 'Portfell', text: 'Pane kirja oma investeeringud ja jälgi nende väärtust.' },
    ],
  },
  {
    id: 'risk',
    title: 'Risk ja tootlus',
    icon: 'activity',
    lead: 'Miks suurem oodatav tootlus tähendab alati suuremat kõikumist, kuidas aeg ja hajutamine riski vähendavad ja kuidas leida endale sobiv riskitase.',
    sections: [
      {
        title: 'Mis on risk?',
        blocks: [
          { kind: 'text', text: 'Investeerimises tähendab risk eelkõige seda, et tulemus pole ette teada. Investeeringu väärtus kõigub: mõnel aastal tõuseb tugevalt, mõnel langeb. Seda kõikumist nimetatakse volatiilsuseks. Mida suurem on volatiilsus, seda laiemas vahemikus võib väärtus mingil hetkel olla.' },
          { kind: 'text', text: 'Oluline on eristada ajutist langust ja püsivat kaotust. Kui laia maailma aktsiaturu fond langeb 30 %, on see ajutine langus: fondis on endiselt tuhanded ettevõtted, mis teenivad kasumit, ja ajaloos on turg sellistest langustest taastunud. Püsiv kaotus tekib siis, kui ettevõte läheb pankrotti või kui investor müüb languse ajal paanikas ja ei osta enam tagasi.' },
          { kind: 'tip', text: 'Suurim risk algaja investori jaoks ei ole sageli turg ise, vaid enda reaktsioon: müümine languse põhjas ja ostmine tipus.' },
        ],
      },
      {
        title: 'Risk ja oodatav tootlus käivad koos',
        blocks: [
          { kind: 'text', text: 'Investorid nõuavad suurema riski eest suuremat oodatavat tasu. Seepärast on varaklassidel selge järjekord: hoius on kõige kindlam, aga annab kõige vähem; võlakirjad kõiguvad mõõdukalt ja annavad mõõdukalt; aktsiad kõiguvad kõige rohkem, aga on pika aja jooksul andnud kõige suuremat tootlust.' },
          { kind: 'text', text: 'Kõrget tootlust ilma riskita ei ole olemas. Kui keegi lubab kindlat ja suurt tootlust, on see hoiatusmärk: kas risk on peidetud või on tegu pettusega.' },
          {
            kind: 'example',
            title: 'Kaks suurt langust USA aktsiaturul (S&P 500 indeks)',
            rows: [['2007–2009 finantskriis', 'umbes −57 %'], ['Põhjast tagasi eelmise tipuni', 'umbes 4 aastat'], ['2020 koroonakriis', 'umbes −34 % kuuga'], ['Põhjast tagasi eelmise tipuni', 'umbes 5 kuud']],
            note: 'Langused on vältimatu osa aktsiaturust. Need, kes langustel ei müünud, said taastumise täielikult kaasa. Taastumise kiirus on iga kord erinev ja ette teadmata.',
          },
        ],
      },
      {
        title: 'Investeerimisperiood: aeg vähendab riski',
        blocks: [
          { kind: 'text', text: 'Ühe aasta lõikes võib aktsiaturg olla väga suures plussis või miinuses. Mida pikem on periood, seda rohkem head ja halvad aastad üksteist tasakaalustavad. Ajaloos on laia USA aktsiaturu iga 20-aastane periood (koos dividendidega) lõppenud plussis, kuigi nende sees on olnud ka väga raskeid aastaid. See ei ole garantii tulevikuks, aga näitab, miks aktsiad sobivad pikaajaliseks rahaks.' },
          { kind: 'text', text: 'Seepärast sõltub sobiv riskitase sellest, millal raha vaja läheb. Kui raha on vaja kolme aasta pärast, võib suur langus tabada just valel hetkel ja taastumiseks ei jää aega. Kui raha on vaja 25 aasta pärast, on ajutistel langustel palju vähem tähtsust.' },
          {
            kind: 'example',
            title: 'Üldine suunis: periood ja aktsiate osakaal',
            rows: [['Alla 3 aasta', 'pigem hoius, aktsiaid vähe või üldse mitte'], ['3–7 aastat', 'aktsiaid ja võlakirju umbes pooleks'], ['Üle 7 aasta', 'valdavalt aktsiad'], ['Üle 15 aasta', 'aktsiad võivad olla 80–100 %']],
            note: 'See on lähtepunkt, mitte reegel. Lõplik jaotus sõltub ka sellest, kui hästi talud kõikumist.',
          },
        ],
      },
      {
        title: 'Hajutamine: ära pane kõiki mune ühte korvi',
        blocks: [
          { kind: 'text', text: 'Hajutamine tähendab raha jagamist paljude erinevate investeeringute vahel. Kui ühel läheb halvasti, ei kaota sa kõike. Hajutada saab mitmel tasandil:' },
          { kind: 'text', text: 'Ettevõtete vahel: üks aktsia võib kaotada 80 %, aga tuhandest ettevõttest koosnevas fondis on ühe mõju tühine. Sektorite vahel: tehnoloogia, tervishoid, pangandus ja energia liiguvad sageli erinevalt. Riikide vahel: ühe riigi majanduskriis ei taba kogu maailma ühtemoodi. Varaklasside vahel: võlakirjad on aktsiaturu langustel sageli stabiilsemad.' },
          { kind: 'text', text: 'Lai maailma aktsiaturu ETF annab kolm esimest tasandit korraga. Neljanda saab, kui lisad võlakirjafondi. Seepärast koosnevad agendi mudelportfellid just kahest fondist.' },
          { kind: 'tip', text: 'Paljude erinevate fondide ostmine ei tähenda automaatselt paremat hajutust. Viis USA suurettevõtete fondi sisaldavad sageli samu aktsiaid. Oluline on, mida fondid sisaldavad, mitte nende arv.' },
        ],
      },
      {
        title: 'Valuutarisk',
        blocks: [
          { kind: 'text', text: 'Kui sinu kulud on eurodes, aga investeering on teises valuutas, mõjutab tulemust ka vahetuskurss. USA aktsia võib dollarites tõusta, aga kui dollar samal ajal euro suhtes nõrgeneb, on eurodes tulemus väiksem.' },
          {
            kind: 'example',
            title: 'USA aktsia euroinvestori vaates',
            rows: [['Aktsia hind dollarites', '+10 %'], ['Dollar euro suhtes', '−10 %'], ['Tulemus eurodes', 'umbes −1 %']],
            note: 'Valuutakursi mõju võib olla ka positiivne: kui dollar tugevneb, suureneb tulemus eurodes.',
          },
          { kind: 'text', text: 'Ka eurodes kaubeldav maailma aktsiafond (näiteks VWCE Xetras) sisaldab dollari-, jeeni- ja muudes valuutades ettevõtteid, nii et valuutarisk on selle sees olemas. Aktsiate puhul peetakse seda pika aja jooksul vastuvõetavaks, sest kursid kipuvad tasakaalustuma. Võlakirjade puhul on valuutakõikumine nende väikese tootlusega võrreldes suur, seepärast kasutatakse sageli euro vastu riskimaandatud (hedged) võlakirjafonde, näiteks VAGF.' },
        ],
      },
      {
        title: 'Riskitaluvus: kui palju kõikumist sa välja kannatad?',
        blocks: [
          { kind: 'text', text: 'Riskitaluvusel on kaks poolt. Riskivõime näitab, kui palju sa saad rahaliselt kaotust kanda: kas sul on stabiilne sissetulek, puhver ootamatuteks kuludeks ja pikk periood. Riskivalmidus näitab, kui palju kõikumist sa emotsionaalselt talud, ilma et teeksid paanikas otsuseid.' },
          { kind: 'text', text: 'Kasulik on mõelda mitte protsentides, vaid eurodes. Kujuta ette, et oled aastaid investeerinud ja portfell langeb mõne kuuga. Kas jätkaksid rahulikult igakuist investeerimist või tahaksid kõik maha müüa?' },
          {
            kind: 'example',
            title: '10 000 € portfell, aktsiaturg langeb 30 %',
            rows: [['100 % aktsiad', 'umbes −3000 €'], ['60 % aktsiad, 40 % võlakirjad', 'umbes −1800 €'], ['40 % aktsiad, 60 % võlakirjad', 'umbes −1200 €']],
            note: 'Arvutus eeldab, et võlakirjad jäävad samal ajal paigale. Tegelikkuses võivad need veidi tõusta või ka langeda.',
          },
          { kind: 'text', text: 'Parim jaotus on see, millest sa ka halbadel aegadel kinni pead. Veidi madalama riskiga portfell, mida hoiad järjepidevalt, annab tavaliselt parema tulemuse kui agressiivne portfell, mille müüd esimese suure languse ajal.' },
        ],
      },
      {
        title: 'Mõisted lühidalt',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Volatiilsus', text: 'Investeeringu väärtuse kõikumise ulatus.' },
              { term: 'Langus (drawdown)', text: 'Kui palju väärtus on tipust allapoole kukkunud.' },
              { term: 'Varaklass', text: 'Sarnaste investeeringute rühm: aktsiad, võlakirjad, hoiused, kinnisvara.' },
              { term: 'Hajutamine', text: 'Raha jagamine paljude erinevate investeeringute vahel.' },
              { term: 'Investeerimisperiood', text: 'Aeg, mille pärast raha vaja läheb.' },
              { term: 'Valuutarisk', text: 'Vahetuskursi mõju tulemusele, kui investeering on teises valuutas.' },
              { term: 'Riskimaandus (hedged)', text: 'Fond kasutab tehinguid, mis vähendavad valuutakursi mõju.' },
              { term: 'Riskivõime', text: 'Kui palju kaotust saad rahaliselt kanda.' },
              { term: 'Riskivalmidus', text: 'Kui palju kõikumist talud emotsionaalselt.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agendi AI soovitus', text: 'Küsimustik periood, risk 1–5 ja võlakirjad annab sulle sobiva jaotuse ettepaneku (Strateegia sakk).' },
      { view: 'sectors', label: 'Sektorid', text: 'Vaata, kuidas eri sektorid samal ajal erinevalt liiguvad.' },
      { view: 'portfolio', label: 'Portfell', text: 'Kontrolli, kui hajutatud sinu praegune portfell on.' },
    ],
  },
  {
    id: 'start',
    title: 'Kuidas alustada',
    icon: 'flag',
    lead: 'Samm-sammult: mida korda teha enne esimest ostu, kuidas valida jaotus, kuidas regulaarselt investeerida ja kuidas portfelli aja jooksul hoida.',
    sections: [
      {
        title: '1. Pane rahaasjad korda',
        blocks: [
          { kind: 'text', text: 'Enne investeerimist tasub kontrollida kahte asja. Esiteks kõrge intressiga võlad: krediitkaardi, järelmaksu ja kiirlaenu intress on sageli 15–30 % aastas. Selle tagasimaksmine on kindel "tootlus", mida ükski investeering usaldusväärselt ei anna. Kodulaen on teine teema: selle intress on madalam ja paljud investeerivad samal ajal, kui laenu tagasi maksavad.' },
          { kind: 'text', text: 'Teiseks puhver ootamatuteks kuludeks: raha, mis katab umbes 3–6 kuu elamiskulud ja on kiiresti kättesaadav, näiteks hoiusel. Puhver tähendab, et katkine auto või töökaotus ei sunni sind investeeringuid müüma just siis, kui turg on all.' },
          { kind: 'tip', text: 'Kui puhver on olemas ja kallid võlad makstud, võib investeerimisega alustada ka väikese summaga. Ei pea ootama, kuni kogunenud on "piisavalt" raha.' },
        ],
      },
      {
        title: '2. Pane paika eesmärk ja periood',
        blocks: [
          { kind: 'text', text: 'Vasta endale kolmele küsimusele: milleks see raha on (pension, kodu sissemakse, laste haridus või lihtsalt vara kasvatamine), millal seda vaja läheb ja kui palju saad igas kuus kõrvale panna.' },
          { kind: 'text', text: 'Eri eesmärkidel võib olla eri jaotus. Pensioniraha, mida vajad 25 aasta pärast, võib olla peaaegu täielikult aktsiates. Raha, mida vajad 4 aasta pärast korteri ostuks, peaks olema palju ettevaatlikumalt paigutatud. Kui eesmärke on mitu, on lihtsam neid eraldi hoida ja jälgida.' },
        ],
      },
      {
        title: '3. Vali varade jaotus',
        blocks: [
          { kind: 'text', text: 'Varade jaotus ehk see, kui suur osa on aktsiates ja kui suur võlakirjades, mõjutab tulemust rohkem kui see, millise konkreetse fondi valid. Eelmises peatükis kirjeldatud periood ja riskitaluvus annavad lähtepunkti.' },
          {
            kind: 'example',
            title: 'Lihtsad jaotused kahe fondiga',
            rows: [['Konservatiivne', '40 % aktsiad · 60 % võlakirjad'], ['Tasakaalus', '60 % aktsiad · 40 % võlakirjad'], ['Kasvule suunatud', '90 % aktsiad · 10 % võlakirjad'], ['Ainult aktsiad', '100 % aktsiad']],
            note: 'Need on samad jaotused, mida pakuvad agendi mudelportfellid: aktsiad VWCE (kogu maailm), võlakirjad VAGF (maailma võlakirjad, euro vastu riskimaandatud).',
          },
          { kind: 'text', text: 'Lihtne jaotus kahe laia fondiga on algajale täiesti piisav ja paljudele ka pikemas plaanis. Keerukam portfell ei ole automaatselt parem: iga lisafond tähendab rohkem otsuseid, rohkem jälgimist ja sageli rohkem kattuvust.' },
        ],
      },
      {
        title: '4. Investeeri regulaarselt',
        blocks: [
          { kind: 'text', text: 'Regulaarne investeerimine (inglise keeles dollar-cost averaging, DCA) tähendab, et investeerid kindla summa kindlal ajal, näiteks iga kuu palgapäeval, sõltumata sellest, mida turg teeb. Nii ei pea kunagi otsustama, kas praegu on "hea hetk".' },
          { kind: 'text', text: 'Kuna summa on alati sama, ostad odava hinnaga rohkem ja kalli hinnaga vähem osakuid. Seetõttu tuleb sinu keskmine ostuhind veidi madalam kui hindade lihtne keskmine.' },
          {
            kind: 'example',
            title: '100 € kuus, fondi hind kõigub',
            rows: [['1. kuu, hind 10 €', '10 osakut'], ['2. kuu, hind 8 €', '12,5 osakut'], ['3. kuu, hind 12,50 €', '8 osakut'], ['Kokku 300 €', '30,5 osakut'], ['Sinu keskmine hind', '≈ 9,84 €'], ['Hindade keskmine', '≈ 10,17 €']],
          },
          { kind: 'text', text: 'Kui sul on korraga suurem summa (näiteks pärand või boonus), on ajalooliselt kõik korraga investeerimine andnud enamasti parema tulemuse, sest turg on rohkem aega tõusnud kui langenud. Samas on summa jagamine mõne kuu peale täiesti mõistlik, kui see aitab sul rahulikult magada ja otsusest kinni pidada.' },
          { kind: 'tip', text: 'Automatiseeri: püsikorraldus maakleri kontole palgapäeval ja ost kohe pärast seda. Mida vähem otsuseid pead iga kuu tegema, seda väiksem on kiusatus turgu ajastada.' },
        ],
      },
      {
        title: '5. Vali maakler ja tee esimene ost',
        blocks: [
          { kind: 'text', text: 'Maakler on ettevõte, mille kaudu väärtpabereid ostad ja hoiad. Valides vaata, et maakler oleks finantsjärelevalve all, et tasud (tehingutasu, hoiutasu, valuutavahetus) oleksid väikesed ja et pakutaks fonde, mida soovid osta. EL-i jaeklient saab osta UCITS fonde, mitte USA-s registreeritud ETF-e (sellest täpsemalt peatükis "Euroopa investor").' },
          { kind: 'text', text: 'Fondi leiad kõige kindlamalt ISIN-koodi järgi. See on 12-märgiline rahvusvaheline kood, mis on igal väärtpaberil unikaalne. Näiteks VWCE kood on IE00BK5BQT80. Ühel fondil võib olla mitu tickerit eri börsidel, aga ISIN on üks.' },
          { kind: 'text', text: 'Orderi tüüp: turuorder ostab kohe hetke parima hinnaga, limiitorder ainult siis, kui hind on sinu määratud piiri sees. Limiitorder kaitseb ootamatu hinna eest, eriti väiksema kauplemismahuga fondide puhul ja börsi avamise ajal. Agent kasutab alati limiitorderit.' },
          {
            kind: 'steps',
            title: 'Esimene ost samm-sammult',
            items: ['Kanna raha maakleri kontole', 'Otsi fond ISIN-koodi järgi', 'Vali börs ja valuuta (näiteks Xetra, EUR)', 'Vali limiitorder, hind veidi üle viimase hinna', 'Sisesta kogus ja kontrolli summat', 'Kinnita ja kontrolli, kas order täitus'],
            note: 'Osta börsi lahtiolekuajal. Xetra on avatud tööpäeviti 9:00–17:30 Saksa aja järgi.',
          },
        ],
      },
      {
        title: '6. Hoia jaotust: tasakaalustamine',
        blocks: [
          { kind: 'text', text: 'Aja jooksul liigub portfelli jaotus sihist eemale, sest aktsiad ja võlakirjad kasvavad erineva kiirusega. Kui aktsiad tõusevad tugevalt, muutub portfell märkamatult riskantsemaks, kui algselt plaanisid.' },
          {
            kind: 'example',
            title: '10 000 € portfell, siht 60/40',
            rows: [['Algus', '6000 € aktsiad · 4000 € võlakirjad'], ['Aktsiad +20 %, võlakirjad 0 %', '7200 € · 4000 €'], ['Uus jaotus', '≈ 64 % · 36 %']],
            note: 'Sihtjaotuse taastamiseks tuleks järgmised sissemaksed suunata võlakirjadesse, kuni jaotus on taas 60/40.',
          },
          { kind: 'text', text: 'Tasakaalustamiseks on kaks viisi. Lihtsam on suunata uus raha sellesse osasse, mis on sihist maas. Nii pole vaja midagi müüa. Teine viis on kord aastas müüa seda, mida on liiga palju, ja osta seda, mida on liiga vähe. Agendi strateegia teeb esimest: iga ettepanek ostab seda, mis on sihist kõige rohkem maas.' },
          { kind: 'tip', text: 'Tasakaalustamine sunnib sind loomulikul moel ostma odavalt ja müüma kallilt, sest ostad seda, mis on vähem tõusnud.' },
        ],
      },
      {
        title: 'Mõisted lühidalt',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Puhver', text: '3–6 kuu elamiskulud kiiresti kättesaadavas kohas.' },
              { term: 'Varade jaotus', text: 'Kuidas raha on jagatud aktsiate, võlakirjade ja muu vahel.' },
              { term: 'DCA', text: 'Regulaarne investeerimine kindla summaga kindlal ajal.' },
              { term: 'ISIN', text: 'Väärtpaberi unikaalne 12-märgiline kood (näiteks IE00BK5BQT80).' },
              { term: 'Ticker', text: 'Börsil kasutatav lühinimi (näiteks VWCE). Võib eri börsidel erineda.' },
              { term: 'Turuorder', text: 'Ost kohe hetke parima hinnaga.' },
              { term: 'Limiitorder', text: 'Ost ainult siis, kui hind on määratud piiri sees.' },
              { term: 'Tasakaalustamine', text: 'Portfelli viimine tagasi sihtjaotusele.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agendi strateegia', text: 'Vali mudelportfell või lase AI-l jaotus soovitada. Agent teeb ostuettepanekuid ja tasakaalustab uue rahaga.' },
      { view: 'tools', label: 'DCA kalkulaator', text: 'Arvuta oma igakuise summa ja perioodi tulemus.' },
      { view: 'portfolio', label: 'Portfell', text: 'Jälgi, kui kaugel on sinu tegelik jaotus sihist.' },
    ],
  },
  {
    id: 'costs',
    title: 'Kulud',
    icon: 'percent',
    lead: 'Tootlust ei saa kontrollida, kulusid saab. Miks väiksed protsendid muutuvad aastakümnetega suurteks summadeks ja kuidas kulusid madalal hoida.',
    sections: [
      {
        title: 'Miks kulud on nii olulised?',
        blocks: [
          { kind: 'text', text: 'Turu tootlus on ebakindel: ühel aastal +20 %, teisel −10 %. Kulud on aga kindlad. Neid makstakse igal aastal, nii headel kui halbadel aastatel. Iga euro, mis läheb tasudeks, ei kasva enam liitintressiga edasi.' },
          { kind: 'text', text: 'Seepärast on kulude vähendamine üks väheseid asju, mis tõstab sinu oodatavat tulemust kindlalt. Kõrgemad kulud ei tähenda paremat fondi. Pigem vastupidi: uuringud näitavad, et madalate kuludega fondid on pika aja jooksul keskmiselt paremini hakkama saanud.' },
        ],
      },
      {
        title: 'Kulusuhe (TER, jooksvad tasud)',
        blocks: [
          { kind: 'text', text: 'Kulusuhe (Total Expense Ratio, TER) on fondi aastane haldustasu protsendina sinu investeeringu väärtusest. Seda ei näe arvena: fond võtab selle igapäevaselt fondi varadest ja see on juba osaku hinnas sees. Seepärast on lihtne seda märkamata jätta.' },
          { kind: 'text', text: 'Laiade indeksi-ETF-ide kulusuhe on tavaliselt 0,05–0,3 % aastas. Aktiivselt juhitud fondidel ja paljudel pankade fondidel on see sageli 1–2 %. Vahe tundub väike, aga pika aja jooksul on see väga suur.' },
          {
            kind: 'example',
            title: '10 000 € 30 aastat, turu tootlus 6 % aastas',
            rows: [['Ilma kuludeta', '≈ 57 435 €'], ['Kulusuhe 0,2 %', '≈ 54 271 €'], ['Kulusuhe 1 %', '≈ 43 219 €'], ['Kulusuhe 1,5 %', '≈ 37 453 €']],
            note: 'Vahe 0,2 % ja 1,5 % fondi vahel on umbes 16 800 €, rohkem kui algne investeering. Arvutus lahutab kulusuhte igal aastal tootlusest.',
          },
          { kind: 'tip', text: 'Agendi mudelportfellide fondide (VWCE ja VAGF) kulusuhe on alla 0,25 % aastas. Täpse ja värske numbri leiad fondi infolehelt (KID või factsheet).' },
        ],
      },
      {
        title: 'Tehingutasud',
        blocks: [
          { kind: 'text', text: 'Maakler võtab iga ostu ja müügi eest tasu. See võib olla fikseeritud summa, protsent tehingu summast või mõlema kombinatsioon koos miinimumtasuga. Miinimumtasu teeb väikesed tehingud protsentuaalselt kalliks.' },
          {
            kind: 'example',
            title: 'Sama tasu, erinev tehingu summa (näide: 3 € tehingu kohta)',
            rows: [['Ost 50 €', '6 % summast'], ['Ost 200 €', '1,5 % summast'], ['Ost 500 €', '0,6 % summast'], ['Ost 1000 €', '0,3 % summast']],
            note: 'Tasu suurus on näide. Vaata oma maakleri hinnakirja, sest tasud erinevad börsi ja valuuta järgi.',
          },
          { kind: 'text', text: 'Kui tehingutasu on suhteliselt suur, võib olla mõistlikum osta harvem ja suurema summaga, näiteks iga kahe-kolme kuu tagant, mitte iga kuu väikese summaga. Ka agendi seadetes "summa korraga" määrab, kui suure ostu agent korraga ette paneb.' },
        ],
      },
      {
        title: 'Valuutavahetus',
        blocks: [
          { kind: 'text', text: 'Kui su raha on eurodes, aga ostad dollarites kaubeldavat aktsiat, tuleb raha enne vahetada. Maakler võtab selle eest tasu või kasutab turukursist halvemat kurssi. Müües vahetad raha tagasi ja maksad uuesti.' },
          { kind: 'text', text: 'Seda kulu saab vältida, kui ostad fondi, millega kaubeldakse eurodes, näiteks Xetras. Fondi sees olevad aktsiad on küll eri valuutades, aga sina ostad ja müüd eurodes ning ise valuutat vahetama ei pea.' },
        ],
      },
      {
        title: 'Hinnavahe (spread)',
        blocks: [
          { kind: 'text', text: 'Börsil on igal hetkel kaks hinda: kõrgeim hind, mida ostjad on valmis maksma (bid), ja madalaim hind, millega müüjad on valmis müüma (ask). Nende vahe on hinnavahe. Turuorderiga ostes maksad ask-hinda ja kohe müües saaksid bid-hinna, nii et vahe on sinu kulu.' },
          { kind: 'text', text: 'Suurte ja populaarsete ETF-ide hinnavahe on põhitunnil väga väike. Väikese kauplemismahuga fondidel ning börsi avamise ja sulgemise ajal võib see olla märgatavalt suurem. Limiitorder aitab vältida halba hinda.' },
          { kind: 'tip', text: 'Osta pigem börsipäeva keskel, mitte kohe avamisel. Xetras sobib selleks näiteks aeg 10:00–17:00 Saksa aja järgi.' },
        ],
      },
      {
        title: 'Peidetud ja kallid tooted',
        blocks: [
          { kind: 'text', text: 'Mõnel investeerimistootel on lisaks haldustasule sisenemistasu (protsent igast sissemaksest), väljumistasu või tulemustasu. Mõned investeerimis- ja kindlustustooted ühendavad mitu kihti tasusid, mis kokku võivad ulatuda 2–3 %-ni aastas.' },
          { kind: 'text', text: 'Enne ostu küsi alati: milline on kogukulu aastas protsentides ja kas on sisenemis- või väljumistasu? EL-is peab jaeinvestorile pakutava fondi kohta olema põhiteabedokument (KID), kus kulud on kirjas ühtsel kujul.' },
        ],
      },
      {
        title: 'Kuidas kulusid madalal hoida',
        blocks: [
          {
            kind: 'steps',
            title: 'Meelespea',
            items: [
              'Eelista laiu indeksi-ETF-e, mille kulusuhe on alla 0,3 %',
              'Vali maakler, mille tehingu- ja hoiutasud on väikesed',
              'Ära osta nii väikeste summadega, et miinimumtasu moodustab suure osa',
              'Osta eurodes kaubeldavaid fonde, kui see on võimalik',
              'Kasuta limiitorderit ja ära kauple kohe börsi avamisel',
              'Ära kauple tihti: iga ost ja müük maksab',
            ],
          },
        ],
      },
      {
        title: 'Mõisted lühidalt',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Kulusuhe (TER)', text: 'Fondi aastane haldustasu protsendina investeeringu väärtusest.' },
              { term: 'Tehingutasu', text: 'Maakleri tasu iga ostu ja müügi eest.' },
              { term: 'Miinimumtasu', text: 'Väikseim tasu, mida maakler võtab tehingu summast sõltumata.' },
              { term: 'Valuutavahetuse tasu', text: 'Kulu, kui raha tuleb ostuks teise valuutasse vahetada.' },
              { term: 'Hinnavahe (spread)', text: 'Ostu- ja müügihinna vahe börsil.' },
              { term: 'Sisenemistasu', text: 'Ühekordne tasu protsendina sissemaksest.' },
              { term: 'KID', text: 'Põhiteabedokument, kus fondi riskid ja kulud on kirjas ühtsel kujul.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'tools', label: 'DCA kalkulaator', text: 'Võrdle, kui palju tulemus muutub, kui oodatav tootlus on kulude võrra väiksem.' },
      { view: 'agent', label: 'Agendi limiidid ja strateegia', text: '"Summa korraga" ja hinnahälbe limiit aitavad hoida tehingutasud ja hinnavahe kontrolli all.' },
    ],
  },
  {
    id: 'europe',
    title: 'Euroopa investor',
    icon: 'globe',
    lead: 'Miks Euroopa jaeinvestor ei saa osta USA fonde, mis on UCITS ETF, kuidas valida õige börs ja valuuta ning kuidas sinu raha on kaitstud.',
    sections: [
      {
        title: 'Miks USA fondid pole saadaval?',
        blocks: [
          { kind: 'text', text: 'Paljud investeerimisraamatud ja foorumid soovitavad USA fonde nagu VOO, VTI või VT. Euroopa Liidus elava jaeinvestorina sa neid tavaliselt osta ei saa. Põhjus on EL-i reegel (PRIIPs määrus): jaeinvestorile pakutava fondi kohta peab olema põhiteabedokument ehk KID (Key Information Document) kindlal kujul ja keeles. USA fondid sellist dokumenti ei koosta, sest nad ei müü end Euroopas.' },
          { kind: 'text', text: 'Maakler peab reeglit täitma ja lükkab sellise ostu tagasi. Nii juhtus ka selle rakenduse agendiga: esimene paper-order USA fondile VXUS lükati tagasi teatega, et KID puudub ja klient ei ole sellise toote ostmiseks sobiv.' },
          { kind: 'text', text: 'Piirang puudutab fonde, mitte üksikaktsiaid. USA ettevõtete aktsiaid (näiteks Apple või Microsoft) saab EL-i jaeinvestor osta tavapäraselt. Sama USA turu saab fondina kätte Euroopa UCITS ETF-i kaudu.' },
          { kind: 'tip', text: 'See ei ole puudus: Euroopa fondid katavad samad indeksid (S&P 500, kogu maailm, võlakirjad) ja on sageli sama madalate kuludega.' },
        ],
      },
      {
        title: 'Mis on UCITS?',
        blocks: [
          { kind: 'text', text: 'UCITS (Undertakings for Collective Investment in Transferable Securities) on EL-i fondide raamistik ja kvaliteedimärk. UCITS fond peab täitma ranged reeglid: raha tuleb hajutada (ühte ettevõttesse võib panna vaid piiratud osa), fondi varad hoiab sõltumatu depositaar fondivalitsejast eraldi ning fond on finantsjärelevalve all ja peab avalikustama oma kulud ja riskid.' },
          { kind: 'text', text: 'Enamik Euroopas müüdavatest ETF-idest on UCITS fondid ja asuvad Iirimaal või Luksemburgis. Fondi nimes on see tavaliselt kirjas, näiteks "Vanguard FTSE All-World UCITS ETF".' },
        ],
      },
      {
        title: 'Fondi asukohamaa ja ISIN',
        blocks: [
          { kind: 'text', text: 'Fondi ISIN-koodi kaks esimest tähte näitavad, millises riigis fond on registreeritud. IE tähendab Iirimaad, LU Luksemburgi ja US Ameerika Ühendriike. Nii saad kiiresti kontrollida, kas tegu on Euroopa fondiga.' },
          {
            kind: 'example',
            title: 'ISIN-kood ja asukohamaa',
            rows: [['VWCE (maailma aktsiad)', 'IE00BK5BQT80 · Iirimaa'], ['VAGF (maailma võlakirjad)', 'IE00BG47KH54 · Iirimaa'], ['VTI (USA aktsiad)', 'US9229087690 · USA']],
            note: 'Kaks esimest on UCITS fondid ja EL-i jaeinvestorile kättesaadavad. Kolmas on USA fond, mida osta ei saa.',
          },
        ],
      },
      {
        title: 'Börs, ticker ja valuuta',
        blocks: [
          { kind: 'text', text: 'Üks ja sama fond on sageli noteeritud mitmel börsil ja eri valuutades. Igal börsil võib olla oma ticker, aga ISIN on kõikjal sama. Osakud on samad: erinevus on vaid selles, kus ja millises valuutas sa nendega kaupled.' },
          {
            kind: 'example',
            title: 'Vanguard FTSE All-World (koguv), ISIN IE00BK5BQT80',
            rows: [['Xetra (Saksamaa)', 'VWCE · EUR'], ['London', 'VWRA · USD'], ['Amsterdam, Milano jt', 'eurodes']],
          },
          { kind: 'text', text: 'Euroinvestorile on tavaliselt mõistlik valida eurodes noteering suurel börsil. Nii ei pea iga ostu juures valuutat vahetama ning suure kauplemismahu tõttu on hinnavahe väike. Xetra on üks Euroopa suurimaid ETF-ide kauplemiskohti ja seepärast kasutab ka agent Xetra noteeringuid.' },
          { kind: 'text', text: 'Pane tähele: kauplemisvaluuta ja fondi valuuta on eri asjad. VWCE kauplemisvaluuta on euro, aga fondi arvestusvaluuta on dollar ja fond sisaldab aktsiaid paljudes valuutades. Eurodes ostmine säästab vahetustasu, aga ei kaota valuutariski (vaata peatükki "Risk ja tootlus").' },
        ],
      },
      {
        title: 'Kuidas õiget fondi leida',
        blocks: [
          { kind: 'text', text: 'Fonde saab võrrelda fondide otsingulehtedel (näiteks justETF) ja fondivalitseja kodulehel. Kõige olulisem teave on fondi infolehel (factsheet) ja põhiteabedokumendis (KID).' },
          {
            kind: 'steps',
            title: 'Mida kontrollida',
            items: [
              'Kas nimes on UCITS ja ISIN algab IE või LU-ga',
              'Millist indeksit fond järgib ja kui lai see on',
              'Kulusuhe (TER): laial indeksifondil alla 0,3 %',
              'Fondi suurus: mitmesaja miljoni või miljardi euro suurune fond on stabiilsem',
              'Koguv (Acc) või väljamaksev (Dist)',
              'Kas maakler pakub seda eurodes ja suurel börsil, näiteks Xetras',
            ],
          },
          { kind: 'text', text: 'Infolehelt näed ka replikatsiooniviisi. Füüsiline replikatsioon tähendab, et fond ostab päriselt indeksi aktsiad. Sünteetiline replikatsioon tähendab, et fond saavutab indeksi tootluse lepingute kaudu. Algajale on füüsiline replikatsioon lihtsamini mõistetav.' },
        ],
      },
      {
        title: 'Kuidas sinu raha on kaitstud',
        blocks: [
          { kind: 'text', text: 'Fondi varad ei kuulu fondivalitsejale. UCITS fondi aktsiaid hoiab depositaar eraldi ja kui fondivalitseja peaks pankrotti minema, kuuluvad fondi varad endiselt osakuomanikele.' },
          { kind: 'text', text: 'Ka maakler peab hoidma klientide väärtpabereid ja raha oma varadest eraldi. Kui maakler peaks pankrotti minema, ei ole sinu ostetud osakud maakleri vara. Lisaks on EL-is investorite hüvitusskeemid, mis hüvitavad kahju, kui maakler ei suuda pankroti või rikkumise tõttu sinu vara tagastada. EL-i miinimum on 20 000 € investori kohta. Mõnes riigis hüvitatakse 90 % nõudest ja täpsed tingimused sõltuvad riigist ja maaklerist.' },
          { kind: 'tip', text: 'Investorikaitse ei kaitse turu languse eest. See kaitseb olukorras, kus vahendaja ei suuda sinu vara tagastada. Väärtuse kõikumise risk jääb alati investorile.' },
        ],
      },
      {
        title: 'Mõisted lühidalt',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'UCITS', text: 'EL-i fondide raamistik ranged hajutus-, järelevalve- ja avalikustamisreeglitega.' },
              { term: 'KID', text: 'Põhiteabedokument, mis peab EL-is olema iga jaeinvestorile pakutava fondi kohta.' },
              { term: 'PRIIPs', text: 'EL-i määrus, mis nõuab KID-i olemasolu.' },
              { term: 'Asukohamaa', text: 'Riik, kus fond on registreeritud (ISIN-i kaks esimest tähte).' },
              { term: 'Noteering', text: 'Fondi kauplemine konkreetsel börsil kindlas valuutas.' },
              { term: 'Kauplemisvaluuta', text: 'Valuuta, milles börsil ostad ja müüd.' },
              { term: 'Fondi valuuta', text: 'Valuuta, milles fond oma väärtust arvestab. Võib erineda kauplemisvaluutast.' },
              { term: 'Xetra', text: 'Frankfurdi börsi elektrooniline kauplemissüsteem, üks Euroopa suurimaid ETF-ide kauplemiskohti.' },
              { term: 'Depositaar', text: 'Sõltumatu asutus, mis hoiab fondi varasid fondivalitsejast eraldi.' },
              { term: 'Replikatsioon', text: 'Viis, kuidas fond indeksit järgib: füüsiliselt aktsiaid ostes või sünteetiliselt lepingutega.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agendi mudelportfellid', text: 'Valmis jaotused Xetras eurodes kaubeldavate UCITS fondidega (VWCE, VAGF).' },
      { view: 'stocks', label: 'Jälgimisloend', text: 'Lisa Xetra fond jälgimisse kujul VWCE.DE ja vaata selle hinda eurodes.' },
    ],
  },
  {
    id: 'mistakes',
    title: 'Levinud vead',
    icon: 'alert',
    lead: 'Vead, mis maksavad investoritele kõige rohkem. Need ei ole tavaliselt halvad fondid, vaid halvad otsused: ajastamine, emotsioonid, kulud ja liigne risk.',
    sections: [
      {
        title: 'Turu ajastamine',
        blocks: [
          { kind: 'text', text: 'Kiusatus on suur: müüa enne langust ja osta tagasi enne tõusu. Selleks peaks aga kaks korda õigesti ennustama: millal välja minna ja millal tagasi tulla. Isegi professionaalid ei tee seda järjepidevalt.' },
          { kind: 'text', text: 'Turu parimad päevad tulevad sageli vahetult pärast halvimaid, keset suurimat ebakindlust. Kes on languse ajal turust väljas, jääb tihti ilma ka taastumisest. Mõne parima päeva vahelejätmine võib pika aja tulemust märgatavalt vähendada.' },
          { kind: 'tip', text: 'Aeg turul on olulisem kui turu ajastamine. Regulaarne investeerimine kindla summaga lahendab ajastamise küsimuse automaatselt.' },
        ],
      },
      {
        title: 'Paanikamüük ja emotsioonid',
        blocks: [
          { kind: 'text', text: 'Inimesed tunnevad kaotust umbes kaks korda tugevamalt kui sama suurt võitu. Seepärast tundub 20 % langus väljakannatamatu, kuigi pikaajalise investori jaoks on see tavaline sündmus. Müües languse ajal muudad ajutise languse püsivaks kaotuseks.' },
          {
            kind: 'example',
            title: 'Koroonakriis 2020 (S&P 500)',
            rows: [['Veebruar–märts', 'langus umbes −34 %'], ['Kes müüs märtsis', 'kaotus jäi püsima'], ['Kes jätkas', 'eelmine tipp taastus augustiks']],
            note: 'Iga langus on erinev ja taastumise aeg pole ette teada. Langus on aga aktsiaturul tavaline ja sellega tuleb arvestada juba enne investeerimist.',
          },
          { kind: 'text', text: 'Vastupidine emotsioon on sama ohtlik: FOMO (fear of missing out) ehk hirm millestki ilma jääda. Kui kõik räägivad mõnest aktsiast või krüptorahast, mis on kuudega kahekordistunud, tundub, et pead kohe ostma. Sageli ostetakse siis tipus.' },
          { kind: 'tip', text: 'Kirjuta oma plaan üles enne, kui turg langeb: mis jaotus, kui palju kuus ja mida teed languse korral (vastus: mitte midagi, jätkad plaani järgi).' },
        ],
      },
      {
        title: 'Liiga vähe hajutamist',
        blocks: [
          { kind: 'text', text: 'Mõni üksik aktsia, mida hästi tunned, või ainult oma riigi ettevõtted tunduvad turvalised, sest need on tuttavad. Tuttav ei tähenda aga väiksemat riski. Ühe ettevõtte või väikese turu probleemid võivad viia suure osa portfellist.' },
          { kind: 'text', text: 'Eriti riskantne on investeerida palju ettevõttesse, kus ise töötad. Kui firmal läheb halvasti, võid kaotada korraga nii töö kui ka säästud.' },
          { kind: 'tip', text: 'Kui tahad üksikaktsiatega katsetada, hoia neid väikese osana (näiteks kuni 10 %) ja põhiosa laia indeksifondis.' },
        ],
      },
      {
        title: 'Kuumade teemade tagaajamine',
        blocks: [
          { kind: 'text', text: 'Sotsiaalmeedias ja uudistes on alati mõni "järgmine suur asi": uus tehnoloogia, sektor või aktsia, mis on hiljuti palju tõusnud. Kui teema jõuab laia avalikkuseni, on suur osa tõusust sageli juba hinnas. Möödunud tootlus ei ennusta tulevast.' },
          { kind: 'text', text: 'Teemafondid (näiteks tehisaru, puhas energia või kanepi-ETF-id) on kitsamad, kallimad ja kõiguvad rohkem kui lai turg. Paljud neist on loodud just siis, kui teema oli kõige populaarsem.' },
        ],
      },
      {
        title: 'Kõrged kulud ja liigne kauplemine',
        blocks: [
          { kind: 'text', text: 'Iga ost ja müük maksab tehingutasu ja hinnavahe ning iga protsent aastast kulusuhet vähendab tulemust aastakümnete jooksul tuntavalt (vaata peatükki "Kulud"). Sage kauplemine ei tähenda paremat tulemust, uuringud näitavad pigem vastupidist.' },
          { kind: 'text', text: 'Ka portfelli liiga tihe vaatamine soodustab tarbetuid otsuseid. Päevased kõikumised on müra. Pikaajalisele investorile piisab, kui vaadata portfelli kord kuus või kvartalis ja tasakaalustada kord aastas.' },
        ],
      },
      {
        title: 'Finantsvõimendus ja keerulised tooted',
        blocks: [
          { kind: 'text', text: 'Finantsvõimendus tähendab investeerimist laenatud rahaga või toodetega, mis võimendavad turu liikumist (näiteks 2x või 3x ETF-id, CFD-d, optsioonid). Kasum kasvab, aga kahjum samuti, ja kaotada võib rohkem, kui alguses investeerisid.' },
          {
            kind: 'example',
            title: 'Päevase võimendusega ETF kõikuval turul',
            rows: [['Turg: päev 1 +10 %, päev 2 −10 %', '100 € → 110 € → 99 €'], ['2x võimendusega fond: +20 %, −20 %', '100 € → 120 € → 96 €']],
            note: 'Turg langes kahe päevaga 1 %, võimendusega fond aga 4 %. Kõikuval turul kaotab päevase võimendusega toode aja jooksul väärtust ka siis, kui turg jõuab tagasi algtasemele.',
          },
          { kind: 'text', text: 'Reegel algajale: kui sa ei oska oma sõnadega selgitada, kuidas toode raha teenib ja millal see raha kaotab, ära seda osta. Agent on seadistatud nii, et finantsvõimendust ja lühikeseks müüki ta ei kasuta.' },
        ],
      },
      {
        title: 'Pettused',
        blocks: [
          { kind: 'text', text: 'Investeerimispettused on sageli professionaalse välimusega. Tüüpilised tunnused: lubatakse kindlat ja suurt tootlust, tekitatakse ajasurvet ("pakkumine kehtib ainult täna"), helistab või kirjutab sotsiaalmeedias võõras "nõustaja", palutakse paigaldada kaugjuhtimisprogramm või kanda raha krüptorahakotti või tundmatule kontole.' },
          {
            kind: 'steps',
            title: 'Enne raha ülekandmist kontrolli',
            items: [
              'Kas ettevõttel on finantsjärelevalve tegevusluba (Eestis Finantsinspektsioon)',
              'Kas ettevõte on järelevalve hoiatusnimekirjas',
              'Kas tootlust lubatakse kindlana: see on alati hoiatusmärk',
              'Kas sind kiirustatakse: päris investeering ootab homseni',
              'Ära anna kunagi kellelegi oma paroole, koode ega ligipääsu arvutile',
            ],
          },
        ],
      },
      {
        title: 'Investeerimine ilma puhvri ja plaanita',
        blocks: [
          { kind: 'text', text: 'Kui investeerid raha, mida võid lähiajal vajada, võid olla sunnitud müüma just halval hetkel. Puhver ootamatuteks kuludeks ja selge eesmärk koos ajaraamiga (vaata peatükki "Kuidas alustada") kaitsevad selle eest.' },
          { kind: 'text', text: 'Sama oluline on plaanist kinni pidada. Strateegia muutmine iga uudise või meeleolu järgi tähendab, et ükski strateegia ei saa kunagi töötada. Muuda plaani siis, kui muutub sinu elu (eesmärk, sissetulek, periood), mitte siis, kui muutub turg.' },
        ],
      },
      {
        title: 'Kokkuvõte: reeglid, mis aitavad',
        blocks: [
          {
            kind: 'steps',
            title: 'Meelespea',
            items: [
              'Puhver enne investeerimist, kallid võlad makstud',
              'Investeeri raha, mida ei vaja vähemalt 5 aastat',
              'Laiad ja odavad indeksifondid moodustavad põhiosa',
              'Investeeri regulaarselt ja automaatselt',
              'Hajuta ettevõtete, riikide ja varaklasside vahel',
              'Vali jaotus, mida suudad hoida ka languse ajal',
              'Hoia kulud madalal ja kauple harva',
              'Ära kasuta finantsvõimendust ega tooteid, mida ei mõista',
              'Ära ajasta turgu ega müü paanikas',
              'Kontrolli enne raha ülekandmist, kellega tegu on',
            ],
          },
        ],
      },
      {
        title: 'Mõisted lühidalt',
        blocks: [
          {
            kind: 'terms',
            items: [
              { term: 'Turu ajastamine', text: 'Püüd osta enne tõusu ja müüa enne langust.' },
              { term: 'Paanikamüük', text: 'Müümine hirmust languse ajal, mis muudab ajutise languse püsivaks kaotuseks.' },
              { term: 'FOMO', text: 'Hirm millestki ilma jääda, mis paneb ostma pärast suurt tõusu.' },
              { term: 'Kaotushirm', text: 'Kaotust tuntakse tugevamalt kui sama suurt võitu.' },
              { term: 'Teemafond', text: 'Kitsale teemale või sektorile keskenduv fond.' },
              { term: 'Finantsvõimendus', text: 'Laenatud raha või toode, mis võimendab nii kasumit kui ka kahjumit.' },
              { term: 'CFD', text: 'Hinnavahelepingu toode, millega spekuleeritakse hinna liikumisele, tavaliselt võimendusega.' },
              { term: 'Tegevusluba', text: 'Finantsjärelevalve luba finantsteenuste osutamiseks.' },
            ],
          },
        ],
      },
    ],
    appLinks: [
      { view: 'agent', label: 'Agendi limiidid ja hädapidur', text: 'Kood jõustab piirid, mida emotsioon ei muuda: summa, tehingud päevas, ainult ost, ilma võimenduseta.' },
      { view: 'tools', label: 'DCA kalkulaator', text: 'Vaata, mida annab plaanist kinni pidamine pika aja jooksul.' },
      { view: 'portfolio', label: 'Portfell', text: 'Kontrolli kord kuus või kvartalis, mitte iga päev.' },
    ],
  },
]

export interface LearnContent {
  disclaimer: string
  chapters: LearnChapter[]
}

export const LEARN: Record<Language, LearnContent> = {
  et: { disclaimer: LEARN_DISCLAIMER, chapters: LEARN_CHAPTERS },
  en: { disclaimer: LEARN_DISCLAIMER_EN, chapters: LEARN_CHAPTERS_EN },
}
