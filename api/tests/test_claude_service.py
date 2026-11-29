from types import SimpleNamespace

import pytest

from models import NewsItem
from services import claude_service
from services.messages import CodedError

NEWS = [NewsItem(id=1, headline="Results beat", summary="Revenue up", source="x", url="https://example.com", datetime=1)]


class FakeMessages:
    def __init__(self, text, stop_reason="end_turn", thinking_first=False):
        self.text = text
        self.stop_reason = stop_reason
        self.thinking_first = thinking_first
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        content = [SimpleNamespace(type="text", text=self.text)] if self.text is not None else []
        if self.thinking_first:
            content.insert(0, SimpleNamespace(type="thinking", thinking="", signature="sig"))
        return SimpleNamespace(content=content, stop_reason=self.stop_reason)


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


def _claude(text, **kwargs):
    messages = FakeMessages(text, **kwargs)
    return claude_service.ClaudeService(SimpleNamespace(messages=messages)), messages


def test_fast_routes_use_haiku_5_5_at_low_effort():
    claude, messages = _claude("Explanation.")
    assert claude.explain_metric("AAPL", "pe", "30", "en") == "Explanation."
    call = messages.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert call["output_config"] == {"effort": "low"}
    assert call["max_tokens"] >= 1024


def test_analysis_uses_sonnet_5_5():
    claude, messages = _claude("TREND: up\nSENTIMENT: neutral")
    claude.analyze_stock("AAPL", {"current_price": 1.0, "change_percent": 0.5}, None, "", None, "en")
    call = messages.calls[0]
    assert call["model"] == "claude-sonnet-5-5"
    assert call["output_config"] == {"effort": "medium"}


def test_text_is_read_after_a_thinking_block():
    claude, _ = _claude("Explanation.", thinking_first=True)
    assert claude.explain_metric("AAPL", "pe", "30", "en") == "Explanation."


def test_refusal_fails_loudly():
    claude, _ = _claude("ignored", stop_reason="refusal")
    with pytest.raises(CodedError, match="ai_declined"):
        claude.explain_metric("AAPL", "pe", "30", "en")


@pytest.mark.parametrize("text, stop_reason", [(None, "max_tokens"), ("   ", "end_turn")])
def test_missing_text_fails_loudly(text, stop_reason):
    claude, _ = _claude(text, stop_reason=stop_reason)
    with pytest.raises(CodedError, match="ai_incomplete"):
        claude.explain_metric("AAPL", "pe", "30", "en")
