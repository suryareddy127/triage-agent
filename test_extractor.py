"""Quick smoke test for extractor.py."""

from pathlib import Path

from extractor import extract_text

SAMPLE_PPTX = Path(__file__).parent / "sample" / "test_deck.pptx"


def test_pptx_extraction():
    assert SAMPLE_PPTX.exists(), f"Missing sample deck: {SAMPLE_PPTX}"
    result = extract_text(str(SAMPLE_PPTX), ".pptx")
    print("First 500 characters of extracted PPTX text:")
    print(result[:500])
    print()
    assert isinstance(result, str)
    assert len(result) > 0
    assert "Accred.AI" in result
    print("PASS: PPTX extraction returned non-empty text")


def test_unsupported_suffix():
    try:
        extract_text("dummy.txt", ".txt")
        raise AssertionError("Expected ValueError")
    except ValueError as exc:
        assert "Unsupported" in str(exc)
        print(f"PASS: Unsupported suffix raises ValueError - {exc}")


if __name__ == "__main__":
    test_pptx_extraction()
    test_unsupported_suffix()
    print("All extractor tests passed.")