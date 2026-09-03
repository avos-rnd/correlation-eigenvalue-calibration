# -*- coding: utf-8 -*-
"""The measured applicability boundary: autocorrelation inside the window.

The null of the calibration is *independent observations in time*.  Real
monitoring data rarely are.  This module generates windows whose columns are
stationary AR(1) processes with **no cross-correlation at all**, so the
synchronisation null is literally true and only the independence-in-time
assumption is violated.

What is measured, and what is not
---------------------------------
Measured: how fast the realized level departs from nominal as :math:`\\varphi`
grows, and whether the classical effective-sample-size heuristic repairs it.
Not claimed: a fix.  The honest finding is that the level inflates severely
(up to 0.92 at :math:`\\varphi = 0.5` in the larger cell) while the Bartlett-type
heuristic :math:`w_{\\mathrm{ess}} = w(1-\\varphi)/(1+\\varphi)` *over*-corrects
to zero alarms.  That heuristic was derived for the variance of a **mean**, not
for the spectral edge, so its failure here is expected rather than surprising --
it is included as a probe, not as a recommendation.  The recommendation is
prewhitening.
"""

from __future__ import annotations

import numpy as np

from .pipelines import DEFAULT_BATCH, lmax_rank

__all__ = ["simulate_ar1_lmax", "ess_bartlett"]


def simulate_ar1_lmax(K, w, phi, n, rng, fn=lmax_rank, batch=DEFAULT_BATCH):
    """Simulate :math:`\\lambda_{\\max}` for windows of independent AR(1) columns.

    Parameters
    ----------
    K, w : int
        Window geometry.
    phi : float
        AR(1) coefficient, :math:`|\\varphi| < 1`.  ``phi = 0`` reproduces the
        i.i.d. null exactly and serves as the control that must come out at the
        nominal level.
    n : int
        Number of windows.
    rng : numpy.random.Generator
        Source of randomness.
    fn : callable, default :func:`corrcalib.pipelines.lmax_rank`
        Statistic applied to a ``(batch, w, K)`` block.
    batch : int, default 1000
        Windows per block.

    Returns
    -------
    ndarray of shape (n,)
        Simulated values of the statistic.

    Notes
    -----
    The recursion is started from its stationary distribution
    (:math:`X_0 \\sim N(0,1)`, innovations scaled by
    :math:`\\sqrt{1-\\varphi^2}`), so every column has unit variance at every
    time point and the inflation cannot be blamed on a burn-in transient.

    Deliberately CPU-only: the generator is a sequential recursion, the volumes
    are small, and moving it to a GPU would buy nothing while adding a second
    random stream to audit.
    """
    out, done = [], 0
    a = np.sqrt(1.0 - phi * phi)
    while done < n:
        b = min(batch, n - done)
        e = rng.standard_normal((b, w, K))
        X = np.empty_like(e)
        X[:, 0, :] = e[:, 0, :]
        for t in range(1, w):
            X[:, t, :] = phi * X[:, t - 1, :] + a * e[:, t, :]
        out.append(fn(X))
        done += b
    return np.concatenate(out)


def ess_bartlett(w, phi):
    """Classical effective sample size :math:`w(1-\\varphi)/(1+\\varphi)`.

    Parameters
    ----------
    w : float
        Nominal window length.
    phi : float
        AR(1) coefficient.

    Returns
    -------
    float
        The heuristic effective length.

    Notes
    -----
    This is the Bartlett correction for the variance of a sample mean under
    AR(1).  It is included as a *probe*: substituting it for :math:`w` in the
    calibration is what a practitioner would try first, and the experiment
    shows it overshoots to zero false alarms.  Reporting that failure is the
    point -- an untested heuristic recommended in passing would be worse than
    no recommendation.
    """
    return w * (1.0 - phi) / (1.0 + phi)
