import json
import logging
from dataclasses import dataclass

import anthropic
from pydantic import BaseModel

from services import markets, pricing
from services.api_keys import ProviderClients
from services.agent_strategy import StrategyError, normalize_targets
from services.messages import CodedError, message

logger = logging.getLogger(__name__)

MODEL = "claude-opus-5-5"
MAX_TOKENS = 16000
MAX_CANDIDATES = 8
NEWS_PER_TICKER = 5
NEWS_DAYS = 14
WEB_SEARCH_MAX_USES = 6
WEB_SEARCH_MAX_CONTINUATIONS = 3

SYSTEM_PROMPT = """Sa oled ettevaatlik ja faktipõhine investeerimisassistent isiklikus rakenduses.
Sinu ülesanne on aidata koostada pikaajaline sihtjaotus raha jaoks, mida investeerimisagent kasutab
regulaarseteks ostudeks Interactive Brokersi kontol.

Reeglid:
- Kasutaja on EL-i jaeklient. USA-s registreeritud ETF-e (nt VOO, VT, BND) ta osta ei saa (KID-piirang).
- Fondid: ainult Xetras eurodes kaubeldavad UCITS ETF-id, ticker kujul SÜMBOL.DE (nt VWCE.DE, VAGF.DE).
- Üksikaktsiad: USA börsil USD-s kaubeldavad aktsiad, ticker USA kujul (nt AAPL, BRK.B). USA ETF-e mitte.
- Ei mingeid finantsvõimendusega ega pöördvõimendusega ETF-e (nt TQQQ, SQQQ), optsioone ega krüpto-ETF-e.
- Eelista laia hajutamist ja madalate kuludega indeksifonde; üksikaktsiaid ainult siis, kui kasutaja
  eelistused seda selgelt toetavad, ja siis väikese osakaaluga.
- Arvesta kasutaja investeerimisperioodi, riskitaluvust, võlakirjade eelistust ja vabateksti eelistusi.
- Kõik selgitused {language} keeles, lühidalt ja konkreetselt. Ära luba tootlust.
- See on üldine teave, mitte isiklik investeerimisnõu."""


class AllocationAIError(CodedError):
    pass


@dataclass(frozen=True)
class AllocationAnswers:
    horizon_years: int
    risk_level: int
    bonds_allowed: bool
    preferences: str
    deep_research: bool
    language: str


LANGUAGE_NAMES = {"et": "eesti", "en": "inglise"}


def system_prompt(language: str) -> str:
    return SYSTEM_PROMPT.format(language=LANGUAGE_NAMES[language])


class Candidate(BaseModel):
    symbol: str
    reason: str


class CandidateList(BaseModel):
    candidates: list[Candidate]


class FinalTarget(BaseModel):
    symbol: str
    target_pct: float
    reason: str


class FinalAllocation(BaseModel):
    targets: list[FinalTarget]
    summary: str
    risks: list[str]


def _answers_text(answers: AllocationAnswers) -> str:
    return (
        f"Investeerimisperiood: {answers.horizon_years} aastat\n"
        f"Riskitaluvus skaalal 1–5 (1 = väga ettevaatlik, 5 = kõrge risk): {answers.risk_level}\n"
        f"Võlakirjad lubatud: {'jah' if answers.bonds_allowed else 'ei'}\n"
        f"Eelistused: {answers.preferences.strip() or '(pole)'}"
    )


def _parse(client: anthropic.Anthropic, output_format: type[BaseModel], effort: str, content: str, language: str):
    response = client.messages.parse(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_prompt(language),
        output_config={"effort": effort},
        output_format=output_format,
        messages=[{"role": "user", "content": content}],
    )
    if response.stop_reason == "refusal":
        raise AllocationAIError("ai_refused")
    if response.stop_reason == "max_tokens" or response.parsed_output is None:
        raise AllocationAIError("ai_incomplete")
    return response.parsed_output


def ask_candidates(client: anthropic.Anthropic, answers: AllocationAnswers) -> list[Candidate]:
    content = (
        f"{_answers_text(answers)}\n\n"
        f"Paku 3–{MAX_CANDIDATES} kandidaati (aktsiad või ETF-id), mille hulgast sihtjaotus koostada. "
        "Iga kandidaadi juurde üks lause põhjendust. Sihtprotsente veel ära anna."
    )
    return _parse(client, CandidateList, "medium", content, answers.language).candidates[:MAX_CANDIDATES]


def normalize_candidates(candidates: list[Candidate]) -> tuple[list[Candidate], list[dict]]:
    accepted: list[Candidate] = []
    dropped: list[dict] = []
    seen: set[str] = set()
    for candidate in candidates:
        symbol = candidate.symbol.strip().upper()
        if not markets.valid_symbol(symbol):
            dropped.append({"symbol": candidate.symbol, "reason": message("invalid_symbol_shape").as_dict()})
        elif symbol in seen:
            continue
        else:
            seen.add(symbol)
            accepted.append(Candidate(symbol=symbol, reason=candidate.reason))
    return accepted, dropped


