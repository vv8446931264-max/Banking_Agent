import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from retrieval import retrieve_top_k, _score_document


def test_home_loan_query_returns_home_loan_docs():
    results = retrieve_top_k("how do I apply for home loan", k=3)
    filenames = [r["chunk_id"] for r in results]
    assert any("home" in f or "faq1" in f for f in filenames), f"Expected home loan doc, got {filenames}"


def test_credit_card_query():
    results = retrieve_top_k("what credit cards do you offer", k=2)
    filenames = [r["chunk_id"] for r in results]
    assert any("credit" in f for f in filenames), f"Expected credit card doc, got {filenames}"


def test_upi_query():
    results = retrieve_top_k("how to reset UPI pin", k=2)
    filenames = [r["chunk_id"] for r in results]
    assert any("upi" in f or "netbanking" in f or "digital" in f for f in filenames)


def test_score_document_keyword_match():
    score = _score_document("home loan eligibility", "faq1.txt", "home loan information here")
    assert score > 0, "Score should be positive for matching keywords"


def test_score_document_no_match():
    score = _score_document("credit card", "faq1.txt", "home loan information")
    # faq1.txt keywords are about home loans, not credit cards
    # should still get some score from word overlap but less
    assert score >= 0


def test_retrieve_returns_correct_count():
    results = retrieve_top_k("personal loan emi calculator", k=5)
    assert len(results) <= 5
    assert len(results) > 0


def test_results_have_required_fields():
    results = retrieve_top_k("fixed deposit rates", k=1)
    for r in results:
        assert "chunk_id" in r
        assert "text" in r
        assert len(r["text"]) > 0
