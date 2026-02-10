import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from prompt_builder import build_prompt


def test_prompt_contains_query():
    passages = [{"chunk_id": "faq1.txt", "text": "some context here"}]
    result = build_prompt("what is home loan", passages)
    assert "what is home loan" in result


def test_prompt_contains_context():
    passages = [
        {"chunk_id": "faq1.txt", "text": "Home loan requires 20% down payment"},
        {"chunk_id": "policies.txt", "text": "Minimum balance is 1000"},
    ]
    result = build_prompt("tell me about loans", passages)
    assert "20% down payment" in result
    assert "Minimum balance" in result


def test_prompt_contains_source_labels():
    passages = [{"chunk_id": "credit_cards.txt", "text": "some info"}]
    result = build_prompt("credit card info", passages)
    assert "credit_cards.txt" in result


def test_empty_passages():
    result = build_prompt("hello", [])
    assert "hello" in result
