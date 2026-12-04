"""Top-down Monte Carlo sizing and a benchmark regression cross-check."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm


@dataclass
class Assumptions:
    """Each entry is a distribution the analyst would defend in a review."""
    cups_per_adult_week: tuple = (1.0, 0.18)    # lognormal: median, sigma
    income_elasticity: tuple = (0.65, 0.12)     # normal
    urban_lift: tuple = (0.9, 0.15)             # normal: extra demand from fully urban vs rural
    education_lift: tuple = (1.0, 0.3)          # normal
    ticket_usd: tuple = (5.25, 0.35)            # normal
    coffee_shop_share: tuple = (40, 55)         # beta(a, b): share of away-from-home coffee
    breakeven_revenue: tuple = (380_000, 460_000, 620_000)  # triangular

    def draw(self, n, rng) -> dict[str, np.ndarray]:
        return {
            "cups_per_adult_week": np.exp(rng.normal(np.log(self.cups_per_adult_week[0]), self.cups_per_adult_week[1], n)),
            "income_elasticity": rng.normal(*self.income_elasticity, n),
            "urban_lift": rng.normal(*self.urban_lift, n),
            "education_lift": rng.normal(*self.education_lift, n),
            "ticket_usd": rng.normal(*self.ticket_usd, n),
            "coffee_shop_share": rng.beta(*self.coffee_shop_share, n),
            "breakeven_revenue": rng.triangular(*self.breakeven_revenue, n),
        }


def capacity(df: pd.DataFrame, p: dict[str, np.ndarray]) -> np.ndarray:
    """Shops supportable per county (rows) for each draw (columns)."""
    adults = (df.population * df.share_adult).values[:, None]
    inc = (df.median_hh_income.values / 65_000)[:, None]
    urb = df.share_urban.values[:, None]
    edu = (df.share_bachelors.values - 0.3)[:, None]
    com = (1 + 0.015 * (df.mean_commute_min.values - 25))[:, None]
    cups = p["cups_per_adult_week"] * inc ** p["income_elasticity"] * (0.55 + p["urban_lift"] * urb) \
        * (1 + p["education_lift"] * edu) * com
    spend = adults * cups * 52 * p["ticket_usd"]
    return spend * p["coffee_shop_share"] / p["breakeven_revenue"]


def simulate_headroom(df: pd.DataFrame, n_draws: int = 5_000, seed: int = 0, assumptions: Assumptions | None = None):
    rng = np.random.default_rng(seed)
    a = assumptions or Assumptions()
    p = a.draw(n_draws, rng)
    cap = capacity(df, p)
    head = cap - df.coffee_shops.values[:, None]
    out = df.copy()
    out["capacity_p50"] = np.median(cap, axis=1)
    out["headroom_p10"] = np.percentile(head, 10, axis=1)
    out["headroom_p50"] = np.median(head, axis=1)
    out["headroom_p90"] = np.percentile(head, 90, axis=1)
    out["p_room_for_one"] = (head >= 1).mean(axis=1)
    out["shops_per_10k"] = df.coffee_shops / df.population * 10_000
    return out, head, p


def benchmark_model(df: pd.DataFrame):
    """Negative binomial regression of shop counts on demographics.

    It answers a different question: how many shops do similar counties have?
    Agreement with the top-down model is a useful sanity check.
    """
    X = pd.DataFrame({
        "log_pop": np.log(df.population), "log_income": np.log(df.median_hh_income),
        "share_urban": df.share_urban, "share_bachelors": df.share_bachelors,
        "commute": df.mean_commute_min,
    })
    X = sm.add_constant(X)
    m = sm.GLM(df.coffee_shops, X, family=sm.families.NegativeBinomial(alpha=0.08)).fit()
    return m, m.predict(X)


def tornado(df_row: pd.DataFrame, a: Assumptions | None = None, n: int = 20_000, seed: int = 1) -> pd.DataFrame:
    """Range of capacity when each assumption moves from its 10th to 90th
    percentile while the others are held at their medians."""
    a = a or Assumptions()
    rng = np.random.default_rng(seed)
    draws = a.draw(n, rng)
    med = {k: np.array([np.median(v)]) for k, v in draws.items()}
    rows = []
    for k, v in draws.items():
        lo, hi = np.percentile(v, [10, 90])
        c_lo = capacity(df_row, {**med, k: np.array([lo])})[0, 0]
        c_hi = capacity(df_row, {**med, k: np.array([hi])})[0, 0]
        rows.append({"assumption": k, "low": min(c_lo, c_hi), "high": max(c_lo, c_hi)})
    base = capacity(df_row, med)[0, 0]
    t = pd.DataFrame(rows)
    t["swing"] = t.high - t.low
    return t.sort_values("swing"), base