def _news(finnhub, symbol: str) -> list[str] | None:
    try:
        items = finnhub.get_news(symbol, days=NEWS_DAYS)
    except Exception:
        logger.warning("Uudised %s: päring ebaõnnestus", symbol, exc_info=True)
        return None
    return [item.headline for item in items[:NEWS_PER_TICKER]]


def research(symbol: str, clients: ProviderClients) -> dict:
    currency = markets.market_for(symbol).currency
    base = {"symbol": symbol, "currency": currency, "price": pricing.stock_price(symbol, currency, {}, clients)}
    if currency != markets.US.currency:
        return base
    finnhub = clients.finnhub
    profile = finnhub.get_profile(symbol)
    metrics = finnhub.get_metrics(symbol)
    recommendation = finnhub.get_recommendation(symbol)
    return {
        **base,
        "name": profile.name if profile else None,
        "industry": profile.industry if profile else None,
        "market_cap_musd": profile.market_cap if profile else None,
        "pe": metrics.pe if metrics else None,
        "dividend_yield_pct": metrics.dividend_yield if metrics else None,
        "revenue_growth_pct": metrics.revenue_growth if metrics else None,
        "week_52_high": metrics.week_52_high if metrics else None,
        "week_52_low": metrics.week_52_low if metrics else None,
        "analysts": (
            {k: recommendation.get(k) for k in ("strongBuy", "buy", "hold", "sell", "strongSell", "period")}
            if recommendation else None
        ),
        "price_target": finnhub.get_price_target(symbol),
        "news": _news(finnhub, symbol),
    }


def deep_research(client: anthropic.Anthropic, answers: AllocationAnswers, candidates: list[Candidate]) -> str:
    symbols = ", ".join(c.symbol for c in candidates)
    messages: list = [{
        "role": "user",
        "content": (
            f"{_answers_text(answers)}\n\nUuri veebist lühidalt neid kandidaate: {symbols}. "
            "ETF-ide puhul kulusuhe, mida fond hoiab, suurus ja kas see on UCITS fond Xetras; aktsiate puhul äri, värsked olulised sündmused "
            "ja peamised riskid. Kirjuta iga tickeri kohta 2–3 lauset. Too välja, kui mõni ei "
            "sobi kasutaja eelistustega."
        ),
    }]
    tools = [{"type": "web_search_20260209", "name": "web_search", "max_uses": WEB_SEARCH_MAX_USES}]
    for _ in range(WEB_SEARCH_MAX_CONTINUATIONS + 1):
        response = client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS, system=system_prompt(answers.language),
            output_config={"effort": "medium"}, tools=tools, messages=messages,
        )
        if response.stop_reason == "refusal":
            raise AllocationAIError("web_research_refused")
        if response.stop_reason != "pause_turn":
            break
        messages.append({"role": "assistant", "content": response.content})
    else:
        raise AllocationAIError("web_research_unfinished")
    text = "\n".join(block.text for block in response.content if block.type == "text").strip()
    if not text:
        raise AllocationAIError("web_research_empty")
    return text


def ask_allocation(
    client: anthropic.Anthropic, answers: AllocationAnswers, candidates: list[Candidate], data: list[dict], notes: str | None,
) -> FinalAllocation:
    candidate_lines = "\n".join(f"- {c.symbol}: {c.reason}" for c in candidates)
    content = (
        f"{_answers_text(answers)}\n\nKontrollitud kandidaadid:\n{candidate_lines}\n\n"
        "Taustaandmed (USA aktsiatele Finnhubist, Xetra fondidele ainult hind eurodes; null = andmed puuduvad):\n"
        f"{json.dumps(data, ensure_ascii=False)}\n\n"
        + (f"Veebiuuringu kokkuvõte:\n{notes}\n\n" if notes else "")
        + "Koosta lõplik sihtjaotus ainult nende kandidaatide hulgast. Võid kandidaate välja jätta, kui andmed "
        "seda toetavad. Protsendid täisarvudena, kokku täpselt 100. Iga tickeri juurde põhjendus (1–2 lauset), "
        "lisaks üldine kokkuvõte (2–3 lauset) ja 2–4 peamist riski."
    )
    return _parse(client, FinalAllocation, "high", content, answers.language)


def validate_allocation(allocation: FinalAllocation, allowed: set[str]) -> dict[str, float]:
    if not allocation.targets:
        raise AllocationAIError("ai_no_tickers")
    unknown = sorted({t.symbol.strip().upper() for t in allocation.targets} - allowed)
    if unknown:
        raise AllocationAIError("ai_unverified_tickers", symbols=unknown)
    try:
        return normalize_targets([(t.symbol, t.target_pct) for t in allocation.targets])
    except StrategyError as e:
        raise AllocationAIError("ai_invalid_allocation", error=e.message.as_dict()) from None
