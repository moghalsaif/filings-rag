# filings-rag

Page-level search and cited answers over 84 real company filings (12,013 pages) from the FinanceBench open sample. Pages a user may not see are removed before ranking.

![Architecture](docs/architecture.png)

## The app: Pagecite

![Pagecite](docs/screenshot.png)

[Watch the demo](docs/demo.mp4)

On a Mac, double-click `start.command`. Or by hand:

```sh
pip install -r requirements.txt
sh fetch_data.sh
python evaluate.py        # once, for meaning-based search
python app.py             # then open http://127.0.0.1:8703
```

The parts that use a model need [Ollama](https://ollama.com) running, or `LLM_URL` and `LLM_MODEL` set.

## Workflow

![Workflow](docs/workflow.png)

## Results

150 questions. A hit means the page holding the evidence was returned.

| Scope | Search | Right page first | In top 5 | In top 20 |
|---|---|---|---|---|
| all filings | bm25 | 6.0% | 10.7% | 16.0% |
| all filings | dense | 16.7% | 34.7% | 57.3% |
| all filings | hybrid | 7.3% | 18.7% | 54.0% |
| own company only | bm25 | 8.0% | 16.7% | 22.0% |
| own company only | dense | 18.7% | 38.7% | 64.0% |
| own company only | hybrid | 9.3% | 16.0% | 50.7% |

Meaning-based (dense) search is clearly best. Mixing in keyword search made results worse on this data. No disallowed page was returned in any run.

## Run it

```sh
pip install -r requirements.txt
sh fetch_data.sh
python evaluate.py        # embeds the pages first; slow on CPU, resumes if stopped
python -m pytest
```

## Limits

- The right page is missed in most top-5 searches.
- The answer step requires a citation to a retrieved page, but a small model can still state a wrong number from it. Answer accuracy has not been measured.
- FinanceBench is CC BY-NC 4.0 (noncommercial); the data is downloaded, not stored here.
