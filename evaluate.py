import json, os, sys, time
import numpy as np
from filingsrag.corpus import ROOT, pages, questions
from filingsrag.search import Index

MODEL = "BAAI/bge-small-en-v1.5"
BUDGET = int(os.environ.get("BUDGET", "0"))  # seconds per run; 0 means no limit


def embed(all_pages, qs):
    from fastembed import TextEmbedding
    model = TextEmbedding(MODEL)
    path = ROOT / "cache/vectors.npy"
    if not path.exists():
        # The model reads about 512 tokens, so each page is embedded from its first 2,000 characters.
        # Saved in parts, so an interrupted run carries on where it stopped.
        parts, start_time = [], time.time()
        for start in range(0, len(all_pages), 250):
            part = ROOT / f"cache/part-{start:05d}.npy"
            if not part.exists():
                if BUDGET and time.time() - start_time > BUDGET:
                    sys.exit(f"stopped at page {start}; run again to continue")
                texts = [p["text"][:2000] or " " for p in all_pages[start:start + 250]]
                np.save(part, np.array(list(model.embed(texts, batch_size=16))))
            parts.append(np.load(part))
        np.save(path, np.concatenate(parts))
    return np.load(path), list(model.query_embed([q["question"] for q in qs]))


def main():
    modes = sys.argv[1:] or ["bm25", "dense", "hybrid"]
    all_pages, qs = pages(), questions()
    vectors, qv = (embed(all_pages, qs) if set(modes) - {"bm25"} else (None, [None] * len(qs)))
    index = Index(all_pages, vectors)
    companies = {p["company"] for p in all_pages}
    results = {"filings": len({p["doc"] for p in all_pages}), "pages": len(all_pages), "questions": len(qs), "runs": []}
    for scope in ("all filings", "own company only"):
        for mode in modes:
            hits = {1: 0, 5: 0, 20: 0}
            leaks, times = 0, []
            for q, vec in zip(qs, qv):
                company = q["doc_name"].split("_")[0]
                allowed = companies if scope == "all filings" else {company}
                start = time.perf_counter()
                found = index.search(q["question"], allowed, k=20, mode=mode, query_vector=vec)
                times.append(time.perf_counter() - start)
                gold = {(e["doc_name"], e["evidence_page_num"]) for e in q["evidence"]}
                got = [(all_pages[i]["doc"], all_pages[i]["page"]) for i in found]
                leaks += sum(all_pages[i]["company"] not in allowed for i in found)
                for k in hits:
                    hits[k] += bool(gold & set(got[:k]))
            results["runs"].append({"scope": scope, "mode": mode, "leaked_pages": leaks,
                                    "median_ms": round(1000 * float(np.median(times)), 1),
                                    **{f"page_hit@{k}": round(v / len(qs), 3) for k, v in hits.items()}})
            print(results["runs"][-1], flush=True)
    (ROOT / "results/retrieval.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
