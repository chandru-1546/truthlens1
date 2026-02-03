"""
TruthLens Core Verification Module

Contains the main verification logic:
- Claim processing and analysis
- Evidence retrieval from multiple sources
- Rule-based verification engine
- AI-powered reasoning
"""

from app.core.claim_processor import ClaimProcessor
from app.core.evidence_retriever import EvidenceRetriever
from app.core.rule_engine import RuleEngine
from app.core.ai_reasoner import AIReasoner

__all__ = [
    "ClaimProcessor",
    "EvidenceRetriever", 
    "RuleEngine",
    "AIReasoner"
]