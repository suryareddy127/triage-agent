import json
import logging
import os
import re

import anthropic
from fastapi import HTTPException

from models import TriageResult

logger = logging.getLogger(__name__)

MAX_DECK_CHARS = 48000

SYSTEM_PROMPT = """You are a VC analyst at Accred.AI reviewing founder pitch decks for initial triage.

Return ONLY valid JSON with no commentary, markdown, or explanation before or after the JSON object.

Extract structured deal data using this exact schema:
{
  "company": string | null,
  "sector": string | null,
  "stage": string | null,
  "ask_amount": string | null,
  "traction_stats": {
    "revenue": string | null,
    "growth": string | null,
    "customers": string | null,
    "other": string | null
  },
  "red_flags": [string, ...],
  "confidence": "high" | "medium" | "low",
  "raw_notes": string | null
}

Rules:
- Extract ONLY what is explicitly stated in the deck text. If a field is not stated, return null - never guess, infer, or fill in plausible values.
- red_flags must be specific and concrete, referencing actual slide or page content. Do NOT use generic VC concerns unless the deck itself raises that concern with specifics.
- red_flags must contain at most 3 items. Use an empty array if none are warranted.
- Set confidence to "high" ONLY if 4 or more top-level fields (company, sector, stage, ask_amount) plus at least one traction_stats sub-field are clearly and explicitly stated in the deck.
- Set confidence to "medium" if some key fields are present but several are missing or ambiguous.
- Set confidence to "low" if the deck text is sparse, mostly empty, or key information is largely absent.
- Use raw_notes to briefly explain why you chose the confidence level and note any important missing fields."""


def extract_deal_data(deck_text: str) -> TriageResult:
    """Call Claude to extract structured triage data from deck text."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key or api_key == "sk-ant-your-key-here":
        raise HTTPException(
            status_code=500,
            detail="ANTHROPIC_API_KEY is not configured. Set it in your .env file.",
        )

    text = deck_text
    if len(text) > MAX_DECK_CHARS:
        logger.warning("Deck text truncated from %d to %d characters", len(text), MAX_DECK_CHARS)
        text = text[:MAX_DECK_CHARS]

    client = anthropic.Anthropic(api_key=api_key)

    try:
        message = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            temperature=0,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": f"Extract triage data from this pitch deck text:\n\n{text}",
                }
            ],
        )
    except anthropic.RateLimitError as exc:
        raise HTTPException(status_code=429, detail="Anthropic API rate limit exceeded") from exc
    except anthropic.APIConnectionError as exc:
        raise HTTPException(status_code=500, detail="Failed to connect to Anthropic API") from exc
    except anthropic.APIError as exc:
        raise HTTPException(status_code=500, detail=f"Anthropic API error: {exc}") from exc

    raw_output = message.content[0].text.strip()
    cleaned = _strip_markdown_fences(raw_output)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse LLM JSON output: %s", raw_output[:500])
        raise HTTPException(status_code=422, detail="LLM returned invalid JSON") from exc

    return TriageResult(**parsed)


def _strip_markdown_fences(text: str) -> str:
    """Remove markdown code fences from LLM output."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()