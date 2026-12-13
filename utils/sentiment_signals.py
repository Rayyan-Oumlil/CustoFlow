"""Cheap, local sentiment signals for every customer message.

The sentiment agent is an LLM hop that only runs when the orchestrator decides to
call it, and its result was never stored, so operators could not see who was upset.
This module scores every customer message with a small word list (no API call,
no cost), keeps the latest signal per session, and flags sessions that need a
human: two negative messages in a row, or one high-urgency message.

It is deliberately simple. It is a triage hint for operators, not a verdict.
"""
import json
import re
import threading
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional

_FILE = Path(__file__).resolve().parent.parent / "data" / "session_signals.json"
_lock = threading.Lock()

NEGATIVE = {
    "angry", "annoyed", "awful", "bad", "broken", "cancel", "complaint", "damaged", "delay", "delayed",
    "disappointed", "frustrated", "frustrating", "furious", "hate", "horrible", "late", "lost", "missing",
    "never", "not", "nothing", "problem", "refund", "ridiculous", "sad", "terrible", "unacceptable",
    "upset", "useless", "waiting", "worst", "wrong", "fâché", "déçu", "nul", "problème", "retard",
}
POSITIVE = {
    "amazing", "appreciate", "awesome", "excellent", "fantastic", "glad", "good", "great", "happy",
    "helpful", "love", "nice", "perfect", "resolved", "thank", "thanks", "merci", "parfait", "super",
}
HIGH_URGENCY = re.compile(
    r"\b(lawyer|legal action|chargeback|scam|fraud|furious|unacceptable|immediately|right now|asap|"
    r"third time|never again|report you|worst)\b",
    re.IGNORECASE,
)
# "not" alone is too common; only count it when it negates something
_NEGATED = re.compile(r"\b(not|never|no)\s+(received|arrived|working|delivered|happy|good|helpful)\b", re.IGNORECASE)


def classify(text: str) -> Dict[str, str]:
    """Return {"sentiment": positive|neutral|negative, "urgency": low|medium|high}."""
    words = re.findall(r"[\wÀ-ÿ']+", text.lower())
    neg = sum(1 for w in words if w in NEGATIVE and w != "not") + 2 * len(_NEGATED.findall(text))
    pos = sum(1 for w in words if w in POSITIVE)
    letters = [c for c in text if c.isalpha()]
    shouting = len(letters) >= 12 and sum(c.isupper() for c in letters) / len(letters) > 0.6
    exclaim = text.count("!") >= 2

    score = pos - neg - (1 if shouting else 0) - (1 if exclaim else 0)
    sentiment = "negative" if score < 0 else "positive" if score > 0 else "neutral"
    if HIGH_URGENCY.search(text) or (sentiment == "negative" and (shouting or neg >= 3)):
        urgency = "high"
    elif sentiment == "negative":
        urgency = "medium"
    else:
        urgency = "low"
    return {"sentiment": sentiment, "urgency": urgency}


def _load() -> Dict[str, Dict]:
    try:
        return json.loads(_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def record(session_id: str, text: str) -> Dict:
    """Classify a customer message and update the session's signal."""
    result = classify(text)
    with _lock:
        data = _load()
        prev = data.get(session_id, {})
        streak = prev.get("negative_streak", 0) + 1 if result["sentiment"] == "negative" else 0
        signal = {
            **result,
            "negative_streak": streak,
            "needs_human": streak >= 2 or result["urgency"] == "high" or prev.get("needs_human", False),
            "updated_at": datetime.now().isoformat(),
        }
        data[session_id] = signal
        try:
            _FILE.parent.mkdir(parents=True, exist_ok=True)
            _FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception:
            pass  # read-only disk: keep going, the signal is still returned
    return signal


def get(session_id: str) -> Optional[Dict]:
    with _lock:
        return _load().get(session_id)


def all_signals() -> Dict[str, Dict]:
    with _lock:
        return _load()
