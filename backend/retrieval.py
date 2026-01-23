import glob
import os
import re

# Maps each FAQ file to keywords that indicate relevance.
# When the user query contains any of these keywords the file gets a big score boost.
TOPIC_KEYWORDS = {
    "faq1.txt": [
        "home loan", "housing loan", "mortgage", "down payment",
        "home loan interest", "home loan eligibility",
    ],
    "home_loan_information.txt": [
        "home loan", "housing loan", "property loan", "mortgage",
        "home loan documents", "home loan process", "ltv",
    ],
    "policies.txt": [
        "account", "balance", "savings", "current account",
        "minimum balance", "atm", "debit card", "locker",
        "cheque", "transaction limit",
    ],
    "personal_loans.txt": [
        "personal loan", "unsecured loan", "emi",
        "loan eligibility", "foreclosure", "prepayment",
    ],
    "personal_banking_faqs.txt": [
        "savings account", "account opening", "fund transfer",
        "passbook", "nomination", "account closure",
    ],
    "credit_cards.txt": [
        "credit card", "reward points", "credit limit",
        "billing", "annual fee", "card lost", "cashback",
    ],
    "credit_card_information.txt": [
        "credit card", "credit score", "emi conversion",
        "chargeback", "card blocking", "co-branded",
    ],
    "netbanking_upi.txt": [
        "net banking", "internet banking", "upi", "neft",
        "rtgs", "imps", "upi pin", "online payment",
    ],
    "digital_banking_security.txt": [
        "phishing", "online fraud", "sim swap", "mobile banking",
        "internet banking", "upi fraud", "cyber", "ombudsman",
    ],
    "fixed_deposits.txt": [
        "fixed deposit", "fd", "fd interest", "fd rate",
        "tax saving fd", "premature withdrawal",
    ],
    "investment_products.txt": [
        "mutual fund", "sip", "ppf", "nps", "recurring deposit",
        "investment", "elss", "tax saving", "retirement",
    ],
    "loan_products.txt": [
        "car loan", "gold loan", "education loan", "business loan",
        "mudra", "loan against property",
    ],
    "complaints_grievances.txt": [
        "complaint", "grievance", "refund", "dispute",
        "unauthorized transaction", "fraud", "escalate",
    ],
}


def _score_document(query: str, filename: str, text: str) -> float:
    """Give a relevance score to a document based on keyword overlap."""
    q = query.lower()
    score = 0.0

    # boost from curated keyword list
    for keyword in TOPIC_KEYWORDS.get(filename, []):
        if keyword in q:
            score += 10.0

    # generic word-overlap score
    words = set(re.findall(r"\b\w+\b", q))
    lower_text = text.lower()
    for w in words:
        if len(w) > 3:
            hits = lower_text.count(w)
            score += min(hits * 0.5, 5.0)

    return score


def _pick_best_sections(query: str, text: str, max_chars: int = 2000) -> str:
    """Return the most relevant Q&A sections from a document."""
    words = set(re.findall(r"\b\w+\b", query.lower()))
    sections = re.split(r"\n(?=Q:|===)", text)

    scored = []
    for sec in sections:
        sec = sec.strip()
        if len(sec) < 10:
            continue
        hits = sum(1 for w in words if len(w) > 3 and w in sec.lower())
        scored.append((hits, sec))

    scored.sort(key=lambda x: x[0], reverse=True)

    result, length = [], 0
    for _, sec in scored:
        if length + len(sec) > max_chars and result:
            break
        result.append(sec)
        length += len(sec) + 2

    return "\n\n".join(result) if result else text[:max_chars]


def retrieve_top_k(query: str, k: int = 3) -> list:
    """Return the *k* most relevant FAQ documents for a user query."""
    here = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(here)
    pattern = os.path.join(project_root, "data", "faqs", "*.txt")

    docs = []
    for filepath in glob.glob(pattern):
        with open(filepath, encoding="utf-8") as f:
            text = f.read()
        fname = os.path.basename(filepath)
        score = _score_document(query, fname, text)
        docs.append({"chunk_id": fname, "text": text, "score": score})

    docs.sort(key=lambda d: d["score"], reverse=True)

    results = []
    for doc in docs[:k]:
        trimmed = _pick_best_sections(query, doc["text"])
        results.append({"chunk_id": doc["chunk_id"], "text": trimmed})

    return results
