# Can you see lithium supply coming from space?

Chile dries lithium brine in huge desert ponds for up to two years. This study measures those ponds in free satellite images and asks two questions: does the pond area tell you how much lithium Chile will export two years later, and could you have traded lithium stocks on it?

I wanted to test a trading idea on an everyday industrial metal instead of gold or silver, using an unusual source of data.

**Answer: no sign of it.** Pond growth did not improve the export forecast, and the trade earned too little to tell from zero. By the rule set before any result was seen, both answers are "can't tell", because a modest link is still possible.

The planned run measures association. It is not a record of a signal someone could have traded, because it used images from after each date. A rebuild from earlier images only gives much the same result ([below](#could-the-signal-have-been-built-at-the-time)).

Start with the one-page memo: [MEMO.pdf](MEMO.pdf).

## Who did what

I made this with Claude, an AI assistant. The idea is mine. Before any comparison was run I also made three
choices, recorded in [PLAN.md](PLAN.md). Two went against what Claude suggested: I counted all three groups
of ponds, where it suggested only the lithium side, and I used a 24-month delay, where it suggested 18. The
third was to bet against lithium when ponds grow. Claude wrote the code and drafted the memo and most of this page.

## What the tests found

| Question | Result | 90% range | Beats |
|---|---|---|---|
| **10% more pond area goes with this change in exports 24 months later** | −1.0% | −10% to +8% | 46% |
| **Trade: monthly return after costs, against SPY** | +0.2% | −1.8% to +2.0% | 55% |

"Beats" is the share of comparison runs, with the pond series slid to the wrong dates, that the real result beat. A "yes" needed at least 95%. Adding the ponds also made export forecasts worse: the typical error went from 0.35 to 0.50 (log points).

**What stands out.** From 2015 to 2025 the wet area fell 22% while exports reached 4.4 times their 2015 level. So surface area is a poor stand-in for supply: it says nothing about pond depth, lithium concentration or stock held. This was noticed after seeing the results.

## Could the signal have been built at the time?

Not the one in the planned run. Four steps looked forward: the pond outline used all years, a bad image was judged against the six nearest images on both sides, the satellites were matched using the whole record, and missing months were filled by a line to the next measured one.

On December 27, 2026, after the results were known and after an outside review, `scripts/point_in_time.py` rebuilt the signal for each month from images dated up to the end of that month. The plan's rules and its one-month trading delay are unchanged. The first signal is March 2007, built on 15 months of images, so no test month is lost.

| Test | Planned run | Earlier images only |
|---|---|---|
| **10% more pond area goes with this change in exports** | −1.0% (−10% to +8%) | −1.1% (−10% to +8%) |
| Beats | 46% | 46% |
| Export forecast error, without ponds then with them | 0.35, then 0.50 | 0.35, then 0.49 |
| **Trade, monthly return after costs** | +0.16% (−1.8% to +2.0%) | +0.16% (−1.8% to +2.0%) |
| Beats | 55% | 55% |

- **The two signals are close.** Over 238 months their correlation is 0.997. The largest gaps are in 2010 and 2011; in June 2010 pond growth reads 0.17 instead of 0.22 (log points). All 142 trade positions are the same.
- **The trade average is fragile.** The plan compares each reading with "its own median over all earlier months". The table uses the readings recorded in earlier months. Using the earlier months as redrawn with that month's images flips one position, November 2020, and the return becomes +0.52% a month (beats 64%, range −1.3% to +2.3%). The answer is still "can't tell".
- **Starting later does not find a link either.** Running the supply test from 2009, 2011 or May 2013 gives +0.7%, −1.8% and +2.4% per 10% of pond area, beating 58%, 35% and 79%.
- **This is still not a live track record.** The pond boxes and the wet and cloud cutoffs were chosen in 2026. The images are the USGS's current processing, and export figures are as published later. The export forecast also assumes a month's exports are known at the end of that month.

The monthly values of both signals are in `output/point_in_time.csv`.

### Every side check

| Check | 10% more pond area goes with | Beats |
|---|---|---|
| 6 months later | +0.4% | 57% |
| 12 months later | +0.3% | 46% |
| 18 months later | −0.5% | 46% |
| Only the lithium-side ponds (SQM south and Albemarle) | −0.8% | 54% |
| Only the northern, mostly potassium ponds | −0.5% | 32% |
| Only yellow-green ponds | +2.6% | 93% |
| Stricter wetness cutoff (0.05) | −0.6% | 45% |
| Looser wetness cutoff (0.12) | −1.3% | 49% |
| Backwards: exports 24 months **earlier** | −8.2% | 2% |

- **Yellow-green ponds** came closest, but this is one check of nine. Landsat 5 reads that color at only 45% to 66% of Landsat 8's level, so the early years are shaky.
- **The backwards check** says ponds grew more slowly two years after exports had grown fast. There is no explanation for it here.
- **Trade variations:** a lithium fund (LIT) made +0.05% a month, and using only the lithium-side ponds made +0.10%. Neither is different from zero.

## How it works

1. [PLAN.md](PLAN.md) set the ponds, the delay, the trade and the rule for each answer. The history of this folder shows it was saved before the tests ran.
2. A pixel counts as wet when it reflects almost no shortwave infrared light. Brine absorbs it and dry salt does not. 536 clear images cover 241 of 252 months.
3. Both exports and ponds are compared by growth, because two things that both rise over time always look related.
4. To judge luck, the pond series is slid along the calendar to every wrong date at least a year away, and the real result is compared with those.
5. `scripts/check.py` recomputes the main numbers of both runs a second way. `scripts/check_point_in_time.py` rebuilds every month of the point-in-time signal after throwing away all later images.

## Run it again

You need Python 3.12, and Google Chrome for the PDF.

```bash
python3.12 -m venv .venv
```

```bash
.venv/bin/pip install -r requirements.txt
```

The monthly pond and export tables are saved in `data/`. Stock prices come from Yahoo Finance and aren't included here, so download them first. After that the results rebuild in seconds:

```bash
.venv/bin/python scripts/download_trade.py
```

```bash
.venv/bin/python scripts/study.py
```

```bash
.venv/bin/python scripts/check.py
```

The point-in-time rebuild needs the images in `data/areas`, which are not saved in this folder (see below):

```bash
.venv/bin/python scripts/point_in_time.py
```

```bash
.venv/bin/python scripts/check_point_in_time.py
```

To rebuild the tables from the original sources, run these first. The images take a few minutes. The UN's free service limits requests, so the exports can take an hour or more, and the script picks up where it stopped.

```bash
.venv/bin/python scripts/measure_images.py 2006 2026
```

```bash
.venv/bin/python scripts/pond_area.py
```

```bash
.venv/bin/python scripts/download_trade.py
```

`scripts/pond_area.py 0.05` and `scripts/pond_area.py 0.12` rebuild the two wetness checks. `scripts/pictures.py`, `scripts/chart.py` and `scripts/memo.py` rebuild the memo.

## Limits

- Surface area is not depth, concentration or stock. A photo cannot show how much lithium a pond holds.
- The tests had limited power. Four times in five they would catch a link of 10% more pond area with about 14% more exports, or a trade earning about 2.2% a month, which is about 30% a year. A one-for-one link, or a trade earning several percent a year, could easily have been missed.
- Chile is one supplier among several, and companies can store lithium or ship it in other forms.
- Export weights from the UN run about 3% below press reports of Chilean customs data for the three months compared.

## Sources

| Source | Used for | How it was read |
|---|---|---|
| Landsat 5, 7, 8 and 9 (U.S. Geological Survey), through [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/) | Pond area and photos | Measured by the scripts |
| [UN Comtrade](https://comtradeplus.un.org/), HS 2836.91, Chile to the world | Exports | Downloaded |
| Yahoo Finance | Stock prices | Downloaded, not included here |
| [SQM technical report, March 2025](https://www.sec.gov/Archives/edgar/data/909037/000090903725000017/exhibit961-technicalrepo.htm) | Which ponds serve lithium, recovery projects since 2015, total pond area | Partly read; the 3,227 hectare figure came from a summary |
| [Albemarle technical report, 2022](https://www.sec.gov/Archives/edgar/data/915913/000091591323000025/exhibit9631231202110-ka.htm) | Permitted pond area | Summary only |
| [Albemarle 10-K, 2025](https://www.sec.gov/Archives/edgar/data/915913/000091591326000018/alb-20251231.htm) | 18 to 24 months of drying | Search excerpt |
| [*Sustainability* 17, 5631](https://mdpi.com/2071-1050/17/12/5631) | Earlier work linking pond area to production | Search excerpt |

The last four were not read in full, so check them against the originals before relying on them.
