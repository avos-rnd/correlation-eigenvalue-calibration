# -*- coding: utf-8 -*-
"""The effective-sample-size correction :math:`n_{\\mathrm{eff}} = w(1 + c/K)`.

This module evaluates the paper's empirical correction to a Tracy--Widom
threshold for a *correlation* matrix. It avoids null simulations at each use;
the reported accuracy applies to measured configurations, not a universal law.

The claim in one paragraph
--------------------------
Standardizing each variable inside the window pins the matrix diagonal at
exactly 1. On the tested small geometries, applying Johnstone's covariance
formulas unchanged to correlations makes the test strongly conservative.
The correction evaluates those formulas at an *effective* sample size

.. math:: n_{\\mathrm{eff}} = w \\left(1 + \\frac{c}{K}\\right), \\qquad c = 3.581,

and brings the realized level closer to nominal. At :math:`\\alpha = 0.01`,
a paired comparison on nine evaluation configurations did not resolve a
difference from a Monte Carlo threshold with 5000 replicates; four geometries
overlapped the original fitting grid, with fresh draws. This is not a proof of
equivalence. Threshold evaluation took about 9 microseconds in the reported
NumPy reference implementation, excluding the observed statistic. A fixed
geometry also permits reuse of a simulated threshold.

Status of the constant
----------------------
An exact second-moment identity suggests the :math:`1/K` *form*, but the mapping
to an effective size is a heuristic and does not derive the value 3.581.
The value is **measured**. It was fitted once in an exploratory run on a 5 x 5 grid
:math:`K \\in \\{5, 10, 14, 20, 30\\}`, :math:`w \\in \\{50, 100, 200, 500, 1000\\}`
(Nelder--Mead on the mean squared log level error at :math:`\\alpha = 0.01`), and
then frozen. The paper reports uncertainty, sensitivity, drift with window
length, and transfer errors; its frozen value is not a universal constant.

Measured scope and boundaries
-----------------------------
For :math:`\\alpha \\in [0.005, 0.05]`, the wider tests support :math:`K \\ge 8`
and window lengths up to about 640 on the sampled grids. At :math:`\\alpha=10^{-4}`,
the evidence covers :math:`5 \\le K \\le 45` and :math:`100 \\le w \\le 400`.
These are measured configurations, not guarantees for every intervening size.
Continuous rank nulls assume independent identically distributed rows and
independent columns; Pearson results
concern Gaussian inputs, with skewed margins requiring a separate null check.
Use average ranks for ties and exclude constant columns; calibration of
arbitrary discrete margins is not established.

Serial dependence changes the null. Matched prewhitening restored calibration
in the tested AR(1) settings; an AR(1) filter did not calibrate tested MA(1) or
AR(2) inputs. Inspect residual dependence and account for observations lost in
filtering. See :mod:`corrcalib.ar1` and the manuscript's measured limits.
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

from .johnstone import mu_johnstone, sigma_johnstone

__all__ = ["C_PAPER", "effective_sample_size", "neff_threshold",
           "calibrate_c_from_quantile", "moment_equating", "CANDIDATE_FORMS"]

#: The frozen empirical constant of the paper. Fitted once in an exploratory
#: run on the grid ``K in {5, 10, 14, 20, 30}`` x ``w in {50, 100, 200, 500, 1000}``
#: (mean squared log level error at alpha = 0.01, Nelder--Mead) and frozen before
#: confirmatory experiments. Some later evaluation geometries overlap this grid;
#: the manuscript distinguishes fresh draws from entirely new configurations and
#: reports uncertainty and window-length drift.
C_PAPER = 3.581


def effective_sample_size(w, K, c: float = C_PAPER):
    """Effective sample size :math:`n_{\\mathrm{eff}} = w(1 + c/K)`.

    Parameters
    ----------
    w : float or array_like
        Window length -- the number of observations actually used.
    K : float or array_like
        Number of variables (columns of the window).
    c : float, default :data:`C_PAPER`
        The calibration constant.  Pass a different value only to reproduce a
        sensitivity analysis; the paper's numbers all use the default.

    Returns
    -------
    float or ndarray
        The effective sample size to substitute for :math:`n` in
        :func:`corrcalib.johnstone.mu_johnstone` and
        :func:`corrcalib.johnstone.sigma_johnstone`.

    Notes
    -----
    The result *exceeds* :math:`w`, which is the correct direction: pinning the
    diagonal makes the observed :math:`\\lambda_{\\max}` behave like that of a
    *larger* covariance sample, so the unadjusted threshold sits too high and
    the test is conservative.

    Examples
    --------
    >>> round(effective_sample_size(200, 20), 2)
    235.81
    """
    return w * (1.0 + c / K)


def neff_threshold(K, w, c, crit):
    """Corrected critical value for :math:`\\lambda_{\\max}` of a correlation matrix.

    This is the deliverable of the paper: the Johnstone expression evaluated at
    the effective sample size.

    Parameters
    ----------
    K : float
        Number of variables.
    w : float
        Window length.
    c : float
        Calibration constant, normally :data:`C_PAPER`.
    crit : float
        Tracy--Widom quantile at the desired level, ``tw.ppf(1 - alpha)``.

    Returns
    -------
    float
        Threshold on the scale where the spectrum sums to :math:`K`.

    Examples
    --------
    >>> tw = TracyWidom1()                                     # doctest: +SKIP
    >>> round(neff_threshold(20, 200, C_PAPER, tw.ppf(0.99)), 5)   # doctest: +SKIP
    1.77408

    The value is not decorative: the companion repository's failure map computes
    the same expression for the same cell and stores it, so
    ``data/TIES_X86_2/tie_map.csv`` carries ``1.77408`` at ``K = 20, w = 200``.
    An earlier version of this docstring claimed ``2.2189``, which no artifact
    supports; it was never executed because of the ``SKIP`` directive.
    """
    n = effective_sample_size(w, K, c)
    return mu_johnstone(n, K) + sigma_johnstone(n, K) * crit


def calibrate_c_from_quantile(q, K, w, crit):
    """Invert the threshold: which ``c`` reproduces an observed quantile?

    Used to measure the constant cell by cell, which is how the :math:`1/K`
    form was established (a *constant* :math:`\\hat c` across :math:`K` is
    equivalent to the correction scaling as :math:`1/K`).

    Parameters
    ----------
    q : float
        Empirical quantile of :math:`\\lambda_{\\max}` at level
        :math:`1 - \\alpha`, from simulation.
    K : float
        Number of variables.
    w : float
        Window length.
    crit : float
        Tracy--Widom quantile at the same level.

    Returns
    -------
    float
        The value of ``c`` for which :func:`neff_threshold` equals ``q``, or
        ``nan`` if the root is not bracketed on ``[-0.9 K, 60]``.

    Notes
    -----
    ``nan`` is returned rather than raised because a failed bracket is a
    legitimate outcome in exploratory cells; callers that depend on the value
    (e.g. the oracle branch of the method comparison) must assert finiteness
    themselves.  A silent ``nan`` propagating into a false-positive rate would
    read as a level of exactly 0 -- an earlier version of this project was
    poisoned exactly that way.
    """
    def f(cc):
        n = w * (1.0 + cc / K)
        return mu_johnstone(n, K) + sigma_johnstone(n, K) * crit - q

    lo, hi = -0.9 * K, 60.0
    return float(brentq(f, lo, hi, xtol=1e-10)) if f(lo) * f(hi) < 0 else np.nan


def moment_equating(x, tw_mean: float, tw_sd: float):
    """Moment matching of a simulated sample to the Tracy--Widom law.

    This is the competing family of methods (Saccenti et al. 2011; Turgeon
    et al. 2018) reproduced exactly as published: estimate a location
    :math:`\\eta` and a scale :math:`\\xi` such that the affine map
    :math:`(\\lambda - \\eta)/\\xi` has the mean and variance of :math:`F_1`.

    Parameters
    ----------
    x : array_like
        Simulated :math:`\\lambda_{\\max}` values under the null.
    tw_mean, tw_sd : float
        Mean and standard deviation of :math:`F_1`, from
        :func:`corrcalib.tracy_widom.tw1_moments`.

    Returns
    -------
    eta : float
        Location, :math:`\\bar x - \\xi \\, m_{TW}`.
    xi : float
        Scale, :math:`s_x / s_{TW}`.

    Notes
    -----
    Saccenti et al. (2011), equations (20)--(21), define exactly this map with
    :math:`10^4` replicates; the agreement is at the level of the *definition*,
    which is why the reconstruction of their method in the method comparison is
    faithful rather than approximate.

    The structural weakness this exposes is the paper's main comparative claim:
    matching two moments fixes where the *body* of the distribution sits, while
    a threshold uses the far tail, and after standardization the true law is
    not an exact affine copy of :math:`F_1`.  The residual therefore does not
    vanish as the replicate budget grows -- it plateaus.
    """
    m, s = float(np.mean(x)), float(np.std(x, ddof=1))
    xi = s / tw_sd
    return m - xi * tw_mean, xi


#: Candidate functional forms for the correction, used by the model contest.
#: Each entry maps a label to ``(n_free_parameters, callable(p, K, w) -> n)``.
#: The contest fits every form on the anchor sizes and scores it strictly
#: out-of-sample; ``w(1 + c/K)`` wins, and the two-parameter extension returns
#: a second parameter indistinguishable from zero on the full budget.
CANDIDATE_FORMS = {
    'w(1 + c/K)':            (1, lambda p, K, w: w * (1 + p[0] / K)),
    'w(1 + c/sqrt(K))':      (1, lambda p, K, w: w * (1 + p[0] / np.sqrt(K))),
    'w(1 + c/K^2)':          (1, lambda p, K, w: w * (1 + p[0] / K ** 2)),
    'w + c':                 (1, lambda p, K, w: w + p[0]),
    'w(1 + c/K + d*K/w)':    (2, lambda p, K, w: w * (1 + p[0] / K + p[1] * K / w)),
    'w(K+1)/(K-1) [derived]': (0, lambda p, K, w: w * (K + 1) / max(K - 1, 1e-9)),
}
