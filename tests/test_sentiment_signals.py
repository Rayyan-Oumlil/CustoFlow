"""Tests for the local sentiment/urgency triage signals."""
import pytest

from utils import sentiment_signals as ss


@pytest.fixture(autouse=True)
def tmp_store(tmp_path, monkeypatch):
    monkeypatch.setattr(ss, "_FILE", tmp_path / "signals.json")


def test_classify_basic():
    assert ss.classify("Thanks, that was really helpful!")["sentiment"] == "positive"
    assert ss.classify("Where is order ORD-1001?")["sentiment"] == "neutral"
    assert ss.classify("My package is damaged and late")["sentiment"] == "negative"


def test_high_urgency_flags_human():
    sig = ss.record("s1", "This is a scam, I will file a chargeback")
    assert sig["urgency"] == "high"
    assert sig["needs_human"] is True


def test_negative_streak_flags_human_and_sticks():
    assert ss.record("s2", "The item arrived broken")["needs_human"] is False
    assert ss.record("s2", "Still waiting, this is frustrating")["needs_human"] is True
    assert ss.record("s2", "ok thanks")["needs_human"] is True  # sticky
    assert ss.get("s2")["negative_streak"] == 0


def test_sessions_are_isolated():
    ss.record("a", "terrible, awful service")
    ss.record("b", "great, thanks")
    assert ss.get("a")["sentiment"] == "negative"
    assert ss.get("b")["sentiment"] == "positive"
    assert set(ss.all_signals()) == {"a", "b"}
