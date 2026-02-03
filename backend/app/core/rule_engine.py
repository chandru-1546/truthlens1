"""
Rule-based verification logic
"""
import re
from typing import List
from app.models import EvidenceSource
from app.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class RuleEngine:
    """Apply rule-based logic for claim verification"""
    
    # Known fake news patterns
    FAKE_PATTERNS = [
        r'doctors hate (him|her|this)',
        r'(shocking|unbelievable) (truth|secret)',
        r'one weird trick',
        r'click here to',
        r'you won\'t believe',
        r'what (they|doctors|scientists) don\'t want you to know'
    ]
    
    # Sensational language indicators
    SENSATIONAL_WORDS = [
        'shocking', 'unbelievable', 'miracle', 'secret',
        'bombshell', 'explosive', 'scandal'
    ]
    
    def __init__(self):
        self.logger = logger
        self.trusted_domains = settings.TRUSTED_DOMAINS
    
    async def evaluate(
        self, 
        claim: str, 
        evidence: List[EvidenceSource]
    ) -> dict:
        """Evaluate claim using rule-based logic"""
        
        result = {
            'is_known_fake': False,
            'is_from_trusted_source': False,
            'has_contradictions': False,
            'sensationalism_score': 0.0,
            'source_consensus': 0.0,
            'flags': []
        }
        
        # Check for known fake news patterns
        if self._matches_fake_patterns(claim):
            result['is_known_fake'] = True
            result['flags'].append('Matches known misinformation patterns')
        
        # Check sensationalism
        sensational_score = self._calculate_sensationalism(claim)
        result['sensationalism_score'] = sensational_score
        if sensational_score > 0.5:
            result['flags'].append('Highly sensational language detected')
        
        # Check if evidence is from trusted sources
        trusted_count = sum(
            1 for e in evidence 
            if e.reliability_score >= 0.8
        )
        
        if trusted_count >= 2:
            result['is_from_trusted_source'] = True
        
        # Check source consensus
        if len(evidence) >= 3:
            result['source_consensus'] = self._calculate_consensus(evidence)
        
        # Check for contradictions in evidence
        if self._has_contradictions(evidence):
            result['has_contradictions'] = True
            result['flags'].append('Contradictory evidence found')
        
        return result
    
    def _matches_fake_patterns(self, text: str) -> bool:
        """Check if text matches known fake news patterns"""
        text_lower = text.lower()
        
        for pattern in self.FAKE_PATTERNS:
            if re.search(pattern, text_lower):
                self.logger.info(f"Matched fake pattern: {pattern}")
                return True
        
        return False
    
    def _calculate_sensationalism(self, text: str) -> float:
        """Calculate sensationalism score (0-1)"""
        text_lower = text.lower()
        
        # Count sensational words
        sensational_count = sum(
            1 for word in self.SENSATIONAL_WORDS 
            if word in text_lower
        )
        
        # Check for excessive punctuation
        exclamation_count = text.count('!')
        caps_ratio = sum(1 for c in text if c.isupper()) / len(text) if text else 0
        
        # Normalize score
        score = (
            (sensational_count * 0.3) +
            (min(exclamation_count, 5) / 5 * 0.3) +
            (min(caps_ratio, 0.5) * 0.4)
        )
        
        return min(score, 1.0)
    
    def _calculate_consensus(self, evidence: List[EvidenceSource]) -> float:
        """Calculate consensus among sources (0-1)"""
        
        if len(evidence) < 2:
            return 0.0
        
        # Simple heuristic: weighted average of reliability scores
        total_reliability = sum(e.reliability_score for e in evidence)
        avg_reliability = total_reliability / len(evidence)
        
        # If most sources are reliable, consensus is high
        high_reliability_count = sum(
            1 for e in evidence if e.reliability_score >= 0.7
        )
        
        consensus = (
            avg_reliability * 0.6 +
            (high_reliability_count / len(evidence)) * 0.4
        )
        
        return consensus
    
    def _has_contradictions(self, evidence: List[EvidenceSource]) -> bool:
        """Check if evidence contains contradictions"""
        
        # Simplified: Check if snippets contain contradictory keywords
        snippets = [e.snippet.lower() for e in evidence]
        
        # Look for explicit contradictions
        positive_words = ['confirm', 'true', 'verified', 'accurate']
        negative_words = ['false', 'fake', 'misinformation', 'debunked']
        
        has_positive = any(
            any(word in snippet for word in positive_words)
            for snippet in snippets
        )
        
        has_negative = any(
            any(word in snippet for word in negative_words)
            for snippet in snippets
        )
        
        return has_positive and has_negative