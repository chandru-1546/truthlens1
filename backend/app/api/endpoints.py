"""
API endpoints for TruthLens
"""
from fastapi import APIRouter, HTTPException, status
from app.models import VerificationRequest, VerificationResponse, VerdictType
from app.core.claim_processor import ClaimProcessor
from app.core.evidence_retriever import EvidenceRetriever
from app.core.rule_engine import RuleEngine
from app.core.ai_reasoner import AIReasoner
from app.utils.logger import setup_logger
import asyncio

logger = setup_logger(__name__)
router = APIRouter()

# Initialize components
claim_processor = ClaimProcessor()
evidence_retriever = EvidenceRetriever()
rule_engine = RuleEngine()
ai_reasoner = AIReasoner()


@router.post("/verify", response_model=VerificationResponse)
async def verify_claim(request: VerificationRequest):
    """
    Main endpoint to verify a claim
    
    Process:
    1. Analyze and clean the claim
    2. Retrieve evidence from multiple sources
    3. Apply rule-based logic
    4. Use AI for reasoning
    5. Generate verdict with explanation
    """
    try:
        logger.info(f"Verifying claim: {request.claim[:100]}...")
        
        # Step 1: Process the claim
        claim_analysis = await claim_processor.analyze(request.claim)
        
        # Check if it's verifiable
        if claim_analysis.is_opinion:
            return VerificationResponse(
                verdict=VerdictType.INSUFFICIENT_DATA,
                confidence=0.0,
                explanation="This appears to be an opinion or subjective statement, not a verifiable fact.",
                evidence=[],
                reasoning_steps=["Detected opinion-based claim"],
                warnings=["Opinion statements cannot be fact-checked"]
            )
        
        if claim_analysis.is_future_speculation:
            return VerificationResponse(
                verdict=VerdictType.INSUFFICIENT_DATA,
                confidence=0.0,
                explanation="This is speculation about future events that cannot be verified yet.",
                evidence=[],
                reasoning_steps=["Detected future prediction/speculation"],
                warnings=["Future events cannot be verified in advance"]
            )
        
        # Step 2: Retrieve evidence
        evidence_sources = await evidence_retriever.gather_evidence(
            claim_analysis.cleaned_claim,
            claim_analysis.key_entities
        )
        
        if not evidence_sources:
            return VerificationResponse(
                verdict=VerdictType.INSUFFICIENT_DATA,
                confidence=0.0,
                explanation="Could not find sufficient evidence to verify this claim.",
                evidence=[],
                reasoning_steps=["No credible sources found"],
                warnings=["Lack of evidence does not prove claim is false"]
            )
        
        # Step 3: Apply rule-based checks
        rule_result = await rule_engine.evaluate(
            claim_analysis.cleaned_claim,
            evidence_sources
        )
        
        # Step 4: AI reasoning
        ai_result = await ai_reasoner.reason(
            claim_analysis.cleaned_claim,
            evidence_sources,
            rule_result
        )
        
        # Step 5: Combine results
        final_verdict = _determine_final_verdict(rule_result, ai_result)
        
        return VerificationResponse(
            verdict=final_verdict["verdict"],
            confidence=final_verdict["confidence"],
            explanation=ai_result["explanation"],
            evidence=evidence_sources[:5],  # Top 5 sources
            reasoning_steps=ai_result["reasoning_steps"],
            warnings=final_verdict.get("warnings", [])
        )
        
    except asyncio.TimeoutError:
        logger.error("Verification timeout")
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail="Verification took too long. Please try again."
        )
    except Exception as e:
        logger.error(f"Verification error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during verification"
        )


def _determine_final_verdict(rule_result: dict, ai_result: dict) -> dict:
    """Combine rule-based and AI results into final verdict"""
    
    # Rule engine has priority for clear-cut cases
    if rule_result.get("is_known_fake"):
        return {
            "verdict": VerdictType.UNVERIFIED,
            "confidence": 0.9,
            "warnings": ["Matches known misinformation patterns"]
        }
    
    if rule_result.get("is_from_trusted_source"):
        return {
            "verdict": VerdictType.LIKELY_REAL,
            "confidence": min(0.85, ai_result.get("confidence", 0.5) + 0.2),
            "warnings": []
        }
    
    # Otherwise use AI verdict but cap confidence
    ai_confidence = ai_result.get("confidence", 0.5)
    
    return {
        "verdict": ai_result.get("verdict", VerdictType.UNVERIFIED),
        "confidence": min(ai_confidence, 0.8),  # Never fully certain
        "warnings": []
    }


@router.get("/stats")
async def get_stats():
    """Get service statistics"""
    return {
        "status": "operational",
        "cache_enabled": True,
        "available_models": ["mistral-7b"]
    }