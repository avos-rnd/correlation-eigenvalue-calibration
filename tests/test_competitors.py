# -*- coding: utf-8 -*-
"""The competing thresholds, including the closest prior art.

:func:`corrcalib.competitors.chi2_augmented_lmax` is the one that matters for
the paper's positioning, so its two defining properties get tests: it is on the
*Johnstone* scale (not the correlation scale), and it is **randomized** -- which
is precisely the property the paper claims as the demarcation.
"""

from __future__ import annotations

import numpy as np
import pytest

from corrcalib import (chi2_augmented_lmax, gen_factors, monte_carlo_threshold,
                       moment_equating, mu_johnstone, sigma_johnstone, tw1_moments)

K, W, B = 8, 120, 400


@pytest.fixture
def windows():
    return gen_factors(K, W, 0.0, 1, B, np.random.default_rng(23))


def test_monte_carlo_threshold_is_the_empirical_quantile():
    x = np.sort(np.arange(1000.0))
    assert monte_carlo_threshold(x, 0.01) == pytest.approx(np.quantile(x, 0.99), rel=1e-9)


def test_moment_equating_recovers_a_known_affine_map(tw):
    """Feed it an exact affine image of F1 and it must return that map."""
    m_tw, s_tw = tw1_moments(tw)
    rng = np.random.default_rng(0)
    z = rng.normal(m_tw, s_tw, size=200000)      # only the two moments matter here
    eta, xi = moment_equating(z, m_tw, s_tw)
    assert xi == pytest.approx(1.0, rel=0.02)
    assert eta == pytest.approx(0.0, abs=0.02)


def test_chi2_augmented_returns_one_value_per_window(windows):
    v = chi2_augmented_lmax(windows, np.random.default_rng(1))
    assert v.shape == (B,) and np.all(np.isfinite(v)) and np.all(v > 0)


def test_chi2_augmented_lives_on_the_johnstone_scale(windows):
    """It must be comparable with ``mu_johnstone(w-1, K)``, not with a correlation.

    A factor of ``w`` here would silently make the competitor look either
    perfect or absurd, and the paper's comparison would be meaningless.
    """
    v = chi2_augmented_lmax(windows, np.random.default_rng(1))
    mu = mu_johnstone(W - 1, K)
    sd = sigma_johnstone(W - 1, K)
    assert abs(v.mean() - mu) < 8.0 * sd, (
        f'mean {v.mean()} is nowhere near mu={mu} (sigma={sd}) -- wrong scale')


def test_chi2_augmented_is_reproducible_given_its_generator(windows):
    a = chi2_augmented_lmax(windows, np.random.default_rng(4))
    b = chi2_augmented_lmax(windows, np.random.default_rng(4))
    assert np.array_equal(a, b)


def test_chi2_augmented_is_randomized_across_generators(windows):
    """The demarcation of the paper, as an executable statement.

    Same data, different auxiliary draws, different statistic. If this ever
    starts passing trivially -- i.e. the two agree -- the augmentation has
    stopped being random and the paper's argument would need rewriting.
    """
    a = chi2_augmented_lmax(windows, np.random.default_rng(4))
    b = chi2_augmented_lmax(windows, np.random.default_rng(5))
    assert not np.allclose(a, b)
    # and the disagreement is material, not a last-bit effect
    assert np.median(np.abs(a - b)) > 1e-6 * np.median(a)
