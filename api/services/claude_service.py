import anthropic
from models import NewsItem
from services.messages import CodedError

FAST_MODEL = "claude-haiku-5-5"
FAST_EFFORT = "low"
FAST_MAX_TOKENS = 2048
ANALYSIS_MODEL = "claude-sonnet-5-5"
ANALYSIS_EFFORT = "medium"
ANALYSIS_MAX_TOKENS = 8000

LANGUAGE_NAMES = {"et": "eesti", "en": "inglise"}
FALLBACK_TEXTS = {
    "et": {"no_news": "Uudiseid ei leitud.", "no_summary": "Kokkuvõtet ei saadud.", "unknown": "teadmata", "unknown_sector": "Teadmata"},
    "en": {"no_news": "No news found.", "no_summary": "No summary was received.", "unknown": "unknown", "unknown_sector": "Unknown"},
}
PORTFOLIO_LABELS = {
    "et": ("HAJUTATUS", "TUGEVUSED", "RISKID", "SOOVITUS"),
    "en": ("DIVERSIFICATION", "STRENGTHS", "RISKS", "RECOMMENDATION"),
}
SENTIMENTS = ("positive", "negative", "neutral")
TRENDS = ("up", "down", "sideways")
DEFAULT_SENTIMENT = "neutral"
DEFAULT_TREND = "sideways"

ANALYST_SYSTEM_PROMPT = """Sa oled kogenud aktsiaanalüütik, kes aitab investoritel teha teadlikke otsuseid.
Sinu ülesanded:
- Analüüsid aktsiauudiseid ja annad lühikese kokkuvõtte
- Hindad uudiste sentimenti skaalal: positive / negative / neutral
- Annad aktsiate kohta selge ja struktureeritud analüüsi
- Tood välja peamised riskid ja võimalused
- Oled alati objektiivne ja põhineb faktidel

Oluline:
- Vastused on alati {language} keeles
- Vastuse vormingu märgendid (nt KOKKUVÕTE:, SENTIMENT:, TREND:) ja koodid (nt positive, up) kirjuta alati täpselt nii, nagu need on ette antud
- Kokkuvõtted on lühidad ja konkreetsed (2-4 lauset)
- Ei anna konkreetseid ostu/müügisoovitusi, vaid ülevaateid
- Kasutad selget ja arusaadavat keelt

Sentimendi hindamine:
- positive: uudised viitavad kasvule, headele tulemustele, positiivsetele arengutele
- negative: uudised viitavad probleemidele, langusele, negatiivsetele arengutele
- neutral: uudised on informatiivsed ilma selge suunata

Tehniline analüüs:
- RSI alla 30: ülemüüdud (potentsiaalne ostuvõimalus)
- RSI 30-70: neutraalne tsoon
- RSI üle 70: üleostetud (potentsiaalne müügisurve)

Analüüsikaardi struktuur:
- Trend: up / down / sideways
- Sentiment: positive / negative / neutral
- Kokkuvõte: 2-3 lauset hetkeolukorra kohta
- Riskid: peamised riskifaktorid
- Ülevaade: neutraalne hinnang olukorrast"""


def _system(language: str) -> list[dict]:
    return [{
        "type": "text",
        "text": ANALYST_SYSTEM_PROMPT.format(language=LANGUAGE_NAMES[language]),
        "cache_control": {"type": "ephemeral"},
    }]


def _text(response) -> str:
    if response.stop_reason == "refusal":
        raise CodedError("ai_declined")
    text = "".join(block.text for block in response.content if block.type == "text")
    if not text.strip():
        raise CodedError("ai_incomplete")
    return text


def _code(raw: str, allowed: tuple[str, ...], default: str) -> str:
    value = raw.strip().lower()
    return value if value in allowed else default


def _fmt_pnl_percent(value: float | None, language: str) -> str:
    return FALLBACK_TEXTS[language]["unknown"] if value is None else f"{value:+.1f}%"


