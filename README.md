# makefun-news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/sambob0606/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/sambob0606/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Sum up Friday 27 November 2026's world news in one image. A pure-stdlib
Python program draws a newspaper front page as a 1024x1024 PNG: a
masthead naming the day, a hero on Hormuz tensions, panels on the EU
Ukraine loan, Spain's Sunday vote, US Thanksgiving storms, the UN's 16
hunger hotspots, Taiwan's local vote and New Zealand's one-seat-short
coalition, plus a footer strip with the rest of the day.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program writes `out/entry.png` (1024x1024, deterministic: two runs
produce byte-identical files). It needs nothing but Python 3.13's
standard library and no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=w3shbtmr&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
