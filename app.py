"""Pagecite: the screen for this project.  python app.py  then open http://127.0.0.1:8703"""
import json
import time
from functools import lru_cache
from pathlib import Path

from webui import LOCK, need_model, serve
from filingsrag.answer import answer
from filingsrag.corpus import pages, questions
from filingsrag.search import Index

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def rag():
    import numpy as np
    all_pages, vec = pages(), HERE / "cache/vectors.npy"
    vectors = np.load(vec) if vec.exists() else None
    return all_pages, questions(), Index(all_pages, vectors), vectors is not None


@lru_cache(None)
def embedder():
    from fastembed import TextEmbedding
    return TextEmbedding("BAAI/bge-small-en-v1.5")


def info(_):
    all_pages, qs, _, dense = rag()
    res = HERE / "results/retrieval.json"
    return {"pages": len(all_pages), "filings": len({p["doc"] for p in all_pages}), "dense": dense,
            "companies": sorted({p["company"] for p in all_pages}),
            "questions": [{"q": q["question"], "company": q["doc_name"].split("_")[0], "gold": q["answer"],
                           "where": [f"{e['doc_name']} p{e['evidence_page_num'] + 1}" for e in q["evidence"]]} for q in qs[:40]],
            "results": json.loads(res.read_text())["runs"] if res.exists() else []}


def find(q):
    all_pages, _, index, dense = rag()
    if not str(q.get("question", "")).strip():
        raise ValueError("Type a question first.")
    mode = q.get("mode", "dense") if dense else "bm25"
    companies = {p["company"] for p in all_pages}
    allowed = {q["company"]} & companies if q.get("company") else companies
    start = time.perf_counter()
    vec = list(embedder().query_embed([q["question"]]))[0] if mode != "bm25" else None
    found = [all_pages[i] for i in index.search(q["question"], allowed, k=5, mode=mode, query_vector=vec)]
    return found, mode, round((time.perf_counter() - start) * 1000)


def search(q):
    found, mode, ms = find(q)
    return {"mode": mode, "ms": ms, "pages": [{"doc": p["doc"], "page": p["page"] + 1, "text": p["text"][:2500]} for p in found]}


def ask(q):
    need_model()
    found, _, _ = find(q)
    with LOCK:
        return answer(q["question"], found[:3])


if __name__ == "__main__":
    rag()
    serve(8703, info, search, ask)