class ClaudeService:
    def __init__(self, client: anthropic.Anthropic):
        self._client = client

    def summarize_news(self, ticker: str, news_items: list[NewsItem], language: str) -> tuple[str, str]:
        texts = FALLBACK_TEXTS[language]
        if not news_items:
            return texts["no_news"], DEFAULT_SENTIMENT

        news_text = "\n\n".join([
            f"Pealkiri: {item.headline}\nKokkuvõte: {item.summary}"
            for item in news_items[:5]
        ])

        response = self._client.messages.create(
            model=FAST_MODEL,
            max_tokens=FAST_MAX_TOKENS,
            output_config={"effort": FAST_EFFORT},
            system=_system(language),
            messages=[{
                "role": "user",
                "content": f"""Analüüsi järgmisi {ticker} aktsia uudiseid ja anna:
    1. Lühike kokkuvõte (2-4 lauset)
    2. Sentimendi hinnang (ainult üks kood: positive / negative / neutral)

    Uudised:
    {news_text}

    Vasta täpselt selles formaadis:
    KOKKUVÕTE: [sinu kokkuvõte]
    SENTIMENT: [positive/negative/neutral]"""
            }]
        )

        text = _text(response)
        summary = texts["no_summary"]
        sentiment = DEFAULT_SENTIMENT

        for line in text.splitlines():
            if line.startswith("KOKKUVÕTE:"):
                summary = line.replace("KOKKUVÕTE:", "").strip()
            elif line.startswith("SENTIMENT:"):
                sentiment = _code(line.replace("SENTIMENT:", ""), SENTIMENTS, DEFAULT_SENTIMENT)

        return summary, sentiment

    def analyze_stock(self, ticker: str, quote: dict, rsi: float | None, news_summary: str, recommendation: dict | None, language: str) -> dict:
        rec_text = ""
        if recommendation:
            rec_text = f"\nAnalüütikute soovitused: {recommendation.get('buy', 0)} osta, {recommendation.get('hold', 0)} hoia, {recommendation.get('sell', 0)} müü"

        rsi_text = f"RSI: {rsi}" if rsi else "RSI: ei ole saadaval"

        response = self._client.messages.create(
            model=ANALYSIS_MODEL,
            max_tokens=ANALYSIS_MAX_TOKENS,
            output_config={"effort": ANALYSIS_EFFORT},
            system=_system(language),
            messages=[{
                "role": "user",
                "content": f"""Koosta {ticker} aktsia analüüsikaart järgmiste andmete põhjal:

    Hetke hind: {quote['current_price']}
    Päeva muutus: {quote['change_percent']:.2f}%
    {rsi_text}{rec_text}

    Uudiste kokkuvõte: {news_summary}

    Vasta täpselt selles formaadis:
    TREND: [up/down/sideways]
    SENTIMENT: [positive/negative/neutral]
    KOKKUVÕTE: [2-3 lauset hetkeolukorra kohta]
    RISKID: [peamised riskifaktorid, 1-2 lauset]
    ÜLEVAADE: [neutraalne lõpphinnang, 1 lause]"""
            }]
        )

        text = _text(response)
        result = {
            "trend": DEFAULT_TREND,
            "sentiment": DEFAULT_SENTIMENT,
            "summary": "",
            "risks": "",
            "recommendation": "",
        }

        for line in text.splitlines():
            if line.startswith("TREND:"):
                result["trend"] = _code(line.replace("TREND:", ""), TRENDS, DEFAULT_TREND)
            elif line.startswith("SENTIMENT:"):
                result["sentiment"] = _code(line.replace("SENTIMENT:", ""), SENTIMENTS, DEFAULT_SENTIMENT)
            elif line.startswith("KOKKUVÕTE:"):
                result["summary"] = line.replace("KOKKUVÕTE:", "").strip()
            elif line.startswith("RISKID:"):
                result["risks"] = line.replace("RISKID:", "").strip()
            elif line.startswith("ÜLEVAADE:"):
                result["recommendation"] = line.replace("ÜLEVAADE:", "").strip()

        return result

    def analyze_portfolio(self, positions: list[dict], language: str) -> dict:
        total_value = sum(p["current_value"] for p in positions)
        total_cost = sum(p["cost_basis"] for p in positions)
        total_pnl = total_value - total_cost
        total_pnl_pct = (total_pnl / total_cost * 100) if total_cost else 0

        stock_lines = []
        metal_lines = []
        for p in positions:
            weight = (p["current_value"] / total_value * 100) if total_value else 0
            if p.get("type") == "metal":
                metal_lines.append(
                    f"{p['name']} {p['amount']}{p['unit']} | osakaal: {weight:.1f}% | "
                    f"P&L: {_fmt_pnl_percent(p['pnl_percent'], language)}"
                )
            else:
                sector = p.get("sector") or FALLBACK_TEXTS[language]["unknown_sector"]
                stock_lines.append(
                    f"{p['ticker']} | sektor: {sector} | osakaal: {weight:.1f}% | "
                    f"P&L: {_fmt_pnl_percent(p['pnl_percent'], language)}"
                )

        diversification, strengths, risks, advice = PORTFOLIO_LABELS[language]
        sections = []
        if stock_lines:
            sections.append("Väärtpaberid:\n" + "\n".join(stock_lines))
        if metal_lines:
            sections.append("Väärismetallid:\n" + "\n".join(metal_lines))
        positions_text = "\n\n".join(sections)

        response = self._client.messages.create(
            model=ANALYSIS_MODEL,
            max_tokens=ANALYSIS_MAX_TOKENS,
            output_config={"effort": ANALYSIS_EFFORT},
            system=_system(language),
            messages=[{
                "role": "user",
                "content": f"""Analüüsi järgmist investeerimisportfelli algaja investori vaatenurgast.

    Portfelli kokkuvõte:
    - Koguväärtus: {total_value:.0f} €
    - Investeeritud: {total_cost:.0f} €
    - Kogu P&L: {total_pnl:+.0f} € ({total_pnl_pct:+.1f}%)
    - Positsioonide arv: {len(positions)}

    Positsioonid:
    {positions_text}

    Vasta täpselt selles formaadis:
    {diversification}: [1-2 lauset sektorijaotuse ja kontsentratsioonirisist, arvestades ka väärismetalle]
    {strengths}: [1-2 lauset mis on portfellis hästi]
    {risks}: [1-2 lauset peamistest riskidest]
    {advice}: [1 konkreetne soovitus algajale investorile]"""
            }]
        )

        return {"text": _text(response).strip()}

    def explain_metric(self, ticker: str, metric: str, value: str, language: str) -> str:
        response = self._client.messages.create(
            model=FAST_MODEL,
            max_tokens=FAST_MAX_TOKENS,
            output_config={"effort": FAST_EFFORT},
            system=_system(language),
            messages=[{
                "role": "user",
                "content": f"""Selgita algajale investorile mida tähendab {ticker} aktsia jaoks järgmine näitaja:

    {metric}: {value}

    Vasta 2-3 lühikese lausega. Selgita: kas see number on hea/halb/neutraalne, mida see konkreetselt selle ettevõtte kohta ütleb. Ära korda näitaja nime definitsiooni — räägi konkreetselt sellest numbrist."""
            }]
        )
        return _text(response).strip()

    def market_overview(self, indices: list[dict], sectors: list[dict], news: list[dict], language: str) -> str:
        indices_text = "\n".join(
            f"{i['name']}: {'+' if i['change_percent'] >= 0 else ''}{i['change_percent']:.2f}%"
            for i in indices
        )
        sectors_sorted = sorted(sectors, key=lambda s: s["change_percent"], reverse=True)
        sectors_text = "\n".join(
            f"{s['name']} ({s['etf']}): {'+' if s['change_percent'] >= 0 else ''}{s['change_percent']:.2f}%"
            for s in sectors_sorted
        )
        news_text = "\n".join(
            f"- {item['headline']}" for item in news[:6]
        ) if news else FALLBACK_TEXTS[language]["no_news"]

        response = self._client.messages.create(
            model=FAST_MODEL,
            max_tokens=FAST_MAX_TOKENS,
            output_config={"effort": FAST_EFFORT},
            system=_system(language),
            messages=[{"role": "user", "content": f"""Koosta lühike turuülevaade tänase päeva kohta järgmiste andmete põhjal.

    Peamised indeksid (päeva muutus):
    {indices_text}

    Sektori tootlus (parimast halvimani):
    {sectors_text}

    Tänased turuuudised:
    {news_text}

    Vasta 3-4 lühikese lõiguga:
    1. Üldine turu meeleolu ja suund
    2. Mis sektorid paistavad silma (positiivselt või negatiivselt) ja miks
    3. Peamised uudised mis turgu mõjutavad
    4. Mida investor täna jälgida võiks

    Ära kasuta pealkirju, kirjuta vabas stiilis nagu analüütik."""}]
        )
        return _text(response).strip()

    def describe_ipo(self, name: str, symbol: str | None, exchange: str | None, language: str) -> str:
        context = f"Ettevõte: {name}"
        if symbol:
            context += f"\nTicker: {symbol}"
        if exchange:
            context += f"\nBörs: {exchange}"

        response = self._client.messages.create(
            model=FAST_MODEL,
            max_tokens=FAST_MAX_TOKENS,
            output_config={"effort": FAST_EFFORT},
            system=_system(language),
            messages=[{
                "role": "user",
                "content": f"""{context}

    See ettevõte on börsile tulemas. Kirjelda 2-3 lausega:
    1. Mis valdkonnas see ettevõte tegutseb ja mida teeb
    2. Miks IPO võib investoreid huvitada või millele tähelepanu pöörata

    Kui ettevõtet täpselt ei tunne, ütle ausalt et detailne info puudub, aga anna üldine kontekst nime põhjal."""
            }]
        )
        return _text(response).strip()

    def explain_movement(self, ticker: str, change_percent: float, news_items: list[NewsItem], language: str) -> str:
        direction = "tõusnud" if change_percent >= 0 else "langenud"
        news_text = "\n\n".join([
            f"Pealkiri: {item.headline}\nKokkuvõte: {item.summary}"
            for item in news_items[:5]
        ]) if news_items else FALLBACK_TEXTS[language]["no_news"]

        response = self._client.messages.create(
            model=FAST_MODEL,
            max_tokens=FAST_MAX_TOKENS,
            output_config={"effort": FAST_EFFORT},
            system=_system(language),
            messages=[{
                "role": "user",
                "content": f"""{ticker} aktsia on täna {direction} {abs(change_percent):.2f}%. \
    Selgita 2-3 lausega miks see tõenäoliselt juhtus, tuginedes alltoodud tänastele uudistele. \
    Kui uudiseid pole, ütle ausalt et põhjus pole uudiste põhjal selge.

    Uudised:
    {news_text}"""
            }]
        )
        return _text(response).strip()
