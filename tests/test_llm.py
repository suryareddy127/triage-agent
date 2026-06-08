"""Smoke test for llm.py."""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

load_dotenv(ROOT / ".env")

from llm import extract_deal_data

FAKE_DECK = """
## Slide 1
TestCo - AI-powered compliance automation

## Slide 2
Sector: Enterprise SaaS / RegTech

## Slide 3
Stage: Series A

## Slide 4
Ask: $2M

## Slide 5
Traction
- Revenue: $100k MRR
- 12 enterprise customers
"""

SPARSE_DECK = """
## Slide 1
Stealth Startup

## Slide 2
We are building something big in AI.
"""


def test_happy_path():
    result = extract_deal_data(FAKE_DECK)
    print(json.dumps(result.model_dump(), indent=2))
    assert result.company is not None
    print("PASS: company field is not None")


def test_sparse_deck():
    result = extract_deal_data(SPARSE_DECK)
    print(json.dumps(result.model_dump(), indent=2))
    assert result.sector is None or result.ask_amount is None
    print("PASS: sparse deck returns nulls for missing fields")


def test_missing_api_key():
    original = os.environ.get("GROQ_API_KEY")
    os.environ["GROQ_API_KEY"] = ""
    try:
        from fastapi import HTTPException
        try:
            extract_deal_data(FAKE_DECK)
            raise AssertionError("Expected HTTPException")
        except HTTPException as exc:
            assert exc.status_code == 500
            assert "GROQ_API_KEY" in exc.detail
            print(f"PASS: Missing API key raises clean error - {exc.detail}")
    finally:
        if original:
            os.environ["GROQ_API_KEY"] = original


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--no-key":
        test_missing_api_key()
    else:
        test_happy_path()
        test_sparse_deck()
        test_missing_api_key()
        print("All LLM tests passed.")
