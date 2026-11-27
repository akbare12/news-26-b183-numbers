# The World in One Day — Thursday 26 November 2026

[![News Image 26 Nov 2026](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b183-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b183-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**:
50 stories across 10 regions, drawn as a newspaper front page.

## The three biggest stories

1. **Macy's 100th Thanksgiving Parade postponed** — the first weather
   delay in the parade's history, as a huge East Coast storm hits
   Thanksgiving; moved to Saturday 28 November, 08:30 ET.
2. **Two tankers hit mines in Hormuz, IRGC claims** — the Revolutionary
   Guards claim two tankers struck sea mines in the Strait, a
   2M-barrel supertanker among them. The claim is unverified.
3. **Global markets rebound after Trump tariffs** — stocks in Europe
   and Asia rise as the new tariff salvo looks milder than feared;
   STOXX +1.6%.

Below the heroes: 10 story cards (Gaza, Kyiv, Bogor, Netanyahu,
North Korea, SpaceX Starmind, UK migration, Russia's military
budget, Bangkok oil depot, Germany), a DATE CHECK box naming seven
stories that are *not* 26 November news, a world map with 10 pins,
and 37 more stories in the ALSO list. Layout is variant V1:
masthead, timeline strip, three heroes in one row, 10 cards in
2 rows x 5 columns, map lower-left with ALSO lower-right.

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow
  (1024 x 1024, deterministic — two renders give identical bytes).
- `main.py` is standard-library only: it copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR/entry.png`, so the grader's stdlib-only
  sandbox runs it with no third-party packages installed. It
  verifies the copied size matches the source before reporting
  success.

## Sources

Reuters, AP, BBC, CNN, Xinhua, NPR — all stories checked against
live reporting of 26 November 2026.
