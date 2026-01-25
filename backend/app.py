import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from retrieval import retrieve_top_k
from prompt_builder import build_prompt
from gemini_client import call_gemini

app = FastAPI(title="Banking Query Assistant", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# friendly display names for the source files
SOURCE_LABELS = {
    "faq1.txt": "Home Loans FAQ",
    "policies.txt": "Banking Policies",
    "personal_loans.txt": "Personal Loans",
    "personal_banking_faqs.txt": "Personal Banking",
    "credit_cards.txt": "Credit Cards",
    "credit_card_information.txt": "Credit Cards (Detailed)",
    "netbanking_upi.txt": "Net Banking & UPI",
    "digital_banking_security.txt": "Digital Banking & Security",
    "fixed_deposits.txt": "Fixed Deposits",
    "investment_products.txt": "Investment Products",
    "loan_products.txt": "Loan Products",
    "home_loan_information.txt": "Home Loans (Detailed)",
    "complaints_grievances.txt": "Complaints & Grievances",
}


class ChatRequest(BaseModel):
    query: str
    num_sources: Optional[int] = 3


class ChatResponse(BaseModel):
    answer: str
    sources: list
    query: str


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.query or len(req.query.strip()) < 3:
        raise HTTPException(400, "Query must be at least 3 characters")

    try:
        passages = retrieve_top_k(req.query, k=req.num_sources)
        prompt = build_prompt(req.query, passages)
        raw = call_gemini(prompt)
        answer = raw["choices"][0]["message"]["content"]

        sources = [
            SOURCE_LABELS.get(p["chunk_id"], p["chunk_id"])
            for p in passages
        ]

        return ChatResponse(answer=answer, sources=sources, query=req.query)

    except Exception as exc:
        raise HTTPException(500, f"Failed to process query: {exc}")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/topics")
def topics():
    return {
        "topics": [
            "Home Loans",
            "Personal Loans",
            "Credit Cards",
            "Fixed Deposits & Investments",
            "Net Banking & UPI",
            "Account Policies",
            "Complaints & Grievances",
        ]
    }


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8080))
    uvicorn.run(app, host="0.0.0.0", port=port)
