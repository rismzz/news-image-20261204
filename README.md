# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/rismzz/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/rismzz/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A dense one-day broadsheet summing up Friday 4 December 2026's world news in a single 1024×1024 image: giant date masthead, lead story (Bitcoin crashes 12% on quantum fear as gold soars), a day-in-order UTC strip, 3 sections × 25 verified stories, a markets ticker and a visible DATE CHECK line. **Early edition built 00:30 UTC** from stories verified at that hour; a full-day rebuild replaces it before entries close.

## Run it

```sh
python3 render_frontpage.py
python3 main.py
```

`render_frontpage.py` draws the broadsheet from `stories.json` with Pillow (deterministic, stdlib + Pillow, no network). `main.py` verifies `entry.png` (PNG magic, IHDR, 1024×1024, ≤ 1 MiB) and copies it byte-for-byte to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=aa4mcy45&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
