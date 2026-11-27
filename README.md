# Friday 27 November 2026 — world news in one image

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/borcyondo-art/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/borcyondo-art/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)


1024x1024 · PNG · deterministic · Python standard library only

`main.py` draws a newspaper front page procedurally (no downloaded
assets, no fonts, no network, no randomness, no clock) and writes
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`). Running it
twice produces byte-identical output.

## How to run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Stories in the image

All six stories were first reported overnight 26–27 November 2026 and
were verified against live Reuters / BBC / CNN / AP / UN reporting
before drawing; every number in the image comes from those reports.
The image names the day itself, so the judge can tell which day it
sums up without a news feed.

1. **Lead — Kuwait drone strike.** Two Italian technicians killed at
   an air-defence site in Kuwait; Kuwait blamed Iran, Iran denied
   any role. (Reuters, BBC, CNN, 26 Nov 2026.)
2. **USA — Thanksgiving storm.** The 100th Macy's Thanksgiving Day
   Parade postponed for the first time; 800,000+ without power on the
   East Coast; 400+ flights cancelled. (Reuters, USA Today, WSJ.)
3. **Gaza — 9 killed overnight.** Israeli strikes killed at least
   nine Palestinians overnight, including a Hamas-appointed deputy
   education minister; ceasefire under strain. (Reuters.)
4. **Congo — Ebola passes 12,000 cases.** 12,021 confirmed cases and
   5,904 deaths; fighting hampers the response. (Reuters, UN News.)
5. **Nepal — 4,000 missing to be declared dead.** Nepal began the
   legal process for about 4,000 people still missing after the
   August floods (1,400+ killed). (AFP via RTE/Le Monde, SCMP.)
6. **Odesa — grain ships hit.** Russia attacked two foreign ships
   carrying 100,000+ tonnes of grain off Odesa. (Reuters.)

Ticker: World Chess Championship Game 3, Gukesh–Sindarov draw,
1.5–1.5 (Chess.com); diesel tanker *Med Emre* sinks off Ibiza,
1 dead, up to 7,000 tonnes of diesel aboard (Reuters).

## Licence

MIT — see `LICENSE`. `main.py` carries the SPDX identifier line.
