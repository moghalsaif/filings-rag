import json
from pathlib import Path
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
FB = ROOT / "data/financebench"


def questions():
    return [json.loads(l) for l in (FB / "data/financebench_open_source.jsonl").open()]


def pages():
    """One record per PDF page for every filing that a question refers to (page numbers are 0-based)."""
    cache = ROOT / "cache/pages.json"
    if cache.exists():
        return json.loads(cache.read_text())
    out = []
    for name in sorted({q["doc_name"] for q in questions()}):
        with fitz.open(FB / "pdfs" / f"{name}.pdf") as doc:
            out += [{"doc": name, "page": i, "company": name.split("_")[0], "text": p.get_text()}
                    for i, p in enumerate(doc)]
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(out))
    return out
