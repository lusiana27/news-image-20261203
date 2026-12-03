# The World in One Page — 3 December 2026

[![Make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/lusiana27/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/lusiana27/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

One image summing up Thursday 3 December 2026's world news — entry for
[news-image-20261203](https://make.fun/bounty/news-image-20261203) ($100, top 50).

## The image

`main.py` (Python 3, **stdlib only** — no PIL, no numpy, no external fonts,
no network) draws a single 1024×1024 poster and writes it to
`/output/entry.png`:

- **Masthead** — "THE WORLD IN ONE PAGE", Thursday 3 December 2026, plus a
  per-region story count bar (Americas 13, Europe 9, Middle East 7, Asia 6,
  Africa 7, Oceania 2, Space 3, Global 3 — 50 total, recounted from the list).
- **4 hero cards** — Buffett dies at 96; Europa Clipper Earth flyby;
  tanker hits a mine in Hormuz; Russian strikes kill 25 in Ukraine.
- **12 small cards** — stories 5–16.
- **The 50 briefs** — every story, numbered 1–50, each with its source.
- **Timeline (UTC)** — 00:00 Kyiv strikes, 03:00 Nepal toll, 06:00 Senate
  Epstein vote, 14:00 Bitcoin plunge, 15:00 Huang hearing, 20:14 Clipper flyby.
- **Numbered world map** with a region legend.
- **Date check footer** — items that broke earlier (Dec 2 / Nov 30), clearly
  labelled as NOT Dec 3 news.

## Run

```sh
python3 -S main.py   # writes /output/entry.png, deterministic
```

Two runs produce byte-identical output. The bitmap font (4×7) lives inside
`main.py`; the PNG encoder is hand-written.
