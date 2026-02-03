"""
TruthLens Prompt Templates Module

Contains LLM prompt templates for AI-powered verification
"""

from app.prompts.verification_prompts import (
    VERIFICATION_PROMPT_TEMPLATE,
    SIMPLE_VERIFICATION_PROMPT
)

__all__ = [
    "VERIFICATION_PROMPT_TEMPLATE",
    "SIMPLE_VERIFICATION_PROMPT"
]