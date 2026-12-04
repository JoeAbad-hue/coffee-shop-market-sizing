import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from marketsize.model import Assumptions, capacity, simulate_headroom, tornado  # noqa: E402
from marketsize.simulate import simulate  # noqa: E402


@pytest.fixture(scope="module")
def counties():
    return simulate(n=200, seed=9)


def test_unique_county_state_pairs(counties):
    assert not counties.duplicated(["county", "state"]).any()
    assert counties.fips.is_unique


def test_capacity_scales_with_population(counties):
    p = Assumptions().draw(1, np.random.default_rng(0))
    row = counties.iloc[[0]].copy()
    double = row.assign(population=row.population * 2)
    assert capacity(double, p)[0, 0] == pytest.approx(2 * capacity(row, p)[0, 0])


def test_probabilities_and_quantiles_are_ordered(counties):
    out, head, _ = simulate_headroom(counties, n_draws=500)
    assert head.shape == (len(counties), 500)
    assert out.p_room_for_one.between(0, 1).all()
    assert (out.headroom_p10 <= out.headroom_p50).all() and (out.headroom_p50 <= out.headroom_p90).all()


def test_model_is_roughly_calibrated(counties):
    # the median supportable count should be in the same range as reality
    out, _, _ = simulate_headroom(counties, n_draws=500)
    ratio = out.capacity_p50.sum() / counties._true_capacity.sum()
    assert 0.8 < ratio < 1.25


def test_tornado_ranks_every_assumption(counties):
    t, base = tornado(counties.iloc[[0]], n=2000)
    assert len(t) == 7 and (t.swing >= 0).all() and base > 0
