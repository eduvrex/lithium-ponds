# Plan: can you see lithium supply coming from space?

Written before comparing pond area with any export, price or stock return.

**Status: final. Eduardo made the three choices marked below on December 23, 2026, before any comparison was run.** For the first two he picked a different option from the one suggested to him: all three pond groups instead of only the lithium side, and 24 months instead of 18.

## The question

Chile's lithium starts as salty water that dries for a year or more in open ponds in the Salar de Atacama. Satellites have photographed those ponds for decades, free of charge.

1. **Supply.** Does the pond area today tell you how much lithium carbonate Chile will export about 24 months later?
2. **Trade.** If so, could you have traded lithium stocks on it, or did the market already know?

## What was already known when this was written

- A 2025 paper (*Sustainability* 17, 5631) linked pond area to production over 1985 to 2019. It did not test a forecast, a price or a stock. Only a search summary of it was read.
- Albemarle's 10-K filings give about 18 months for the drying step until 2023, and 18 to 24 months since.
- Exports have grown a great deal since 2006, and the ponds have too. Two things that both grow will look related even if neither drives the other. So every test here uses **growth**, not levels.
- Both companies report getting more lithium out of the same brine over time. That weakens the link between ponds and exports.
- A few recent export totals from news articles were seen while choosing the topic. No export series had been compared with the ponds.

## Data

| What | Source | Detail |
|---|---|---|
| Pond area | Landsat 5, 7, 8 and 9 surface reflectance, 30 m | Clear images from January 2006 to December 2026 |
| Exports | UN Comtrade, HS 2836.91 (lithium carbonate), Chile to the world | Monthly weight |
| Stocks | Yahoo Finance, adjusted for dividends and splits | SQM, Albemarle (ALB), SPY, and LIT as a check |

**Checked before the tests.** In 2021 SQM's wet area measured about 2,200 hectares against the 3,227 hectares of ponds in its technical report, and Albemarle's about 780 against a permit for 1,043. Wet area should be smaller, because some ponds are always drying out or being harvested.

**Wet pond.** Brine absorbs shortwave infrared light and dry salt reflects it. A pixel is wet when that reflectance is below 0.08. The month's area is the median of its clear images. Months without a clear image are filled by a straight line between neighbors, up to three months.

**Cloud.** White salt fools the standard cloud flag, so cloud is judged on the bare crust around the ponds. An image is used when less than 2% of that crust is flagged.

**Bad images.** Now and then something hides the ponds while the crust looks clear. An image is dropped when any pond group reads below 60% or above 167% of the typical value of the six images nearest in time.

**Different satellites.** Landsat 5 and 7 are put on Landsat 8's scale, using months when two satellites saw the ponds.

**Choice 1, which ponds.** All three groups added together: SQM north, SQM south and Albemarle. SQM's technical report ties its southern (MOP) wells to concentrated lithium and its northern (SOP) wells to potassium, so the potassium ponds may blur the signal. The lithium side alone (SQM south plus Albemarle) is a check. It is reported, but cannot change the answer.

## Test 1: supply

For each month *t*:

- **Pond growth** = log of average area over the three months to *t*, minus the same a year earlier.
- **Export growth to explain** = log of exports in the twelve months centered on *t* + 24 (months *t* + 19 to *t* + 30), minus log of exports in the twelve months to *t*.
- **What you would guess anyway** = export growth over the past year (twelve months to *t* against the twelve before).

Export growth is regressed on pond growth and the usual guess.

**Choice 2, the delay.** 24 months, the long end of Albemarle's current range. Delays of 6, 12 and 18 months are reported too, but cannot change the answer.

**How sure it is.** The windows overlap, so the test has far fewer separate observations than months. Ordinary errors would look far too precise. Instead the pond series is slid along the calendar by every possible amount of at least 12 months, wrapping around at the end. The result has to beat at least 95% of those shifted versions. The 90% range is the result minus the 95th and 5th percentiles of the shifted versions, after centering them on zero.

**What it can detect.** There are 206 months to test, March 2007 to April 2024. Slid versions of the pond series alone show that a slope has to reach about 0.90 to beat 95% of them. A real effect would be caught four times in five only if 10% more pond area went with about 14% more exports. A one-for-one link could easily be missed. This was measured before the real alignment was looked at.

**Forecast check.** From the point where 60 months of outcomes are known, a forecast with ponds is compared with one without, using only what was known at the time.

| Answer | Rule |
|---|---|
| **Yes** | The pond effect is positive, beats at least 95% of the shifted versions, **and** the forecast with ponds has a smaller typical error (RMSE) than the one without |
| **No** | The 90% range, from the shifted versions, lies entirely below 0.3. That means 10% more pond area goes with less than 3% more exports |
| **Can't tell** | Anything else |

## Test 2: the trade

**Choice 3, the direction.** More brine drying means more lithium coming, which should push the lithium price down. So: when the ponds are growing faster than usual, bet against lithium stocks. When they are growing more slowly, own them.

- **Stocks:** half SQM, half Albemarle, against the same amount of SPY. The test starts in February 2015, because Albemarle bought its lithium business in January 2015.
- **Signal at the end of month *t*:** pond growth measured to month *t* - 1, compared with its own median over all earlier months. The one-month wait leaves time for images to be published.
- **Trade:** buy or sell at the next month's first open and hold to the following month's first open.
- **Costs:** 0.10% each way on both sides whenever the position flips.

| Answer | Rule |
|---|---|
| **Yes** | The average monthly return after costs is above zero, beats at least 95% of the shifted versions, and is positive in both halves of the period |
| **No** | The 90% range lies entirely below 0.5% a month |
| **Can't tell** | Anything else |

**What it can detect.** Half SQM, half Albemarle against SPY moved by 10.6% in a typical month (standard deviation, 142 months). The test would only catch a real edge four times in five if it earned about 2.2% a month. Anything smaller will probably come out as "can't tell". This was measured from the stocks alone, without running the trade.

## Extra checks, all reported whatever they show

1. The lithium side alone (SQM south plus Albemarle), and the northern potassium ponds alone.
2. Wet cutoffs of 0.05 and 0.12 instead of 0.08.
3. A backwards test: does pond growth "predict" exports of 24 months **earlier**? It shouldn't do so better than the main test.
4. Yellow-green ponds only. A reporter described finished brine as yellow-green, but no company report read here confirms it, and NASA describes lighter blue as richer in lithium. So this is a side check only.
5. LIT, a lithium fund, in place of the two stocks.
6. The trade in the opposite direction is the exact mirror before costs, so it is not a separate finding.

## Known limits

- Area is not volume. Ponds can be deeper, shallower, or hold more or less lithium.
- Chile is one supplier. Australian mines and Chinese demand can move prices without any change in these ponds.
- Exports are not production. Companies can store lithium or ship it in other forms.

## Changes to this plan

Any change made after this point is listed here with its date and reason.
