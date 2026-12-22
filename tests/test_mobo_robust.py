"""The second batch: chosen without the strength model, and valid for either reading of T3."""
import numpy as np
import pandas as pd
import pytest

from pipeline import active_learning as al
from pipeline import mobo_robust as R
from pipeline import paths as P


@pytest.fixture(scope="module")
def space():
    return R.Space(n_pool=300)


@pytest.fixture(scope="module")
def batch():
    return pd.read_csv(R.BATCH)


def test_split_limit_holds_for_both_readings_of_t3(space, batch):
    p = R.chance(space.splits, batch[al.ELS].to_numpy(float) / 100)
    assert p.shape == (8, 2) and p.min() >= 0.895


def test_picks_are_spread_out(batch):
    x = batch[al.ELS].to_numpy(float)
    known = pd.read_csv(P.COMPARISON)[al.ELS].to_numpy(float)
    d = np.linalg.norm(x[:, None] - x[None], axis=2) + 1e9 * np.eye(len(x))
    assert d.min() >= R.MIN_GAP - 0.2
    assert np.linalg.norm(x[:, None] - known[None], axis=2).min() >= R.MIN_GAP - 0.2


def test_first_batch_leans_on_the_strength_model(space, batch):
    b1 = pd.read_csv(P.ROUNDS / "mobo_batch1_points.csv")
    alone = dict(zip(b1["id"], space.alone(b1[al.ELS].to_numpy(float) / 100)))
    assert [i for i, v in alone.items() if v > 0] == ["BO-1", "BO-6"]
    x = lambda t: t[al.ELS].to_numpy(float) / 100
    assert space.together(x(batch)) > space.together(x(b1))


def test_gap_is_kept_when_proposing(space):
    p = R.propose(space, batch=2, n_mc=4)
    x = p[al.ELS].to_numpy(float)
    assert np.linalg.norm(x[0] - x[1]) >= R.MIN_GAP - 0.2
