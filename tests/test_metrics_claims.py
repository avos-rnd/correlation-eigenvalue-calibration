# -*- coding: utf-8 -*-
"""Metrics and the claim registry.

The registry is what turns the notebook into a regression test, so its verdict
logic deserves tests of its own: a registry that silently returns MATCH for an
unregistered claim, or that scales an indicator tolerance, would hide exactly
the class of defect it exists to catch.
"""

from __future__ import annotations

import numpy as np
import pytest

from corrcalib import ClaimRegistry, denoise, fpr, log_error, logerr_floor, wilson
from corrcalib.claims import (MATCH, MISMATCH, NO_POWER, REFERENCE, UNCHECKED,
                              UNIT_INDICATOR, UNIT_LOGERR)


# --------------------------------------------------------------- metrics ----

def test_fpr_counts_strictly_above_the_threshold():
    x = np.arange(100.0)          # already sorted, as the contract requires
    assert fpr(x, 89.0) == pytest.approx(0.10)
    assert fpr(x, -1.0) == pytest.approx(1.00)
    assert fpr(x, 1e9) == pytest.approx(0.00)


def test_fpr_on_a_nan_threshold_reads_as_zero():
    """Documented trap, pinned so nobody 'fixes' it into an exception silently.

    The docstring warns that a nan threshold yields 0.0, which reads as a
    spectacularly conservative method. Callers must assert finiteness; this
    test records the behavior they are guarding against.
    """
    assert fpr(np.arange(100.0), float('nan')) == 0.0


def test_wilson_interval_brackets_the_point_estimate():
    lo, hi = wilson(10, 1000)
    assert lo < 0.01 < hi
    assert 0.0 < lo and hi < 1.0


def test_wilson_handles_zero_events():
    lo, hi = wilson(0, 20000)
    assert lo == pytest.approx(0.0, abs=1e-12)
    assert 0.0 < hi < 1e-3


def test_log_error_is_zero_on_a_perfectly_calibrated_grid():
    assert log_error([0.01] * 9, 0.01) == pytest.approx(0.0, abs=1e-12)


def test_log_error_is_symmetric_in_direction():
    """Twice too many alarms and half as many must score identically."""
    assert log_error([0.02], 0.01) == pytest.approx(log_error([0.005], 0.01), rel=1e-12)


def test_log_error_takes_the_median_of_absolute_values_not_the_other_way():
    """The distinguishing case between the current metric and the retired one.

    A grid that is twice too high in half its cells and twice too low in the
    other half is badly calibrated; a median-first metric would score it 0.
    """
    grid = [0.02, 0.02, 0.005, 0.005, 0.01]
    assert log_error(grid, 0.01) > 0.5


def test_logerr_floor_shrinks_with_budget():
    assert logerr_floor(20000, 0.01) == pytest.approx(0.0475, abs=5e-4)
    assert logerr_floor(2000, 0.01) > logerr_floor(20000, 0.01)


def test_denoise_subtracts_in_quadrature_and_clamps_at_zero():
    assert denoise(0.5, 0.3) == pytest.approx(0.4, abs=1e-12)
    assert denoise(0.1, 0.3) == 0.0


# -------------------------------------------------------------- registry ----

def _registry(**kw):
    kw.setdefault('mode', 'PAPER')
    kw.setdefault('full_mode', 'PAPER')
    kw.setdefault('tol_scale', 1.0)
    kw.setdefault('alpha', 0.01)
    kw.setdefault('n_run', 20000)
    kw.setdefault('n_reference', 20000)
    return ClaimRegistry(**kw)


def test_match_and_mismatch():
    reg = _registry()
    reg.claim('X.1', 'test', 'a quantity', 1.0, 0.1)
    assert reg.check('X.1', 1.05, verbose=False) == MATCH
    reg.claim('X.2', 'test', 'a quantity', 1.0, 0.1)
    assert reg.check('X.2', 1.5, verbose=False) == MISMATCH


def test_tolerance_none_declines_a_verdict():
    """A claim with no recorded reference must report REFERENCE, never MATCH."""
    reg = _registry()
    reg.claim('X.3', 'test', 'no reference exists yet', float('nan'), None)
    assert reg.check('X.3', 123.0, verbose=False) == REFERENCE


def test_unchecked_claims_are_visible_in_the_summary():
    """A claim that was registered and never checked must not read as success."""
    reg = _registry()
    reg.claim('X.4', 'test', 'never checked', 1.0, 0.1)
    s = reg.summary()
    assert s[UNCHECKED] == 1
    assert not s['all_ok']


def test_indicator_tolerance_is_not_scaled_and_is_refused_outside_full_mode():
    """Indicators rest on grid resolution, so a reduced mode must refuse a verdict."""
    reg = _registry(mode='SMOKE', tol_scale=3.0, n_run=2000)
    reg.claim('X.5', 'test', 'an indicator', 1.0, 0.0, unit=UNIT_INDICATOR)
    assert reg.check('X.5', 1.0, verbose=False) == NO_POWER


def test_category_counts_add_up():
    """The breakdown is computed, not written down -- and it asserts internally."""
    reg = _registry()
    reg.claim('X.a', 'test', 'absolute', 1.0, 0.1)
    reg.claim('X.b', 'test', 'log-error', 0.1, 0.5, unit=UNIT_LOGERR)
    reg.claim('X.c', 'test', 'indicator', 1.0, 0.0, unit=UNIT_INDICATOR)
    reg.claim('X.d', 'test', 'reference only', float('nan'), None)
    cat = reg.category_counts()
    assert sum(cat.values()) == 4
    assert cat['absolute tolerance'] == 1
    assert cat['reference only (no recorded value)'] == 1


def test_scorecard_rows_expose_every_registered_claim():
    reg = _registry()
    reg.claim('X.6', 'test', 'a quantity', 1.0, 0.1)
    reg.check('X.6', 1.0, verbose=False)
    rows = reg.scorecard_rows()
    assert len(rows) == 1
    assert set(rows[0]) >= {'id', 'fact', 'what', 'recorded', 'obtained', 'status'}


def test_logerr_unit_uses_the_declared_alpha():
    """A floor computed at one level must not be applied to a claim at another."""
    reg = _registry()
    reg.claim('X.7', 'test', 'a log-error at 0.05', 0.10, 0.05,
              unit=UNIT_LOGERR, alpha=0.05)
    assert reg.claims['X.7']['alpha'] == 0.05


def test_fpr_is_wrong_on_unsorted_input():
    """Pin the precondition whose violation corrupted a shipped column.

    ``fpr`` is a binary search and documents that sorting is the caller's job.
    Given an unsorted array it does not raise -- it returns a number, and that
    number is wrong.  This test exists so that the contract cannot be quietly
    relaxed: if someone makes ``fpr`` sort internally, the assertion below
    fails and the change has to be argued for rather than slipped in.
    """
    rng = np.random.default_rng(0)
    lm = rng.normal(size=2000)
    thr = 1.0
    truth = float((lm > thr).mean())
    assert fpr(np.sort(lm), thr) == pytest.approx(truth)
    assert fpr(lm, thr) != pytest.approx(truth), (
        'fpr on an unsorted array happened to agree with the truth; pick a '
        'seed where it does not, or the contract is no longer being tested')
