#!/bin/sh
# FinanceBench open sample: CC BY-NC 4.0, noncommercial use only. Not stored in this repo.
set -e
mkdir -p data && cd data
[ -d financebench ] || git clone -q https://github.com/patronus-ai/financebench.git
git -C financebench checkout -q cc39aeb4afdf33909ee1412188bf89035950c2eb
