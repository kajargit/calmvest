from types import SimpleNamespace

import pytest

from models import NewsItem
from services import claude_service

NEWS = [NewsItem(id=1, headline="Results beat", summary="Revenue up", source="x", url="https://example.com", datetime=1)]


class FakeMessages:
    def __init__(self, text):
        self.text = text
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(content=[SimpleNamespace(text=self.text)])


@pytest.fixture
def fake_claude():
    def install(text):
        messages = FakeMessages(text)
        return claude_service.ClaudeService(SimpleNamespace(messages=messages)), messages
    return install


def _unused_claude():
    return claude_service.ClaudeService(SimpleNamespace(messages=None))


@pytest.mark.parametrize("language, name", [("et", "eesti"), ("en", "inglise")])
def test_system_prompt_names_answer_language(language, name):
    [block] = claude_service._system(language)
    assert f"Vastused on alati {name} keeles" in block["text"]


def test_unknown_language_fails_loudly():
    with pytest.raises(KeyError):
        claude_service._system("de")


@pytest.mark.parametrize("language, text", [("et", "Uudiseid ei leitud."), ("en", "No news found.")])
def test_no_news_fallback_is_in_user_language(language, text):
    assert _unused_claude().summarize_news("AAPL", [], language) == (text, "neutral")


def test_news_summary_parses_sentiment_code(fake_claude):
    claude, messages = fake_claude("KOKKUVÕTE: Strong quarter.\nSENTIMENT: Positive")
    assert claude.summarize_news("AAPL", NEWS, "en") == ("Strong quarter.", "positive")
    assert "inglise" in messages.calls[0]["system"][0]["text"]


def test_unexpected_codes_fall_back_to_neutral(fake_claude):
    claude, _ = fake_claude("TREND: tõusev\nSENTIMENT: positiivne\nKOKKUVÕTE: x")
    result = claude.analyze_stock("AAPL", {"current_price": 1.0, "change_percent": 0.5}, None, "", None, "et")
    assert (result["trend"], result["sentiment"]) == ("sideways", "neutral")


def test_analysis_parses_trend_and_sentiment_codes(fake_claude):
    claude, _ = fake_claude("TREND: up\nSENTIMENT: negative\nKOKKUVÕTE: s\nRISKID: r\nÜLEVAADE: o")
    result = claude.analyze_stock("AAPL", {"current_price": 1.0, "change_percent": 0.5}, None, "", None, "en")
    assert result == {"trend": "up", "sentiment": "negative", "summary": "s", "risks": "r", "recommendation": "o"}


def test_portfolio_labels_follow_language(fake_claude):
    claude, messages = fake_claude("DIVERSIFICATION: ok")
    position = {"ticker": "AAPL", "sector": None, "current_value": 100.0, "cost_basis": 90.0, "pnl_percent": None}
    claude.analyze_portfolio([position], "en")
    prompt = messages.calls[0]["messages"][0]["content"]
    assert "DIVERSIFICATION:" in prompt and "HAJUTATUS:" not in prompt
    assert "sektor: Unknown" in prompt and "P&L: unknown" in prompt
