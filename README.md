# Which counties have room for another coffee shop?

A market-sizing model that gives a probability instead of a single number. It estimates how many coffee shops each county's demand can support, compares that with the shops already there, and uses Monte Carlo simulation to say how confident we can be that another shop would be viable.

> **About the data.** `src/marketsize/simulate.py` generates the data. It mimics a join of Census County Business Patterns (establishment counts for NAICS 722515, snack and nonalcoholic beverage bars) with American Community Survey 5-year demographics. **The counties and states are fictitious.** Shop counts come from a hidden capacity model plus random over- and under-supply, so the shortlist can be scored against the truth. The column comments in the simulator name the real Census table each field would come from.

## Headline results

- **All 15 shortlisted counties** truly have room for another shop. Across all counties with at least 20,000 people, only 31% do.
- The shortlist is ranked by the **pessimistic (10th percentile) headroom**, not the median. That keeps counties that only look good under optimistic assumptions off the top. For example, Juniperbrook has a large median headroom (20 shops), but its range reaches below zero, so it ranks fifth.
- **Demand per adult is the assumption to research first.** For the top county, moving cups per adult per week across its 10th to 90th percentile changes supportable shops by about 20. Every other input moves it by less.

![Headroom distributions](reports/figures/headroom_top8.png)

![Tornado](reports/figures/tornado.png)

The full shortlist is in [`reports/shortlist.csv`](reports/shortlist.csv) and [`reports/results.md`](reports/results.md).

## Model

For each county and each of 5,000 draws of the assumptions:

```
adults           = population × share 18+
cups per week    = base rate × (income / 65k)^elasticity × (0.55 + urban lift × urban share)
                   × (1 + education lift × (bachelor's share − 0.30)) × commute factor
annual spend     = adults × cups per week × 52 × average ticket
supportable      = annual spend × coffee shops' share of spend ÷ break-even revenue per shop
headroom         = supportable − existing shops
```

| Assumption | Distribution | Why |
|---|---|---|
| Cups per adult per week | Lognormal, median 1.0 | Survey-style consumption rates vary widely |
| Income elasticity | Normal(0.65, 0.12) | Away-from-home coffee is a normal good |
| Urban demand lift | Normal(0.9, 0.15) | Foot traffic and density |
| Average ticket | Normal($5.25, $0.35) | |
| Coffee shops' share of spend | Beta(40, 55), mean 42% | The rest goes to quick-service restaurants, convenience stores and drive-thrus |
| Break-even revenue | Triangular($380k, $460k, $620k) | Rent and labour vary by market |

**Cross-check.** A negative binomial regression of shop counts on the same demographics ("how many shops do similar counties have?") ranks the supply gaps almost identically (Spearman 0.997). That's reassuring but expected, since both methods draw on the same demographics. The tornado chart shows where field research would narrow the range most.

## Run it

```bash
pip install -r requirements.txt
python scripts/run_analysis.py   # 900 counties × 5,000 draws, a few seconds
python -m pytest -q
```

## Layout

```
src/marketsize/simulate.py   fictitious CBP + ACS county table with hidden true capacity
src/marketsize/model.py      assumptions, vectorised Monte Carlo, NB benchmark, tornado
scripts/run_analysis.py      shortlist, figures, checks against truth
```
