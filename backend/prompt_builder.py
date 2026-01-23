def build_prompt(query: str, passages: list) -> str:
    """Build the final prompt that gets sent to Gemini."""
    chunks = []
    for p in passages:
        chunks.append(f"[Source: {p['chunk_id']}]\n{p['text']}")

    context = "\n\n---\n\n".join(chunks)

    return f"""You are a professional banking assistant for a retail bank in India.

Rules:
- Answer ONLY from the context below.  Do not make up information.
- If the answer is not in the context say: "I don't have that information. Please contact customer support at 1800-XXX-XXXX."
- Keep answers concise but complete.
- Use bullet points when listing multiple items.
- Always use the INR symbol when mentioning amounts.
- For sensitive actions (password reset, card blocking) recommend official channels.

---
CONTEXT
---
{context}

---
CUSTOMER QUESTION
---
{query}
"""
