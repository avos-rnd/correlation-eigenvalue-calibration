# -*- coding: utf-8 -*-
"""The centering/scaling constants and the correction built on top of them.

These tests encode the two things about :mod:`corrcalib.neff` that are easy to
get wrong and impossible to notice afterwards: the *scale convention* (the
spectrum sums to ``p``, not to ``n``) and the *direction* of the correction
(the effective size exceeds the window, so the corrected threshold is lower).
A sign error in either produces plausible numbers and a wrong paper.
"""

from __future__ import annotations

import numpy as np
import pytest

from corrcalib import (C_PAPER, calibrate_c_from_quantile, effective_sample_size,
                       johnstone_threshold, mu_johnstone, mu_ma, neff_threshold,
                       sigma_johnstone, sigma_ma)
from corrcalib.neff import CANDIDATE_FORMS

CELLS = [(5, 100), (12, 200), (20, 200), (30, 400), (45, 400)]


@pytest.mark.parametrize('K,w', CELLS)
def test_scale_convention(K, w):
    """``mu_johnstone`` lives on the ``X'X / n`` scale, where the spectrum sums to p.

    Published tables often print the undivided form; mixing the two is a factor
    of ``n`` and would be caught here rather than in a figure.
    """
    expected = ((np.sqrt(w - 1) + np.sqrt(K)) ** 2) / w
    assert mu_johnstone(w, K) == pytest.approx(expected, rel=1e-12)


@pytest.mark.parametrize('K,w', CELLS)
def test_constants_are_positive_and_sigma_is_small(K, w):
    assert mu_johnstone(w, K) > 0 and sigma_johnstone(w, K) > 0
    assert sigma_johnstone(w, K) < mu_johnstone(w, K)


@pytest.mark.parametrize('K,w', CELLS)
def test_ma_refines_johnstone_without_moving_far(K, w):
    """Ma's half-integer refinement is a refinement, not a different object."""
    assert mu_ma(w, K) == pytest.approx(mu_johnstone(w, K), rel=0.05)
    assert sigma_ma(w, K) == pytest.approx(sigma_johnstone(w, K), rel=0.10)


def test_effective_sample_size_value():
    """The doctest value, pinned as a test so it cannot drift silently."""
    assert effective_sample_size(200, 20) == pytest.approx(235.81, abs=1e-9)
    assert effective_sample_size(200, 20, c=0.0) == 200.0


@pytest.mark.parametrize('K,w', CELLS)
def test_correction_inflates_the_sample_and_lowers_the_threshold(K, w, crit99):
    """The direction of the whole paper, in two assertions.

    Pinning the diagonal makes lambda_max behave like that of a *larger*
    covariance sample, so the effective size must exceed the window and the
    corrected threshold must sit *below* the unadjusted one. If this test ever
    fails, the sign of the correction has flipped and every level in the paper
    is wrong in the same direction.
    """
    assert effective_sample_size(w, K) > w
    assert neff_threshold(K, w, C_PAPER, crit99) < johnstone_threshold(w, K, crit99)


@pytest.mark.parametrize('K,w', CELLS)
@pytest.mark.parametrize('c', [1.0, 3.581, 8.0])
def test_calibrate_c_inverts_the_threshold(K, w, c, crit99):
    """Round trip: build a threshold at a known c, recover c from it."""
    q = neff_threshold(K, w, c, crit99)
    assert calibrate_c_from_quantile(q, K, w, crit99) == pytest.approx(c, abs=1e-6)


def test_calibrate_c_returns_nan_when_unbracketed(crit99):
    """A failed bracket must return nan, not raise and not return a wrong root.

    An earlier version of this project let a nan propagate into a false-positive
    rate, where it read as a level of exactly zero. The contract is documented;
    this test holds it.
    """
    assert np.isnan(calibrate_c_from_quantile(1e6, 20, 200, crit99))


def test_candidate_forms_are_callable_and_positive():
    """The model contest must not contain a form that returns a negative size."""
    for label, (n_free, fn) in CANDIDATE_FORMS.items():
        p = [1.0] * max(n_free, 1)
        n = fn(p, 20, 200)
        assert np.isfinite(n) and n > 0, f'{label} produced {n}'
        assert isinstance(n_free, int) and 0 <= n_free <= 2
    assert 'w(1 + c/K)' in CANDIDATE_FORMS
