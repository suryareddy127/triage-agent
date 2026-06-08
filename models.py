from typing import Optional

from pydantic import BaseModel, Field


class TractionStats(BaseModel):
    revenue: Optional[str] = Field(None, description="Revenue or ARR/MRR figures stated in the deck")
    growth: Optional[str] = Field(None, description="Growth rate or trajectory metrics stated in the deck")
    customers: Optional[str] = Field(None, description="Customer count or notable customer names stated in the deck")
    other: Optional[str] = Field(None, description="Other traction metrics stated in the deck")


class TriageResult(BaseModel):
    company: Optional[str] = Field(None, description="Company name as stated in the deck")
    sector: Optional[str] = Field(None, description="Industry or sector as stated in the deck")
    stage: Optional[str] = Field(None, description="Funding stage as stated in the deck")
    ask_amount: Optional[str] = Field(None, description="Fundraising ask amount as stated in the deck")
    traction_stats: TractionStats = Field(default_factory=TractionStats, description="Traction metrics extracted from the deck")
    red_flags: list[str] = Field(default_factory=list, max_length=3, description="Up to 3 specific red flags from deck content")
    confidence: str = Field(default="medium", description="Extraction confidence: high, medium, or low")
    raw_notes: Optional[str] = Field(None, description="Analyst notes on extraction quality or missing fields")


class TriageResponse(BaseModel):
    status: str = Field(..., description="Response status, e.g. success")
    filename: Optional[str] = Field(None, description="Original uploaded filename")
    char_count: int = Field(..., description="Character count of extracted deck text")
    data: TriageResult = Field(..., description="Structured triage result")


class ErrorResponse(BaseModel):
    detail: str = Field(..., description="Error message")


if __name__ == "__main__":
    sample = TriageResult(
        company="TestCo",
        sector="SaaS",
        red_flags=["No unit economics stated"],
    )
    print(sample.model_dump_json(indent=2))