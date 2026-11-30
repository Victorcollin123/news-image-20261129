# THE WORLD — Sunday 29 November 2026: Spain result, Myanmar toll, Alaska M7.5, Taiwan votes nuclear back, and 75 more stories in one image

[![Competition](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/Victorcollin123/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/Victorcollin123/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

## What this is

A one-page newspaper front page for Sunday, 29 November 2026, drawn entirely
in code as a single 1024x1024 PNG. No photos, no fetched images, no fonts
from disk: every letter comes from a 5x7 bitmap font drawn by the script,
and the PNG itself is encoded by hand with zlib.

The page carries 79 stories:

- **3 lead stories** — Spain's election result (PP 133, Vox 52, PSOE 115,
  Sanchez concedes, the right bloc on 185 of 350 seats); Taiwan votes to
  scrap its nuclear-free policy; Myanmar airstrikes kill about 60 in three
  days, 21 of them at a wedding in Moe Bye.
- **60 briefs in "THE DAY IN BRIEF"** — Alaska's M7.5 quake and tsunami
  alert, three Houthi missiles fired at Riyadh, Albanese lands in Mexico
  after Costa Rica bars her, the Peru helicopter crash, the Swiss arms-export
  referendum, the Kenya cult conviction, OPEC+ freezing output into 2027,
  and more from every region.
- **16 items in "SPORT AND CULTURE"** — Arsenal 2-2 Man City, Brentford
  routing Man Utd 4-0, Real Madrid 1-2 Alaves, Russell on pole in Qatar,
  Antonelli winning the Qatar GP, Sindarov beating Gukesh to lead the World
  Chess Championship 3-2, and Mike Love of the Beach Boys dying at 85.
- **A by-the-numbers strip** — 185, 133, 7.5, 60, 7.4M, 79.6%.

Every headline was checked against wire and outlet reporting of the day;
nothing on the page is invented. Where the first reports disagreed on a
detail (Spain's final seat counts moved between 133 and 134 in early
counts), the page uses the widely reported election-night figures.

## How to run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024x1024). The script needs only the Python
standard library, runs the same on any machine, and produces a
byte-identical PNG on every run — no clock, no randomness, no network, no
input files.

## Contents

- `main.py` — the whole entry: bitmap font, page layout, PNG encoder, and
  all 79 stories. Run it twice and the two PNGs hash identically.
- `README.md` — this file.

## Sources

Election-night and wire reporting of 29 November 2026 from the Associated
Press, AFP, Reuters, Al Jazeera, BBC, Taipei Times, SWI swissinfo.ch,
Channel News Asia, Dawn, and the sports desks covering the Premier League,
La Liga, Formula 1, and the FIDE World Chess Championship in Geneva.
