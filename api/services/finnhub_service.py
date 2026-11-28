import time
import finnhub
from models import StockQuote, NewsItem


class FinnhubService:
    def __init__(self, client: finnhub.Client):
        self._client = client

    def get_quote(self, ticker: str) -> StockQuote:
        data = self._client.quote(ticker)
        return StockQuote(
            ticker=ticker,
            current_price=data["c"],
            change=data["d"],
            change_percent=data["dp"],
            high=data["h"],
            low=data["l"],
            open=data["o"],
            prev_close=data["pc"],
            currency="USD",
        )

    def get_news(self, ticker: str, days: int = 7) -> list[NewsItem]:
        to_date = time.strftime("%Y-%m-%d")
        from_date = time.strftime("%Y-%m-%d", time.localtime(time.time() - days * 86400))
        raw = self._client.company_news(ticker, _from=from_date, to=to_date)
        return [
            NewsItem(
                id=item["id"],
                headline=item["headline"],
                summary=item.get("summary", ""),
                url=item["url"],
                source=item["source"],
                datetime=item["datetime"],
                image=item.get("image"),
            )
            for item in raw[:10]
        ]

    def get_profile(self, ticker: str):
        from models import CompanyProfile
        data = self._client.company_profile2(symbol=ticker)
        return CompanyProfile(
            ticker=ticker,
            name=data.get("name", ticker),
            industry=data.get("finnhubIndustry"),
            exchange=data.get("exchange"),
            website=data.get("weburl"),
            logo=data.get("logo"),
            market_cap=data.get("marketCapitalization"),
            currency=data.get("currency"),
        )

    def get_metrics(self, ticker: str):
        from models import KeyMetrics
        try:
            data = self._client.company_basic_financials(ticker, "all")
            m = data.get("metric", {})
            return KeyMetrics(
                pe=m.get("peBasicExclExtraTTM"),
                eps=m.get("epsBasicExclExtraAnnual"),
                pb=m.get("pbAnnual"),
                dividend_yield=m.get("dividendYieldIndicatedAnnual"),
                revenue_growth=m.get("revenueGrowthTTMYoy"),
                gross_margin=m.get("grossMarginTTM"),
                net_margin=m.get("netProfitMarginTTM"),
                roe=m.get("roeTTM"),
                week_52_high=m.get("52WeekHigh"),
                week_52_low=m.get("52WeekLow"),
            )
        except Exception:
            from models import KeyMetrics
            return KeyMetrics()

    def get_dividends(self, ticker: str, years: int = 2) -> list:
        from models import Dividend
        try:
            to_date = time.strftime("%Y-%m-%d")
            from_date = time.strftime("%Y-%m-%d", time.localtime(time.time() - years * 365 * 86400))
            data = self._client.stock_dividends(ticker, _from=from_date, to=to_date)
            return [
                Dividend(
                    ticker=ticker,
                    ex_date=item.get("date", ""),
                    pay_date=item.get("payDate") or None,
                    declaration_date=item.get("declarationDate") or None,
                    amount=item.get("amount", 0),
                    currency=item.get("currency") or None,
                )
                for item in sorted(data, key=lambda x: x.get("date", ""), reverse=True)[:8]
            ]
        except Exception:
            return []

    def get_insider_transactions(self, ticker: str) -> list:
        from models import InsiderTransaction
        try:
            data = self._client.stock_insider_transactions(ticker)
            items = data.get("data") or []
            result = []
            for item in items[:20]:
                code = item.get("transactionCode", "")
                if code not in ("P", "S"):
                    continue
                result.append(InsiderTransaction(
                    name=item.get("name", ""),
                    transaction_date=item.get("transactionDate", ""),
                    change=item.get("change", 0),
                    shares_after=item.get("share"),
                    transaction_price=item.get("transactionPrice") or None,
                    transaction_code=code,
                ))
            return result[:15]
        except Exception:
            return []

    def get_earnings(self, ticker: str) -> list:
        from models import EarningsEvent
        try:
            to_date = time.strftime("%Y-%m-%d", time.localtime(time.time() + 365 * 86400))
            from_date = time.strftime("%Y-%m-%d", time.localtime(time.time() - 2 * 365 * 86400))
            data = self._client.earnings_calendar(_from=from_date, to=to_date, symbol=ticker)
            items = data.get("earningsCalendar") or []
            return [
                EarningsEvent(
                    ticker=ticker,
                    date=item.get("date", ""),
                    hour=item.get("hour") or None,
                    eps_estimate=item.get("epsEstimate") or None,
                    eps_actual=item.get("epsActual") or None,
                    revenue_estimate=item.get("revenueEstimate") or None,
                    revenue_actual=item.get("revenueActual") or None,
                    quarter=item.get("quarter") or None,
                    year=item.get("year") or None,
                )
                for item in sorted(items, key=lambda x: x.get("date", ""), reverse=True)[:12]
            ]
        except Exception:
            return []

    def get_rsi(self, ticker: str) -> float | None:
        try:
            to_ts = int(time.time())
            from_ts = to_ts - 90 * 86400
            data = self._client.technical_indicator(ticker, "D", from_ts, to_ts, "rsi", indicator_fields={"timeperiod": 14})
            if data.get("rsi"):
                return round(data["rsi"][-1], 2)
        except Exception:
            pass
        return None

    def search_symbols(self, query: str) -> list:
        from models import SearchResult
        try:
            data = self._client.symbol_lookup(query)
            results = data.get("result") or []
            excluded = {"", "ETF", "ETV", "FUND", "BOND", "CRYPTO"}
            return [
                SearchResult(
                    symbol=item["displaySymbol"],
                    description=item.get("description", ""),
                    type=item.get("type") or None,
                )
                for item in results
                if item.get("type") not in excluded
                and "." not in item.get("displaySymbol", "")
            ][:10]
        except Exception:
            return []

    def get_ipo_calendar(self, days_ahead: int = 90) -> list:
        from models import IPOEvent
        try:
            from_date = time.strftime("%Y-%m-%d")
            to_date = time.strftime("%Y-%m-%d", time.localtime(time.time() + days_ahead * 86400))
            data = self._client.ipo_calendar(_from=from_date, to=to_date)
            items = data.get("ipoCalendar") or []
            return [
                IPOEvent(
                    date=item.get("date", ""),
                    name=item.get("name", ""),
                    symbol=item.get("symbol") or None,
                    exchange=item.get("exchange") or None,
                    status=item.get("status") or None,
                    price=item.get("price") or None,
                    shares=item.get("numberOfShares") or None,
                    total_value=item.get("totalSharesValue") or None,
                )
                for item in sorted(items, key=lambda x: x.get("date", ""))
            ]
        except Exception:
            return []

    def get_general_news(self, count: int = 8) -> list:
        try:
            to_date = time.strftime("%Y-%m-%d")
            from_date = time.strftime("%Y-%m-%d", time.localtime(time.time() - 2 * 86400))
            data = self._client.general_news("general", _from=from_date, to=to_date)
            return [{"headline": item["headline"], "summary": item.get("summary", "")} for item in data[:count]]
        except Exception:
            return []

    def get_price_target(self, ticker: str) -> dict | None:
        try:
            data = self._client.price_target(ticker)
            if not data or not data.get("targetMean"):
                return None
            return {
                "mean": data["targetMean"],
                "high": data.get("targetHigh"),
                "low": data.get("targetLow"),
                "median": data.get("targetMedian"),
            }
        except Exception:
            return None

    def get_recommendation(self, ticker: str) -> dict | None:
        try:
            data = self._client.recommendation_trends(ticker)
            if data:
                return data[0]
        except Exception:
            pass
        return None
