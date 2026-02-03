"""
Claim processing and analysis module
"""
import re
from typing import List
from langdetect import detect
from app.models import ClaimAnalysis
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


class ClaimProcessor:
    """Process and analyze claims for verification"""
    
    # Opinion indicators
    OPINION_KEYWORDS = [
        "i think", "i believe", "in my opinion", "i feel",
        "should", "ought to", "better", "worse", "best", "worst"
    ]
    
    # Future speculation indicators
    FUTURE_KEYWORDS = [
        "will", "going to", "shall", "predict", "forecast",
        "expect", "might", "could", "may"
    ]
    
    def __init__(self):
        self.logger = logger
    
    async def analyze(self, claim: str) -> ClaimAnalysis:
        """Analyze a claim and extract metadata"""
        
        # Clean the text
        cleaned = self._clean_text(claim)
        
        # Detect language
        try:
            language = detect(cleaned)
        except:
            language = "en"  # Default to English
        
        # Check if opinion
        is_opinion = self._is_opinion(cleaned)
        
        # Check if future speculation
        is_future = self._is_future_speculation(cleaned)
        
        # Determine claim type
        if is_opinion:
            claim_type = "opinion"
        elif is_future:
            claim_type = "speculation"
        else:
            claim_type = "factual"
        
        # Extract key entities (simplified)
        entities = self._extract_entities(cleaned)
        
        return ClaimAnalysis(
            original_claim=claim,
            cleaned_claim=cleaned,
            is_opinion=is_opinion,
            is_future_speculation=is_future,
            language=language,
            claim_type=claim_type,
            key_entities=entities
        )
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www.\S+', '', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        
        return text.strip()
    
    def _is_opinion(self, text: str) -> bool:
        """Detect if text is an opinion"""
        text_lower = text.lower()
        
        # Check for opinion keywords
        for keyword in self.OPINION_KEYWORDS:
            if keyword in text_lower:
                return True
        
        # Check for subjective adjectives (simplified)
        subjective_patterns = [
            r'\b(amazing|terrible|beautiful|ugly|great|awful)\b'
        ]
        
        for pattern in subjective_patterns:
            if re.search(pattern, text_lower):
                return True
        
        return False
    
    def _is_future_speculation(self, text: str) -> bool:
        """Detect if text is about future events"""
        text_lower = text.lower()
        
        for keyword in self.FUTURE_KEYWORDS:
            if f" {keyword} " in f" {text_lower} ":
                return True
        
        # Check for year references in the future
        future_year_pattern = r'\b(202[6-9]|20[3-9]\d)\b'
        if re.search(future_year_pattern, text):
            return True
        
        return False
    
    def _extract_entities(self, text: str) -> List[str]:
        """Extract key entities from text (simplified)"""
        entities = []
        
        # Extract capitalized words (potential proper nouns)
        words = text.split()
        for word in words:
            # Skip common words
            if word[0].isupper() and len(word) > 2 and word not in [
                'The', 'A', 'An', 'This', 'That', 'These', 'Those'
            ]:
                entities.append(word)
        
        # Remove duplicates and limit
        entities = list(set(entities))[:5]
        
        return entities