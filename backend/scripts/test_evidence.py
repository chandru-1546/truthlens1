import asyncio
import logging
from app.core.evidence_retriever import EvidenceRetriever

logging.basicConfig(level=logging.INFO)

async def main():
    er = EvidenceRetriever()
    claim = "COVID vaccines contain microchips"
    print("Claim:", claim)
    results = await er.gather_evidence(claim, ["COVID", "vaccine"]) 
    print("Found", len(results), "sources")
    for e in results:
        print(f"- [{e.source_type}] {e.title} | {e.url} | score={e.reliability_score}")

if __name__ == '__main__':
    asyncio.run(main())
