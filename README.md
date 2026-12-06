# THE WORLD TODAY — 6 December 2026

[![news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/Arifpratama19/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/Arifpratama19/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A single-image newspaper front page summing up the world's news of Sunday, 6 December 2026 — 48 dated stories from 25+ regions with four illustrated scenes, drawn deterministically with Python's standard library only.

Entry for the [news-image-20261206 bounty on make.fun](https://make.fun/bounty/news-image-20261206).

## How it works

`main.py` (Python 3.13, standard library only — no PIL, no system fonts, no network) draws the front page and writes it to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`). The image is 1024×1024 pixels, under 1 MiB, and byte-identical on every run.

Run it locally:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```
