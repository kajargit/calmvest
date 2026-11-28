from types import SimpleNamespace

import pytest

from services import allocation_ai
from services.allocation_ai import AllocationAIError, Candidate, CandidateList, FinalAllocation, FinalTarget

ANSWERS = allocation_ai.AllocationAnswers(horizon_years=15, risk_level=3, bonds_allowed=True, preferences="", deep_research=False, language="et")


def _allocation(*targets):
    return FinalAllocation(
        targets=[FinalTarget(symbol=s, target_pct=p, reason="põhjus") for s, p in targets], summary="", risks=[],
    )


def test_normalize_candidates_uppercases_dedupes_and_drops_invalid():
    accepted, dropped = allocation_ai.normalize_candidates([
        Candidate(symbol=" vt ", reason="a"), Candidate(symbol="VT", reason="b"),
        Candidate(symbol="TSM1T.TL", reason="c"), Candidate(symbol="BND", reason="d"),
    ])
    assert [c.symbol for c in accepted] == ["VT", "BND"]
    assert dropped == [{"symbol": "TSM1T.TL", "reason": {"code": "invalid_symbol_shape", "params": {}}}]


def test_normalize_candidates_accepts_xetra_symbols():
    accepted, dropped = allocation_ai.normalize_candidates([Candidate(symbol="vwce.de", reason="maailm")])
    assert [c.symbol for c in accepted] == ["VWCE.DE"]
    assert dropped == []


def test_xetra_research_uses_only_eur_price(monkeypatch):
    calls = []
    monkeypatch.setattr(allocation_ai.pricing, "stock_price", lambda s, c, r: calls.append((s, c)) or 120.0)
    monkeypatch.setattr(allocation_ai.finnhub_service, "get_profile", lambda s: pytest.fail("Finnhub called"))
    assert allocation_ai.research("VWCE.DE") == {"symbol": "VWCE.DE", "currency": "EUR", "price": 120.0}
    assert calls == [("VWCE.DE", "EUR")]


def test_validate_allocation_accepts_known_symbols():
    assert allocation_ai.validate_allocation(_allocation(("vt", 60), ("BND", 40)), {"VT", "BND"}) == {"VT": 60, "BND": 40}


@pytest.mark.parametrize("targets, message", [
    ((("VT", 60), ("QQQ", 40)), "ai_unverified_tickers"),
    ((("VT", 60), ("BND", 30)), "ai_invalid_allocation"),
    ((), "ai_no_tickers"),
])
def test_validate_allocation_rejects_invalid(targets, message):
    with pytest.raises(AllocationAIError, match=message):
        allocation_ai.validate_allocation(_allocation(*targets), {"VT", "BND"})


class FakeMessages:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


def _fake_client(monkeypatch, *responses):
    messages = FakeMessages(responses)
    monkeypatch.setattr(allocation_ai, "client", SimpleNamespace(messages=messages))
    return messages


def test_ask_candidates_uses_opus_with_structured_output(monkeypatch):
    parsed = CandidateList(candidates=[Candidate(symbol="VT", reason="lai")])
    messages = _fake_client(monkeypatch, SimpleNamespace(stop_reason="end_turn", parsed_output=parsed))
    assert allocation_ai.ask_candidates(ANSWERS) == parsed.candidates
    call = messages.calls[0]
    assert call["model"] == "claude-opus-5-5"
    assert call["output_format"] is CandidateList
    assert "Riskitaluvus" in call["messages"][0]["content"]


@pytest.mark.parametrize("response, message", [
    (SimpleNamespace(stop_reason="refusal", parsed_output=None), "ai_refused"),
    (SimpleNamespace(stop_reason="max_tokens", parsed_output=None), "ai_incomplete"),
    (SimpleNamespace(stop_reason="end_turn", parsed_output=None), "ai_incomplete"),
])
def test_bad_ai_response_fails_loudly(monkeypatch, response, message):
    _fake_client(monkeypatch, response)
    with pytest.raises(AllocationAIError, match=message):
        allocation_ai.ask_candidates(ANSWERS)


def test_deep_research_continues_after_pause_turn(monkeypatch):
    paused = SimpleNamespace(stop_reason="pause_turn", content=[SimpleNamespace(type="server_tool_use")])
    done = SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text="VT: lai fond.")])
    messages = _fake_client(monkeypatch, paused, done)
    notes = allocation_ai.deep_research(ANSWERS, [Candidate(symbol="VT", reason="")])
    assert notes == "VT: lai fond."
    assert messages.calls[0]["tools"][0]["type"] == "web_search_20260209"
    assert messages.calls[1]["messages"][-1] == {"role": "assistant", "content": paused.content}
