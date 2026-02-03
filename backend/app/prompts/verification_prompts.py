"""
Prompt templates for AI reasoning
"""

VERIFICATION_PROMPT_TEMPLATE = """You are TruthLens, an expert fact-checker. Your job is to analyze claims and provide evidence-based verdicts.

CLAIM TO VERIFY:
{claim}

EVIDENCE FOUND:
{evidence}

RULE-BASED ANALYSIS:
{rule_analysis}

INSTRUCTIONS:
1. Carefully review the claim and all available evidence
2. Consider the reliability of each source
3. Look for consensus or contradictions
4. Be aware of potential biases or misinformation patterns
5. Provide a clear, evidence-based verdict

Your response MUST follow this exact format:

VERDICT: [Choose one: LIKELY_REAL | MISLEADING | UNVERIFIED]
CONFIDENCE: [A number between 0.0 and 1.0]
EXPLANATION: [2-3 sentences explaining your reasoning]
REASONING:
1. [First reasoning step]
2. [Second reasoning step]
3. [Third reasoning step]

IMPORTANT GUIDELINES:
- Never claim 100% certainty (max confidence: 0.95)
- If evidence is contradictory, use MISLEADING
- If insufficient evidence, use UNVERIFIED
- Base your verdict ONLY on the provided evidence
- Be concise and clear in your explanation

Begin your analysis:"""

SIMPLE_VERIFICATION_PROMPT = """Analyze this claim: "{claim}"

Based on the evidence provided, is this claim:
A) Likely Real
B) Misleading (partially true/out of context)
C) Unverified/Possibly Fake

Evidence summary:
{evidence_summary}

Provide verdict and brief explanation."""