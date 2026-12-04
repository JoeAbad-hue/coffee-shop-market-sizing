"""Simulated county data shaped like a join of two Census products:

* County Business Patterns (CBP): establishment counts for NAICS 722515,
  "Snack and Nonalcoholic Beverage Bars" (coffee shops)
* American Community Survey 5-year (ACS): population, income, education,
  age, commuting and urbanisation

The counties and their states are fictitious. Shop counts are generated
from a capacity model plus county-level over- or under-supply, so the
recorded true headroom can be used to score the ranking.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

PREFIX = ["Alder", "Bramble", "Cedar", "Dorset", "Elm", "Fallow", "Granite", "Harlan", "Iron", "Juniper",
          "Kettle", "Linden", "Marlow", "North", "Oak", "Pine", "Quarry", "Red", "Stone", "Thistle",
          "Upland", "Vale", "Willow", "Yarrow", "Ash", "Birch", "Copper", "Dunmore", "East", "Fox"]
SUFFIX = ["field", "ford", "wood", "brook", "ridge", "ton", "dale", "mont", "haven", "port", "view", "crest", ""]
STATES = ["ST-A", "ST-B", "ST-C", "ST-D", "ST-E", "ST-F", "ST-G", "ST-H", "ST-J", "ST-K"]


def county_names(n, rng):
    """Unique (county, state) pairs; the same county name can recur across states."""
    pairs = [(f"{p}{s} County", st) for p in PREFIX for s in SUFFIX for st in STATES]
    idx = rng.choice(len(pairs), n, replace=False)
    return [pairs[i] for i in sorted(idx)]


def true_capacity(df: pd.DataFrame) -> np.ndarray:
    """The 'real world' relationship the generator uses (unknown to the analyst)."""
    adults = df.population * df.share_adult
    cups = 1.05 * (df.median_hh_income / 65_000) ** 0.7 * (0.55 + 0.9 * df.share_urban) \
        * (1 + 1.2 * (df.share_bachelors - 0.3)) * (1 + 0.015 * (df.mean_commute_min - 25))
    spend = adults * cups * 52 * 5.10
    return spend * 0.42 / 470_000


def simulate(n: int = 900, seed: int = 2022) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    pop = np.round(np.exp(rng.normal(10.2, 1.25, n))).astype(int).clip(1_200, 2_600_000)
    urban = np.clip(0.15 + 0.16 * (np.log(pop) - 9) + rng.normal(0, 0.12, n), 0.02, 0.99)
    income = np.round(np.exp(rng.normal(np.log(58_000) + 0.18 * (urban - 0.5), 0.22, n)), -2)
    bach = np.clip(0.12 + 0.25 * urban + 0.35 * (np.log(income) - np.log(58_000)) + rng.normal(0, 0.05, n), 0.06, 0.70)
    names = county_names(n, rng)
    df = pd.DataFrame({
        "fips": [f"{90 + i // 100:02d}{i % 100 * 3 + 1:03d}" for i in range(n)],
        "county": [c for c, _ in names],
        "state": [st for _, st in names],
        "population": pop,                                   # ACS B01003_001E
        "share_adult": np.clip(rng.normal(0.78, 0.025, n), 0.70, 0.86).round(3),
        "median_hh_income": income,                          # ACS B19013_001E
        "share_bachelors": bach.round(3),                    # ACS S1501
        "share_urban": urban.round(3),
        "mean_commute_min": np.clip(rng.normal(24 + 4 * urban, 4.5, n), 12, 45).round(1),  # ACS S0801
    })
    cap = true_capacity(df)
    # Supply lags demand: some counties are saturated, others underserved.
    supply_ratio = np.exp(rng.normal(0.08, 0.25, n))
    df["coffee_shops"] = rng.poisson(cap * supply_ratio)    # CBP ESTAB, NAICS 722515
    df["_true_capacity"] = cap
    return df
