[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/karyawan-001/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/karyawan-001/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

# The World — Sunday 6 December 2026

One image that sums up the world's news of Sunday 6 December 2026,
drawn as a newspaper front page. The lead story is the militant
attack on Barrick's Reko Diq copper-gold mine in Pakistan, where
eight hostages were killed before security forces killed all seven
gunmen. Around it sit a simplified world map with the stories marked
by region, 36 more story tiles grouped by region, a short timeline
of the day, and a sources footer — 37 stories in all.

## What the picture shows

- **Masthead:** THE WORLD, dated Sunday 6 December 2026.
- **Lead panel:** the Pakistan mine attack, with three stat boxes —
  8 hostages dead, 7 gunmen killed, 3 foreigners dead.
- **World map:** a simplified map strip marking where the day's news
  happened, with a count of stories per region.
- **Story tiles:** 36 short tiles, each with a region tag, a headline
  and a one-line summary, covering Europe, the Middle East,
  Asia-Pacific, South Asia, North America, Africa, Latin America,
  Oceania, and global, climate and sport stories.
- **Timeline:** the day in order, from the Pakistan mine attack to
  the late Brentford equaliser against Manchester City.
- **Footer:** the outlets the stories were drawn from.

The stories are the events reported on 6 December 2026: the
Pakistan mine attack, the first US military execution by firing
squad since 1961, Bitcoin falling below $41,000, the MI6 chief
saying more than 600,000 Russian troops have been killed in
Ukraine, the Saudi-led coalition's response to Houthi threats
against Riyadh, the China tunnel fire that killed 26, the Chinese
water-cannon incident against a Philippine coast guard ship, the
Hezbollah protests in Beirut, and much more. The full list, with
its source outlet for each story, is in SOURCES.md.

## How to run it

The program needs Python 3.13 and nothing else — only the standard
library is used. It draws the picture with its own tiny PNG encoder
and its own small bitmap font, both written inside `main.py`, so it
works with no network and no installed packages.

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png`: a 1024 by 1024 PNG, well under the
1 MiB limit. Run it twice and the two files are byte-identical —
the program reads no clock, no randomness and no network.

## Files

- `main.py` — the whole entry: it draws the front page and writes
  the PNG.
- `SOURCES.md` — every story on the image and the outlet it came from.
- `LICENSE` — MIT licence.

## Competition

This entry is for the make.fun competition
[Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206)
(`news-image-20261206`, $100 shared by the 50 best entries, deadline
8 December 2026, 07:00 WIB).

Built with make.fun — join with my referral link:
[https://make.fun/r/7n7dapse](https://make.fun/r/7n7dapse)
