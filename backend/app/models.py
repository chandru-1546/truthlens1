"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class VerdictType(str, Enum):
    """Verdict classification types"""
    LIKELY_REAL = "Likely Real"
    MISLEADING = "Misleading"
    UNVERIFIED = "Unverified / Possibly Fake"
    INSUFFICIENT_DATA = "Insufficient Data"


class EvidenceSource(BaseModel):
    """Single evidence source"""
    title: str
    url: str
    snippet: str
    source_type: str = Field(description="news, wikipedia, government, etc.")
    reliability_score: float = Field(ge=0.0, le=1.0)


class VerificationRequest(BaseModel):
    """Request model for claim verification"""
    claim: str = Field(min_length=10, max_length=1000)
    context: Optional[str] = None
    language: str = "en"


class VerificationResponse(BaseModel):
    """Response model for verification results"""
    verdict: VerdictType
    confidence: float = Field(ge=0.0, le=1.0)
    explanation: str
    evidence: List[EvidenceSource]
    reasoning_steps: List[str]
    warnings: List[str] = []
    disclaimer: str = (
        "This is an AI-assisted verification and should not replace "
        "professional fact-checking or journalistic investigation."
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "verdict": "Likely Real",
                "confidence": 0.85,
                "explanation": "Multiple credible sources confirm this claim...",
                "evidence": [
                    {
                        "title": "Official Statement from WHO",
                        "url": "https://who.int/...",
                        "snippet": "WHO confirms...",
                        "source_type": "government",
                        "reliability_score": 0.95
                    }
                ],
                "reasoning_steps": [
                    "Identified factual claim about health",
                    "Found 3 credible sources supporting the claim",
                    "No contradictory evidence found"
                ],
                "warnings": [],
                "disclaimer": "This is an AI-assisted verification..."
            }
        }


class ClaimAnalysis(BaseModel):
    """Internal model for claim analysis"""
    original_claim: str
    cleaned_claim: str
    is_opinion: bool
    is_future_speculation: bool
    language: str
    claim_type: str  # factual, opinion, mixed
    key_entities: List[str] = []