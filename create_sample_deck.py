"""Generate sample/test_deck.pptx for curl testing."""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

prs = Presentation()
prs.slide_width = Inches(10)
prs.slide_height = Inches(7.5)

slides_content = [
    ("Accred.AI", "AI-Powered Accreditation and Compliance Platform"),
    ("Problem", "Universities spend 6+ months on manual accreditation reviews.\nCost: $200k+ per cycle per institution."),
    ("Solution", "Accred.AI automates evidence collection, gap analysis, and report generation using proprietary AI."),
    ("Market", "EdTech / RegTech - $4.2B TAM in higher-ed compliance software"),
    ("Traction", "45 universities across 3 countries\n3x YoY growth in institutions onboarded\n92% customer retention"),
    ("Team", "CEO: Former accreditation director at regional accreditor\nCTO: Ex-Google ML engineer"),
    ("The Ask", "Raising Seed round to expand US market and build sales team"),
]

for title, body in slides_content:
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    slide.placeholders[1].text = body

out = Path(__file__).parent / "sample" / "test_deck.pptx"
prs.save(str(out))
print(f"Created {out}")