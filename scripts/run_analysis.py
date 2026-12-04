"""Rank counties by the chance they can support another coffee shop.

Usage: python scripts/run_analysis.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from marketsize.model import benchmark_model, simulate_headroom, tornado  # noqa: E402
from marketsize.simulate import simulate  # noqa: E402

FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
MIN_POP = 20_000
MIN_PROB = 0.80
LABELS = {"cups_per_adult_week": "Cups per adult per week", "income_elasticity": "Income elasticity",
          "urban_lift": "Urban demand lift", "education_lift": "Education lift", "ticket_usd": "Average ticket",
          "coffee_shop_share": "Coffee shops' share of spend", "breakeven_revenue": "Break-even revenue"}


def main():
    raw = simulate()
    (ROOT / "data").mkdir(exist_ok=True)
    raw.drop(columns=["_true_capacity"]).to_csv(ROOT / "data" / "counties_simulated.csv", index=False)

    df, head, _ = simulate_headroom(raw)
    nb, bench = benchmark_model(raw)
    df["benchmark_shops"] = bench
    # Do the two methods agree on which counties are underserved?
    gap_top = (df.capacity_p50 - df.coffee_shops) / df.capacity_p50
    gap_bench = (df.benchmark_shops - df.coffee_shops) / df.benchmark_shops
    corr = float(gap_top.corr(gap_bench, method="spearman"))

    eligible = df[df.population >= MIN_POP]
    short = eligible[eligible.p_room_for_one >= MIN_PROB].sort_values(
        ["headroom_p10", "p_room_for_one"], ascending=False).head(15)
    true_room = (eligible._true_capacity - eligible.coffee_shops) >= 1
    base_rate = float(true_room.mean())
    precision = float(true_room[short.index].mean())
    # what a naive per-capita screen would pick instead
    naive = eligible.nsmallest(15, "shops_per_10k")
    naive_precision = float(true_room[naive.index].mean())

    cols = ["fips", "county", "state", "population", "median_hh_income", "coffee_shops",
            "capacity_p50", "headroom_p10", "headroom_p50", "headroom_p90", "p_room_for_one", "benchmark_shops"]
    short[cols].round(2).to_csv(ROOT / "reports" / "shortlist.csv", index=False)

    # Figure 1: existing vs supportable
    fig, ax = plt.subplots(figsize=(6.2, 4.6))
    ax.scatter(df.capacity_p50, df.coffee_shops, s=8, alpha=0.35, color="grey", label="All counties")
    ax.scatter(short.capacity_p50, short.coffee_shops, s=28, color="#d1495b", label="Shortlist")
    lim = [0.5, df.capacity_p50.max() * 1.2]
    ax.plot(lim, lim, color="black", lw=0.8, ls="--", label="Supply = supportable")
    ax.set_xscale("log"); ax.set_yscale("symlog", linthresh=1)
    ax.set_xlabel("Supportable shops (median of 5,000 draws)")
    ax.set_ylabel("Existing coffee shops")
    ax.set_title("Counties below the line are underserved")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "supply_vs_capacity.png"); plt.close(fig)

    # Figure 2: headroom distributions for the top 8
    top = short.head(8)
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    data = [head[i] for i in top.index]
    ax.boxplot(data, orientation="horizontal", whis=(5, 95), showfliers=False,
               tick_labels=[f"{r.county}, {r.state}" for r in top.itertuples()])
    ax.axvline(1, color="#d1495b", ls="--", lw=1, label="Room for one more")
    ax.invert_yaxis()
    ax.set_xlabel("Headroom (supportable minus existing shops), 5-95% whiskers")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "headroom_top8.png"); plt.close(fig)

    # Figure 3: tornado for the top county
    t, base = tornado(raw.loc[[short.index[0]]])
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.barh([LABELS[a] for a in t.assumption], t.high - t.low, left=t.low, color="#3b6ea5")
    ax.axvline(base, color="black", lw=0.8)
    ax.axvline(raw.loc[short.index[0], "coffee_shops"], color="#d1495b", ls="--", lw=1, label="Existing shops")
    ax.set_xlabel("Supportable shops (10th to 90th percentile of each input)")
    ax.set_title(f"What drives the estimate: {short.iloc[0].county}")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(FIG / "tornado.png"); plt.close(fig)

    summary = {"counties": len(df), "eligible": len(eligible), "shortlist_size": len(short),
               "benchmark_rank_corr": corr, "base_rate_true_room": base_rate, "shortlist_precision_vs_truth": precision,
               "naive_per_capita_precision": naive_precision,
               "top": short[cols].head(5).round(2).to_dict(orient="records"),
               "tornado_top_driver": t.iloc[-1].assumption}
    (ROOT / "reports" / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    md = ["# Results (simulated, fictitious counties)", "",
          f"{len(df)} counties; {len(eligible)} with population of {MIN_POP:,} or more.", "",
          f"## Shortlist: P(room for one more shop) of at least {MIN_PROB:.0%}, ranked by the pessimistic (10th percentile) headroom", "",
          short[cols].round(2).to_markdown(index=False), "",
          "## Checks", "",
          f"- The top-down model and a negative binomial benchmark of 'shops in similar counties' rank counties' supply gaps with a Spearman correlation of {corr:.2f}.",
          f"- {base_rate:.0%} of eligible counties truly have room for another shop (simulated truth).",
          f"- Against the simulated truth, {precision:.0%} of the shortlist really has room for another shop. "
          f"The 15 counties with the fewest shops per 10,000 people score {naive_precision:.0%}."]
    (ROOT / "reports" / "results.md").write_text("\n".join(md) + "\n")
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
