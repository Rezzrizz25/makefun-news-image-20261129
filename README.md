# The World Today — Sunday 29 November 2026

[![Bounty](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/Rezzrizz25/makefun-news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/Rezzrizz25/makefun-news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

One image summing up the world news of **Sunday 29 November 2026** — a
newspaper front page led by Spain's snap general election, with Taiwan's
local polls and nuclear referendum, the tanker attacks in the Strait of
Hormuz, the rising toll of the Afghan school blast, the Los Angeles
earthquake, and Spain's Davis Cup final — plus an "also today" ticker.

Entry for the [news-image-20261129](https://make.fun/c/news-image-20261129)
bounty on [make.fun](https://make.fun/r/v4m1pbv2) ($100, program/v1).

## The image

![The World Today — Sunday 29 November 2026](entry.png)

## How it works

`gen_image.py` (build time, Pillow) paints the front page into `entry.png`
(1024×1024, under 1 MiB). `main.ts` (Node 22, standard library only, no
network) validates that PNG — magic bytes, 1024×1024 header, size cap,
every chunk's CRC, a clean IEND ending, and a real spread of decoded
pixel values so a blank page can never pass — then copies it to
`/output/entry.png`. Two runs write identical bytes.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

## Sources

Headlines as reported on 29 November 2026 by Reuters, BBC, The Hindu,
Al Jazeera and The New York Times, among others. No facts invented.
