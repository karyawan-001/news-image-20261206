[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/karyawan-001/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/karyawan-001/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

# The World — Sunday 6 December 2026

A single picture that gathers the world's news of Sunday 6 December
2026 onto one newspaper front page. The front page leads with the
attack on the Reko Diq copper-gold mine in Pakistan, where gunmen
seized about thirty workers and eight hostages were killed before
troops killed all seven attackers. Around the lead story sit a
stylised world map with the day's news marked by region, thirty-nine
short story tiles grouped by region, a timeline of the day in order,
and a footer naming the outlets the stories came from — forty
stories in all.

## What the picture holds

- **Masthead:** THE WORLD, dated Sunday 6 December 2026.
- **Lead panel:** the Pakistan mine attack, with a short summary and
  three number boxes — 8 hostages dead, 7 gunmen killed, 950 rescued.
- **Side panel:** the siege in numbers — about 30 workers seized,
  14 people wounded, 1,251 evacuated by troops.
- **World map:** a simplified map strip marking where the day's news
  happened, with a count of stories for each region.
- **Story tiles:** thirty-nine short tiles, each with a region tag and
  a headline, covering South Asia, the Middle East, Europe, North
  America, Asia-Pacific, Latin America, and global stories.
- **Timeline:** the day in order, from Bitcoin slipping below
  $41,000 overnight to the late Brentford equaliser against
  Manchester City.
- **Footer:** the outlets the stories were drawn from.

The stories are the events reported on 6 December 2026: the Pakistan
mine attack, the first United States military execution by firing
squad since 1961, Bitcoin falling below $41,000, the MI6 chief
saying more than 600,000 Russian troops have been killed in Ukraine,
the Saudi-led coalition's response to Houthi threats against Riyadh,
the China tunnel fire that killed 26, the Chinese water-cannon
incident against a Philippine coast guard ship, the Hezbollah
protests in Beirut, and much more. The full list, with its source
outlet for each story, is in SOURCES.md.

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
