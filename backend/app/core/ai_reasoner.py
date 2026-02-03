"""
AI-powered reasoning using BART for zero-shot classification
"""
import aiohttp
import asyncio
from typing import List, Dict
from app.models import EvidenceSource, VerdictType
from app.config import settings
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class AIReasoner:
    """Use BART Zero-Shot Classification for fact verification"""
    
    def __init__(self):
        self.logger = logger
        self.use_hf_api = settings.USE_HUGGINGFACE_API
        self.hf_token = settings.HUGGINGFACE_TOKEN
        
        # Use BART for classification
        self.model_name = "facebook/bart-large-mnli"
        self.api_url = f"{settings.HUGGINGFACE_API_URL}{self.model_name}"
        
        if not self.hf_token and self.use_hf_api:
            self.logger.warning("Hugging Face token not set")
    
    async def reason(
        self,
        claim: str,
        evidence: List[EvidenceSource],
        rule_result: Dict
    ) -> Dict:
        """Generate reasoning and verdict using zero-shot classification"""
        
        # If rule engine has strong opinion, use it
        if rule_result.get('is_known_fake'):
            return {
                'verdict': VerdictType.UNVERIFIED,
                'confidence': 0.85,
                'explanation': "This claim matches known misinformation patterns.",
                'reasoning_steps': ["Detected fake news pattern", "No credible evidence found"]
            }
        
        # If no evidence, can't verify
        if not evidence or len(evidence) == 0:
            return {
                'verdict': VerdictType.UNVERIFIED,
                'confidence': 0.3,
                'explanation': "Could not find sufficient evidence to verify this claim.",
                'reasoning_steps': ["No credible sources found", "Unable to verify claim"]
            }
        
        # Use AI classification if we have evidence
        if self.use_hf_api:
            result = await self._classify_with_bart(claim, evidence, rule_result)
        else:
            result = self._fallback_reasoning(claim, evidence, rule_result)
        
        return result
    
    async def _classify_with_bart(
        self,
        claim: str,
        evidence: List[EvidenceSource],
        rule_result: Dict
    ) -> Dict:
        """Use BART zero-shot classification"""
        
        try:
            # Prepare evidence summary
            evidence_text = " ".join([
                f"{e.title}. {e.snippet[:100]}" 
                for e in evidence[:3]
            ])
            
            # Create classification text
            text_to_classify = f"Claim: {claim}. Evidence: {evidence_text}"
            
            # Classification labels
            candidate_labels = [
                "true and verified",
                "misleading or partially true", 
                "false or unverified"
            ]
            
            payload = {
                "inputs": text_to_classify,
                "parameters": {
                    "candidate_labels": candidate_labels
                }
            }
            
            headers = {
                "Authorization": f"Bearer {self.hf_token}",
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status == 503:
                        # Model loading, wait and retry once
                        self.logger.info("Model loading, waiting...")
                        await asyncio.sleep(20)
                        return await self._classify_with_bart(claim, evidence, rule_result)
                    
                    if response.status != 200:
                        error_text = await response.text()
                        self.logger.error(f"BART API error {response.status}: {error_text}")
                        return self._fallback_reasoning(claim, evidence, rule_result)
                    
                    data = await response.json()
                    
                    # Parse BART response
                    labels = data.get('labels', [])
                    scores = data.get('scores', [])
                    
                    if not labels or not scores:
                        return self._fallback_reasoning(claim, evidence, rule_result)
                    
                    # Get top prediction
                    top_label = labels[0]
                    top_score = scores[0]
                    
                    # Map to verdict
                    if "true and verified" in top_label.lower():
                        verdict = VerdictType.LIKELY_REAL
                        explanation = f"Evidence strongly supports this claim. Found {len(evidence)} credible sources confirming the information."
                    elif "misleading" in top_label.lower():
                        verdict = VerdictType.MISLEADING
                        explanation = f"Evidence suggests this claim is misleading or only partially true. Found mixed information from {len(evidence)} sources."
                    else:
                        verdict = VerdictType.UNVERIFIED
                        explanation = f"Evidence does not support this claim. Found {len(evidence)} sources, but none confirm the claim reliably."
                    
                    # Adjust confidence based on evidence quality
                    avg_reliability = sum(e.reliability_score for e in evidence) / len(evidence)
                    confidence = min(top_score * avg_reliability, 0.95)
                    
                    reasoning_steps = [
                        f"Analyzed {len(evidence)} sources",
                        f"Average source reliability: {avg_reliability:.0%}",
                        f"AI classification confidence: {top_score:.0%}",
                        "Applied rule-based verification"
                    ]
                    
                    return {
                        'verdict': verdict,
                        'confidence': confidence,
                        'explanation': explanation,
                        'reasoning_steps': reasoning_steps
                    }
        
        except asyncio.TimeoutError:
            self.logger.error("BART API timeout")
            return self._fallback_reasoning(claim, evidence, rule_result)
        except Exception as e:
            self.logger.error(f"BART classification error: {str(e)}")
            return self._fallback_reasoning(claim, evidence, rule_result)
    
    def _fallback_reasoning(
        self,
        claim: str,
        evidence: List[EvidenceSource],
        rule_result: Dict
    ) -> Dict:
        """Fallback heuristic-based reasoning"""
        
        if not evidence:
            return {
                'verdict': VerdictType.UNVERIFIED,
                'confidence': 0.3,
                'explanation': "Could not find sufficient evidence to verify this claim.",
                'reasoning_steps': ["No credible sources found"]
            }
        
        # Calculate metrics
        high_reliability = [e for e in evidence if e.reliability_score >= 0.8]
        avg_reliability = sum(e.reliability_score for e in evidence) / len(evidence)
        
        # Decision logic
        if len(high_reliability) >= 2:
            verdict = VerdictType.LIKELY_REAL
            confidence = min(0.7 + (avg_reliability * 0.2), 0.9)
            explanation = f"Found {len(high_reliability)} highly credible sources supporting this claim."
        elif rule_result.get('has_contradictions'):
            verdict = VerdictType.MISLEADING
            confidence = 0.65
            explanation = "Found contradictory information from different sources."
        elif avg_reliability < 0.6:
            verdict = VerdictType.UNVERIFIED
            confidence = 0.5
            explanation = "Sources found have low reliability scores."
        else:
            verdict = VerdictType.UNVERIFIED
            confidence = 0.55
            explanation = f"Found {len(evidence)} sources but cannot confirm claim with high confidence."
        
        reasoning_steps = [
            f"Analyzed {len(evidence)} sources",
            f"High-quality sources: {len(high_reliability)}",
            f"Average reliability: {avg_reliability:.0%}"
        ]
        
        return {
            'verdict': verdict,
            'confidence': confidence,
            'explanation': explanation,
            'reasoning_steps': reasoning_steps
        }