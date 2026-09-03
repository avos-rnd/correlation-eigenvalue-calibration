# -*- coding: utf-8 -*-
"""The four rungs of the mechanism ladder and the window generator.

Everything here runs on tiny geometries -- a few hundred windows -- because the
point is contracts, not levels. The levels are the notebook's job.
"""

from __future__ import annotations

import numpy as np
import pytest

from corrcalib import (LADDER, MARGINALS, draw_marginal, eig_rank, gen_factors,
                       lmax_pearson, lmax_rank, lmax_rank_midranks, simulate,
                       simulate_marginal)

K, W, B = 6, 60, 200


@pytest.fixture
def null_windows():
    return gen_factors(K, W, 0.0, 1, B, np.random.default_rng(7))


def test_gen_factors_shape_and_finiteness(null_windows):
    assert null_windows.shape == (B, W, K)
    assert np.all(np.isfinite(null_windows))


def test_gen_factors_is_deterministic_given_a_seed():
    a = gen_factors(K, W, 0.0, 1, 16, np.random.default_rng([1, 2, 3]))
    b = gen_factors(K, W, 0.0, 1, 16, np.random.default_rng([1, 2, 3]))
    assert np.array_equal(a, b)


def test_spectrum_sums_to_K(null_windows):
    """A correlation matrix has unit diagonal, so its trace is exactly K.

    This is the cheapest possible check that the rank pipeline really produces
    a *correlation* matrix and not something rescaled along the way.
    """
    ev = eig_rank(null_windows)
    assert ev.shape == (B, K)
    assert np.allclose(ev.sum(axis=1), K, atol=1e-9)


def test_eigenvalues_come_back_ascending(null_windows):
    ev = eig_rank(null_windows)
    assert np.all(np.diff(ev, axis=1) >= -1e-12)


def test_lmax_rank_is_the_last_eigenvalue(null_windows):
    assert np.allclose(lmax_rank(null_windows), eig_rank(null_windows)[:, -1])


@pytest.mark.parametrize('fn', [lmax_rank, lmax_rank_midranks, lmax_pearson])
def test_statistics_are_bounded_by_K(null_windows, fn):
    v = fn(null_windows)
    assert v.shape == (B,)
    assert np.all(v > 0) and np.all(v <= K + 1e-9)


def test_midranks_and_idiom_agree_without_ties(null_windows):
    """On continuous data the taught one-liner is exactly correct.

    That is the premise of the companion paper: the idiom is not wrong in
    general, it is wrong on ties. If this test fails the two pipelines differ
    for some reason unrelated to ties.
    """
    assert np.allclose(lmax_rank(null_windows), lmax_rank_midranks(null_windows), atol=1e-9)


def test_midranks_and_idiom_disagree_with_ties():
    """Coarsen the same data to two levels and the two pipelines separate.

    Direction only. The *size* of the gap is a property of the host's sort
    kernel -- about 2.7x on an AVX-512 x86 host and about 1.25x on ARM, at
    K = 20, w = 100 (companion repository, ``tie_map.csv``). A test that pinned
    a factor would pass on the machine it was written on and fail everywhere
    else, which is the companion paper's entire subject.
    """
    X = (gen_factors(20, 100, 0.0, 1, B, np.random.default_rng(11)) > 0).astype(float)
    idiom, mid = lmax_rank(X), lmax_rank_midranks(X)
    assert idiom.mean() > 1.10 * mid.mean(), 'ties did not inflate the idiom'


def test_ladder_has_four_rungs_in_order():
    assert list(LADDER) == ['cov_known', 'cov_pinned', 'corr_pearson', 'corr_rank']


def test_ladder_rungs_all_return_one_value_per_window(null_windows):
    for name, fn in LADDER.items():
        v = fn(null_windows)
        assert v.shape == (B,), f'{name} returned {v.shape}'
        assert np.all(np.isfinite(v)), f'{name} produced non-finite values'


def test_simulate_is_batch_neutral_under_the_null():
    """Documented contract: under the null, batch size only bounds memory.

    It is *not* neutral under the alternative, which the docstring states and
    the next test pins.
    """
    a = simulate(K, W, 64, np.random.default_rng(5), batch=64)
    b = simulate(K, W, 64, np.random.default_rng(5), batch=16)
    assert np.allclose(a, b)


def test_simulate_is_not_batch_neutral_under_the_alternative():
    a = simulate(K, W, 64, np.random.default_rng(5), rho=0.3, batch=64)
    b = simulate(K, W, 64, np.random.default_rng(5), rho=0.3, batch=16)
    assert not np.allclose(a, b), 'batching became stream-neutral; the docstring is now wrong'


def test_alternative_shifts_the_statistic_up():
    rng = np.random.default_rng(3)
    null = simulate(K, W, 300, np.random.default_rng(3))
    alt = simulate(K, W, 300, rng, rho=0.4)
    assert alt.mean() > null.mean()


@pytest.mark.parametrize('kind', MARGINALS)
def test_every_marginal_draws_finite_data_of_the_right_shape(kind):
    x = draw_marginal(kind, (32, W, K), np.random.default_rng(1))
    assert x.shape == (32, W, K)
    assert np.all(np.isfinite(x))


@pytest.mark.parametrize('pipe', ['spearman', 'pearson'])
def test_simulate_marginal_runs_both_pipelines(pipe):
    v = simulate_marginal(K, W, 64, np.random.default_rng(2), 'normal', pipe, batch=32)
    assert v.shape == (64,) and np.all(np.isfinite(v))
