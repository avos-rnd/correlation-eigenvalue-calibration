# -*- coding: utf-8 -*-
"""The law itself, checked against published values rather than against itself.

The package ships no dependency on an external Tracy--Widom implementation, so
these tests are the only thing standing between a silently wrong Painleve
integration and every threshold in the paper.
"""

from __future__ import annotations

import numpy as np
import pytest

from corrcalib import (tw1_moments, validate_against_chiani,
                       validate_against_johnstone)
from corrcalib.tracy_widom import CHIANI_GAMMA, JOHNSTONE_PERCENTILES


def test_cdf_is_a_distribution_function(tw):
    """Monotone, bounded by 0 and 1, and saturating at both ends."""
    x = np.linspace(-8.0, 6.0, 400)
    f = tw.cdf(x)
    assert np.all(np.diff(f) >= -1e-12), 'CDF is not monotone'
    assert f[0] < 1e-6 and f[-1] > 1.0 - 1e-6
    assert np.all((f >= 0.0) & (f <= 1.0))


@pytest.mark.parametrize('p', [0.005, 0.01, 0.05, 0.5, 0.9, 0.95, 0.99, 0.995])
def test_ppf_inverts_cdf(tw, p):
    """``cdf(ppf(p)) == p`` to interpolation accuracy, at the levels we use."""
    assert tw.cdf(tw.ppf(p)) == pytest.approx(p, abs=1e-6)


def test_matches_johnstone_percentiles(tw):
    """Anchor 1: the nine percentiles printed in Johnstone (2001)."""
    worst = validate_against_johnstone(tw, atol=0.01)
    assert worst < 0.01, f'worst deviation {worst} from the published table'
    assert len(JOHNSTONE_PERCENTILES) >= 9


def test_matches_chiani_gamma_approximation(tw):
    """Anchor 2: an independent published approximation of the same law.

    Two anchors rather than one because a single table cannot distinguish a
    correct integration from one that happens to reproduce nine numbers.
    """
    worst = validate_against_chiani(tw, atol=5e-3)
    assert worst < 5e-3
    assert set(CHIANI_GAMMA) == {'k', 'theta', 'alpha'}


def test_moments(tw):
    """Mean and standard deviation of F1, used by every moment-matching competitor."""
    m, s = tw1_moments(tw)
    assert m == pytest.approx(-1.2065, abs=2e-3)
    assert s == pytest.approx(1.2680, abs=2e-3)


def test_quantiles_are_ordered(tw):
    """A sanity check that catches a mis-built interpolator instantly."""
    q = [tw.ppf(p) for p in (0.005, 0.01, 0.05, 0.5, 0.95, 0.99, 0.995)]
    assert all(a < b for a, b in zip(q, q[1:]))
