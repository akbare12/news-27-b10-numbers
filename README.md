# Friday 27 November 2026 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/akbare12/news-27-b10-numbers/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/akbare12/news-27-b10-numbers/reward.svg)](https://make.fun/bounty/news-image-20261127)

One front page that sums up Friday 27 November 2026: **36 stories across
5 regions** — a giant serif date, a strip of 6 big numbers, 3 picture
heroes, 12 picture cards, a dotted world map with numbered pins, 21 more
briefs, and a red-border DATE CHECK.

## The day's three biggest stories

The hero trio for this variant (Trio C): New Zealand's hung parliament on
the left, China's stock surge in the centre (gold frame), and the overnight
drone attack on the right.

1. **New Zealand hung 65-65** — the official count leaves both blocs on 65
   of 130 seats; 66 are needed to govern, so Opportunity (7 seats) decides
   who governs. Labour won the party vote (29.88% vs 28.35%) but holds four
   fewer seats.
2. **China stocks jump +4.2%** — the biggest surge in two years.
3. **155 drones overnight over Ukraine** — 83 jet-powered Shaheds, 110
   downed, 27 sites hit, 1 killed in Zaporizhzhia; power exports halted.

## What is inside

- **The day in numbers:** 155 drones · 83 jet Shaheds · 27 locations ·
  24/27 backed · 65-65 · 12,000 Ebola cases.
- **Region bar:** Europe 17 · Asia-Pacific 7 · Americas 5 · Middle East 4 ·
  Africa 3.
- **DATE CHECK (left out on purpose):** Hormuz IRGC mine claim 25-26 Nov,
  Huawei guilty 24 Nov, COP31 no deal 22 Nov, Macy's parade 25 Nov, Trump
  tariffs 25 Nov, SpaceX Starmind 25 Nov. Not yet: COP31 final vote,
  NZ re-election decision.
- **How sure:** every story carries a C (confirmed, 2+ outlets) or R
  (reported, 1 outlet) badge plus its source — AP, Reuters, BBC, RNZ,
  Electoral Commission NZ, Kyiv Post, Argus, Brief Daily, OpenChronicle.
- No UTC timeline strip: the only clock time verified for this day is the
  NZ official count (01:00 UTC, 14:00 NZDT), so no unverified times are
  printed. Houthi Jazan and Gaza (10 killed) are labelled Thu 26 Nov.
  All facts follow the 27 November 2026 canon (KANON-20261127).

## How it runs

`gen.py` (Pillow, build time only) draws `entry.png` (1024x1024, under
1 MiB). `main.py` is standard-library only: it copies `entry.png` into
`MAKEFUN_OUTPUT_DIR` with `shutil.copyfile`, file mode 0644.

```sh
python3 gen.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Scenes are drawn illustrations, not photographs. All text is in English.
