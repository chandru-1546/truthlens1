"""Simple TruthLens Test Server"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="TruthLens API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VerificationRequest(BaseModel):
    claim: str
    language: str = "en"

@app.get("/")
async def root():
    return {"message": "TruthLens API", "version": "1.0.0", "status": "active"}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "truthlens-api"}

@app.post("/api/v1/verify")
async def verify(request: VerificationRequest):
    claim = request.claim
    
    return {
        "verdict": "Likely Real",
        "confidence": 0.75,
        "explanation": f"Test response for claim: {claim[:100]}",
        "evidence": [
            {
                "title": "Demo Source",
                "url": "https://example.com",
                "snippet": "This is demo evidence",
                "source_type": "news",
                "reliability_score": 0.8
            }
        ],
        "reasoning_steps": [
            "Received claim",
            "Test mode active",
            "Returning demo response"
        ],
        "warnings": [],
        "disclaimer": "This is an AI-assisted verification."
    }