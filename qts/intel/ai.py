"""Optional AI analysis of a filing with the Claude API (needs ANTHROPIC_API_KEY; `pip install anthropic`).

One request per filing, structured JSON output (fixed schema), effort "low" (classification-style task).
Each report analyses at most `intel_ai_max` filings (settings, default 15): your holdings and candidates first,
then red flags, then the most material filings. Results are cached by accession number, so a filing is never
paid for twice. Without a key the report still has the rule-based meaning, flags and scores.
"""
from __future__ import annotations

import json
import os

from ..config import ROOT

MODEL = "claude-opus-5-5"
SYSTEM = (
    "You are an equity research analyst reading one SEC filing for an individual investor. Report only what the "
    "filing says; do not use outside knowledge of later events. Be concise and concrete: numbers, dates, what "
    "changed versus before. Judge sentiment from the investor's point of view. Red flags are things like going-"
    "concern doubts, restatements, auditor changes, covenant breaches, delisting notices, large dilution, related-"
    "party deals, sudden executive departures, or vague promotional language without numbers.")
SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string", "description": "2-3 sentences: what happened and why it matters"},
        "key_numbers": {"type": "array", "items": {"type": "string"}, "description": "up to 5 figures with units"},
        "sentiment": {"type": "string", "enum": ["very negative", "negative", "neutral", "positive", "very positive"]},
        "materiality": {"type": "string", "enum": ["low", "medium", "high"]},
        "red_flags": {"type": "array", "items": {"type": "string"}},
        "scam_or_failure_signals": {"type": "boolean"},
    },
    "required": ["summary", "key_numbers", "sentiment", "materiality", "red_flags", "scam_or_failure_signals"],
    "additionalProperties": False,
}


def available() -> bool:
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))


def _cache():
    p = ROOT / "intel" / "ai_cache.json"
    return p, (json.loads(p.read_text()) if p.exists() else {})


def analyse(filing: dict, text: str, truncated: bool, model: str | None = None) -> dict | None:
    """filing: {form, company, ticker, items, accession}. Returns the structured analysis or None."""
    p, cache = _cache()
    key = filing.get("accession") or filing.get("url")
    if key in cache:
        return cache[key]
    import anthropic
    client = anthropic.Anthropic()
    note = ("\n\n[Note: the filing text was cut to its first part for length; say so if it limits the analysis.]"
            if truncated else "")
    user = (f"Company: {filing['company']} ({filing.get('ticker') or 'no ticker'})\nForm: {filing['form']}"
            f"{' items ' + ', '.join(filing['items']) if filing.get('items') else ''}\n\nFiling text:\n{text}{note}")
    try:
        resp = client.beta.messages.create(
            model=model or MODEL,
            max_tokens=4000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",                      # retried on a fallback model if a safety classifier declines
            system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
            output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
            messages=[{"role": "user", "content": user}],
        )
    except anthropic.RateLimitError:
        return None
    except anthropic.APIStatusError as e:
        print(f"[intel ai] {filing['company']}: API error {e.status_code}")
        return None
    except anthropic.APIConnectionError:
        print("[intel ai] network error")
        return None
    if resp.stop_reason == "refusal":
        return None
    text_out = next((b.text for b in resp.content if b.type == "text"), None)
    if not text_out:
        return None
    out = json.loads(text_out)
    out["truncated_input"] = truncated
    cache[key] = out
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cache))
    return out
