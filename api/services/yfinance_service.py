import yfinance as yf
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from models import StockQuote, CompanyProfile, KeyMetrics, Dividend, NewsItem

BALTIC_SUFFIXES = (".TL", ".RG", ".VS")
LSE_SUFFIXES = (".L",)
XETRA_SUFFIXES = (".DE",)

SECTOR_ETFS = [
    {"name": "Tehnoloogia", "etf": "XLK"},
    {"name": "Kommunikatsioon", "etf": "XLC"},
    {"name": "Tarbekaubad", "etf": "XLY"},
    {"name": "Tervishoid", "etf": "XLV"},
    {"name": "Finantsteenused", "etf": "XLF"},
    {"name": "Tööstus", "etf": "XLI"},
    {"name": "Energia", "etf": "XLE"},
    {"name": "Materjalid", "etf": "XLB"},
    {"name": "Põhikaup", "etf": "XLP"},
    {"name": "Kommunaalteenused", "etf": "XLU"},
    {"name": "Kinnisvara", "etf": "XLRE"},
]


def is_baltic(ticker: str) -> bool:
    return any(ticker.upper().endswith(s) for s in BALTIC_SUFFIXES)


def is_lse(ticker: str) -> bool:
    return any(ticker.upper().endswith(s) for s in LSE_SUFFIXES)


def is_xetra(ticker: str) -> bool:
    return any(ticker.upper().endswith(s) for s in XETRA_SUFFIXES)


def is_yfinance(ticker: str) -> bool:
    return is_baltic(ticker) or is_lse(ticker) or is_xetra(ticker)


def normalize_ticker(ticker: str) -> str:
    t = ticker.strip()
    return t if is_yfinance(t) else t.upper()


def native_currency(ticker: str) -> str:
    if is_lse(ticker):
        return "GBP"
    if is_baltic(ticker) or is_xetra(ticker):
        return "EUR"
    return "USD"


def get_quote(ticker: str) -> StockQuote:
    t = yf.Ticker(ticker)
    info = t.fast_info
    hist = t.history(period="2d")

    raw_currency = getattr(info, 'currency', None)
    divisor = 100 if raw_currency == 'GBp' else 1
    currency = 'GBP' if raw_currency == 'GBp' else (raw_currency or native_currency(ticker))

    current    = float(info.last_price or 0) / divisor
    prev_close = float(info.previous_close or 0) / divisor
    high       = float(info.day_high or 0) / divisor or current
    low        = float(info.day_low or 0) / divisor or current
    open_      = float(info.open or 0) / divisor or current

    change = round(current - prev_close, 4)
    change_percent = round((change / prev_close * 100) if prev_close else 0, 4)

    return StockQuote(
        ticker=ticker,
        current_price=current,
        change=change,
        change_percent=change_percent,
        high=high,
        low=low,
        open=open_,
        prev_close=prev_close,
        currency=currency,
    )


def get_profile(ticker: str) -> CompanyProfile:
    info = yf.Ticker(ticker).info
    market_cap = info.get("marketCap")
    return CompanyProfile(
        ticker=ticker,
        name=info.get("longName") or info.get("shortName") or ticker,
        industry=info.get("industry") or info.get("sector"),
        exchange=info.get("exchange"),
        website=info.get("website"),
        logo=None,
        market_cap=(market_cap / 1_000_000) if market_cap else None,
        currency=info.get("currency"),
    )


def get_metrics(ticker: str) -> KeyMetrics:
    try:
        info = yf.Ticker(ticker).info
        hist = yf.Ticker(ticker).history(period="1y")
        week_52_high = float(hist["High"].max()) if not hist.empty else None
        week_52_low = float(hist["Low"].min()) if not hist.empty else None
        return KeyMetrics(
            pe=info.get("trailingPE"),
            eps=info.get("trailingEps"),
            pb=info.get("priceToBook"),
            dividend_yield=info.get("dividendYield"),
            revenue_growth=info.get("revenueGrowth"),
            gross_margin=info.get("grossMargins"),
            net_margin=info.get("profitMargins"),
            roe=info.get("returnOnEquity"),
            week_52_high=week_52_high,
            week_52_low=week_52_low,
        )
    except Exception:
        return KeyMetrics()


def get_dividends(ticker: str, years: int = 2) -> list[Dividend]:
    try:
        divs = yf.Ticker(ticker).dividends
        if divs.empty:
            return []
        cutoff = time.time() - years * 365 * 86400
        result = []
        for dt, amount in divs.items():
            ts = dt.timestamp()
            if ts < cutoff:
                continue
            date_str = dt.strftime("%Y-%m-%d")
            result.append(Dividend(
                ticker=ticker,
                ex_date=date_str,
                amount=float(amount),
                currency=None,
            ))
        return sorted(result, key=lambda d: d.ex_date, reverse=True)[:8]
    except Exception:
        return []


MARKET_INDICES = [
    {"name": "S&P 500", "ticker": "SPY"},
    {"name": "Nasdaq 100", "ticker": "QQQ"},
    {"name": "Dow Jones", "ticker": "DIA"},
]


class MarketDataUnavailable(RuntimeError):
    pass


