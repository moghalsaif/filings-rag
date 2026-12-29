import numpy as np
from filingsrag.search import Index, rrf

PAGES = [{"company": "A", "text": "capital expenditure was 10"}, {"company": "B", "text": "capital expenditure was 99"},
         {"company": "A", "text": "our offices"}]


def test_other_companies_are_never_returned():
    index = Index(PAGES, np.eye(3))
    found = index.search("capital expenditure", {"A"}, mode="hybrid", query_vector=np.array([0, 1, 0]))
    assert found and all(PAGES[i]["company"] == "A" for i in found)


def test_no_permission_means_no_results():
    assert Index(PAGES).search("capital", set(), mode="bm25") == []


def test_fusion_prefers_agreement():
    assert rrf([[1, 2, 3], [2, 4, 1]])[0] == 2


def test_answer_without_a_real_citation_is_refused():
    from filingsrag.answer import REFUSAL, check
    pages = [{"doc": "A_2022", "page": 0, "text": "x", "company": "A"}]
    assert check({"found": True, "answer": "5", "source": 7}, pages)["answer"] == REFUSAL
    assert check({"found": True, "answer": "5", "source": 1}, pages)["citation"] == {"doc": "A_2022", "page": 1}