def get_fear_greed() -> dict:
    # VIX component (40%) — VIX 10 = täielik ahnus, VIX 40 = täielik hirm
    vix_price = yf.Ticker("^VIX").fast_info.last_price
    if vix_price is None or vix_price <= 0:
        raise MarketDataUnavailable("VIX hind puudub")
    vix = float(vix_price)
    vix_score = max(0, min(100, 100 - (vix - 10) * (100 / 30)))

    # Momentum component (35%) — S&P 500 vs 50-päeva libisev keskmine
    hist = yf.Ticker("^GSPC").history(period="60d")
    if len(hist) < 50:
        raise MarketDataUnavailable("S&P 500 ajalugu puudub")
    current = float(hist["Close"].iloc[-1])
    ma50 = float(hist["Close"].rolling(50).mean().iloc[-1])
    momentum_pct = (current / ma50 - 1) * 100
    momentum_score = max(0, min(100, 50 + momentum_pct * 10))

    # Breadth component (25%) — mitu sektoritest on positiivsed
    sectors = get_sectors()
    if not sectors:
        raise MarketDataUnavailable("Sektorite andmed puuduvad")
    breadth_score = sum(1 for s in sectors if s["change_percent"] > 0) / len(sectors) * 100

    score = round(vix_score * 0.40 + momentum_score * 0.35 + breadth_score * 0.25)

    if score <= 24:
        label = "Äärmuslik hirm"
    elif score <= 44:
        label = "Hirm"
    elif score <= 55:
        label = "Neutraalne"
    elif score <= 74:
        label = "Ahnus"
    else:
        label = "Äärmuslik ahnus"

    return {
        "score": score,
        "label": label,
        "vix": round(vix, 1),
        "vix_score": round(vix_score),
        "momentum_score": round(momentum_score),
        "breadth_score": round(breadth_score),
    }


def get_market_indices() -> list[dict]:
    result = []
    tickers = [i["ticker"] for i in MARKET_INDICES]
    data = yf.download(tickers, period="5d", progress=False, auto_adjust=True)
    closes = data["Close"]
    for idx in MARKET_INDICES:
        try:
            col = closes[idx["ticker"]].dropna()
            if len(col) < 2:
                continue
            current = float(col.iloc[-1])
            prev = float(col.iloc[-2])
            change_pct = round((current - prev) / prev * 100, 2) if prev else 0
            result.append({"name": idx["name"], "ticker": idx["ticker"], "change_percent": change_pct})
        except Exception:
            continue
    return result


def get_sectors() -> list[dict]:
    result = []
    tickers = [s["etf"] for s in SECTOR_ETFS]
    data = yf.download(tickers, period="5d", progress=False, auto_adjust=True)
    closes = data["Close"]
    for sector in SECTOR_ETFS:
        etf = sector["etf"]
        try:
            col = closes[etf].dropna()
            if len(col) < 2:
                continue
            current = float(col.iloc[-1])
            prev = float(col.iloc[-2])
            change_pct = round((current - prev) / prev * 100, 2) if prev else 0
            week_pct = round((current - float(col.iloc[0])) / float(col.iloc[0]) * 100, 2) if len(col) >= 5 else change_pct
            result.append({
                "name": sector["name"],
                "etf": etf,
                "price": round(current, 2),
                "change_percent": change_pct,
                "week_percent": week_pct,
            })
        except Exception:
            continue
    return result


def get_forex_rate(from_currency: str, to_currency: str) -> float:
    ticker = f"{from_currency}{to_currency}=X"
    rate = float(yf.Ticker(ticker).fast_info.last_price or 0)
    return rate


def get_price_target(ticker: str) -> dict | None:
    try:
        info = yf.Ticker(ticker).info
        mean = info.get("targetMeanPrice")
        if not mean:
            return None
        return {
            "mean": float(mean),
            "high": float(info["targetHighPrice"]) if info.get("targetHighPrice") else None,
            "low": float(info["targetLowPrice"]) if info.get("targetLowPrice") else None,
            "median": float(info["targetMedianPrice"]) if info.get("targetMedianPrice") else None,
        }
    except Exception:
        return None


def _get_google_news(query: str, days: int = 7) -> list[NewsItem]:
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en&gl=US&ceid=US:en"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = resp.read()
        root = ET.fromstring(data)
        channel = root.find("channel")
        if channel is None:
            return []
        cutoff = time.time() - days * 86400
        result = []
        for item in channel.findall("item"):
            title = item.findtext("title", "")
            link = item.findtext("guid", "") or item.findtext("link", "")
            pub_date = item.findtext("pubDate", "")
            source_el = item.find("source")
            source = source_el.text if source_el is not None else "Google News"
            try:
                ts = int(parsedate_to_datetime(pub_date).timestamp())
            except Exception:
                ts = int(time.time())
            if ts < cutoff:
                continue
            headline = title.rsplit(" - ", 1)[0] if " - " in title else title
            result.append(NewsItem(
                id=abs(hash(headline + str(ts))) % (10**9),
                headline=headline,
                summary="",
                url=link,
                source=source,
                datetime=ts,
                image=None,
            ))
        return result[:10]
    except Exception:
        return []


def get_news(ticker: str, days: int = 7) -> list[NewsItem]:
    yf_news: list[NewsItem] = []
    try:
        raw = yf.Ticker(ticker).news or []
        cutoff = time.time() - days * 86400
        from datetime import datetime
        for item in raw:
            content = item.get("content", {})
            pub_ts = content.get("pubDate", "")
            try:
                ts = int(datetime.fromisoformat(pub_ts.replace("Z", "+00:00")).timestamp())
            except Exception:
                ts = int(time.time())
            if ts < cutoff:
                continue
            yf_news.append(NewsItem(
                id=abs(hash(content.get("title", "") + str(ts))) % (10**9),
                headline=content.get("title", ""),
                summary=content.get("summary", ""),
                url=content.get("canonicalUrl", {}).get("url", ""),
                source=content.get("provider", {}).get("displayName", ""),
                datetime=ts,
                image=None,
            ))
    except Exception:
        pass

    google_news = _get_google_news(ticker, days)
    seen = {n.headline for n in yf_news}
    merged = yf_news + [n for n in google_news if n.headline not in seen]
    return sorted(merged, key=lambda n: n.datetime, reverse=True)[:10]
