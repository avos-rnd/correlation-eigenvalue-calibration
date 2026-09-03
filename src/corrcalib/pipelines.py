# -*- coding: utf-8 -*-
"""Data generation and the two correlation pipelines under study.

Two pipelines
-------------
``spearman``
    Rank each column, then correlate.  Distribution-free across *continuous*
    margins, which is the reason the calibration constant is universal on that
    whole class.
``pearson``
    Autoscale each column (subtract mean, divide by norm), then correlate.
    This is what chemometrics calls autoscaling and what the competing
    literature (Saccenti et al. 2011; Forkman et al. 2019) analyzes.

Both return eigenvalues of :math:`R^\\top R` with columns of :math:`R`
normalized to unit length, so the spectrum sums to :math:`K`.

A warning about ranking
-----------------------
:func:`eig_rank` ranks with the ``argsort(argsort(x))`` idiom, which is exactly
correct on continuous data and silently catastrophic on tied data.  That is not
an oversight: this package deliberately keeps the historical pipeline so the
failure is reproducible, and the failure itself is the subject of the companion
repository.  For tied inputs use midranks (``scipy.stats.rankdata``); see
:func:`lmax_rank_midranks`.

The ladder
----------
:data:`LADDER` holds four statistics computed from *identical* data and
differing by exactly one processing step.  Walking it attributes the
miscalibration to a step rather than to a vague "correlation vs covariance":
about 95 % of the effect appears the moment the diagonal is pinned, before any
ranking happens.  ``cov_known`` is the control that *must* pass -- Johnstone's
centering is correct for it by construction, so its failure would indict the
code, not the method.
"""

from __future__ import annotations

import numpy as np
import scipy.stats as st

__all__ = ["eig_rank", "lmax_rank", "lmax_pearson", "lmax_rank_midranks",
           "gen_factors", "draw_marginal", "MARGINALS", "PIPELINE_FUNCTIONS",
           "simulate", "simulate_marginal", "LADDER", "lad_cov_known",
           "lad_cov_pinned", "lad_corr_pearson", "DEFAULT_BATCH"]

#: Default number of windows generated per inner loop.  Chosen so that the
#: intermediate array ``(batch, w, K)`` stays in cache-friendly territory for
#: the grids used here; it has no effect on results, only on speed.
DEFAULT_BATCH = 1000

#: Marginal laws used to test distribution-freeness.  The last two are
#: **tied** on purpose: they mark the boundary of the distribution-free lemma,
#: since ties break the uniformity of the induced permutation.
MARGINALS = ['normal', 't(5)', 'lognormal', 'uniform', 'discrete(8)', 'binary']


def eig_rank(X):
    """Full spectrum of the Spearman (rank) correlation matrix.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        ``B`` independent windows of ``w`` observations on ``K`` variables.

    Returns
    -------
    ndarray of shape (B, K)
        Eigenvalues in ascending order, summing to ``K`` per window.

    Notes
    -----
    Ranks are computed with the double-``argsort`` idiom.  On continuous data
    every column becomes a uniform random permutation of ``0..w-1`` and the
    construction is exact; on tied data the sort's tie-breaking order leaks the
    time index into every column identically, manufacturing a common factor.
    See the companion repository for the full analysis of that failure.

    The ``1e-300`` added to the norm guards the degenerate case of a constant
    column, which cannot occur under the continuous null but can occur when a
    caller feeds real data.
    """
    R = np.argsort(np.argsort(X, axis=1), axis=1).astype(np.float64)
    R -= R.mean(axis=1, keepdims=True)
    R /= (np.linalg.norm(R, axis=1, keepdims=True) + 1e-300)
    return np.linalg.eigvalsh(np.einsum('bwi,bwj->bij', R, R, optimize=True))


def lmax_rank(X):
    """Largest eigenvalue of the Spearman correlation matrix.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of raw observations.

    Returns
    -------
    ndarray of shape (B,)
        The largest eigenvalue per window.
    """
    return eig_rank(X)[:, -1]


def lmax_rank_midranks(X):
    """Largest eigenvalue using **midranks** -- the textbook Spearman.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of raw observations, possibly with ties.

    Returns
    -------
    ndarray of shape (B,)
        The largest eigenvalue per window.

    Notes
    -----
    Tied values receive the average of the positions they occupy, so no
    information about the order of occurrence -- and therefore no time index --
    enters the ranks.  This is what ``scipy.stats.spearmanr`` and R compute,
    and it holds the nominal level on tied data bitwise reproducibly across
    platforms.
    """
    R = st.rankdata(X, axis=1, method='average').astype(np.float64)
    R -= R.mean(axis=1, keepdims=True)
    R /= (np.linalg.norm(R, axis=1, keepdims=True) + 1e-300)
    return np.linalg.eigvalsh(np.einsum('bwi,bwj->bij', R, R, optimize=True))[:, -1]


def lmax_pearson(X):
    """Largest eigenvalue of the autoscaled (Pearson) correlation matrix.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows of raw observations.

    Returns
    -------
    ndarray of shape (B,)
        The largest eigenvalue per window.

    Notes
    -----
    Autoscaling *is* Pearson correlation: centering each column and dividing by
    its norm makes the Gram matrix the correlation matrix.  This is the object
    of Saccenti et al. (2011) and of chemometrics generally, so the transfer of
    the constant from ranks to Pearson is tested explicitly (it holds on
    Gaussian margins and degrades on skewed ones -- a documented boundary).
    """
    Xc = X - X.mean(axis=1, keepdims=True)
    Xc /= (np.linalg.norm(Xc, axis=1, keepdims=True) + 1e-300)
    return np.linalg.eigvalsh(np.einsum('bwi,bwj->bij', Xc, Xc, optimize=True))[:, -1]


#: Map from pipeline name to the statistic it computes.
PIPELINE_FUNCTIONS = {'spearman': lmax_rank, 'pearson': lmax_pearson}


def gen_factors(K, w, rho, m, B, rng):
    """Generate windows under the null or under an ``m``-factor alternative.

    Parameters
    ----------
    K : int
        Number of variables.
    w : int
        Window length.
    rho : float
        Loading strength.  ``rho <= 0`` gives pure independent noise (the
        null); otherwise each factor explains a fraction ``rho`` of the
        variance of the variables in its block.
    m : int
        Number of orthogonal factors; each loads its own contiguous block of
        roughly ``K/m`` variables.
    B : int
        Number of windows.
    rng : numpy.random.Generator
        Source of randomness.  Callers give every grid cell its own stream
        (``default_rng([SEED, K, w])``) so that changing the grid does not
        shift the other cells.
    Returns
    -------
    ndarray of shape (B, w, K)
        The generated windows.

    Notes
    -----
    The mixing is variance-preserving: :math:`\\sqrt{1-\\rho}\\,\\varepsilon +
    \\sqrt{\\rho}\\,fL^\\top`, so the alternative differs from the null in
    correlation structure only, not in scale.
    """
    e = rng.standard_normal((B, w, K))
    if rho <= 0 or m <= 0:
        return e
    f = rng.standard_normal((B, w, m))
    L = np.zeros((K, m))
    for j, ii in enumerate(np.array_split(np.arange(K), m)):
        L[ii, j] = 1.0
    return np.sqrt(1 - rho) * e + np.sqrt(rho) * (f @ L.T)


def draw_marginal(kind, shape, rng):
    """Draw independent columns with a prescribed marginal law.

    Parameters
    ----------
    kind : str
        One of :data:`MARGINALS`.
    shape : tuple of int
        Output shape, normally ``(B, w, K)``.
    rng : numpy.random.Generator
        Source of randomness.

    Returns
    -------
    ndarray
        Independent draws of the requested law.

    Raises
    ------
    ValueError
        If ``kind`` is not a known marginal.

    Notes
    -----
    Variances are deliberately not matched across laws: both pipelines are
    invariant to a monotone rescaling of a column, so only the *shape* of the
    law can matter.  That invariance is itself part of what the experiment
    tests.
    """
    if kind == 'normal':
        return rng.standard_normal(shape)
    if kind == 't(5)':
        return rng.standard_t(5, size=shape)
    if kind == 'lognormal':
        return np.exp(rng.standard_normal(shape))
    if kind == 'uniform':
        return rng.random(shape)
    if kind == 'discrete(8)':
        return rng.integers(0, 8, size=shape).astype(float)
    if kind == 'binary':
        return rng.integers(0, 2, size=shape).astype(float)
    raise ValueError(kind)


def simulate(K, w, n, rng, fn=lmax_rank, rho=0.0, m=1, batch=DEFAULT_BATCH):
    """Simulate ``n`` values of a spectral statistic under Gaussian data.

    Parameters
    ----------
    K, w : int
        Window geometry.
    n : int
        Number of windows to simulate.
    rng : numpy.random.Generator
        Source of randomness.
    fn : callable, default :func:`lmax_rank`
        Statistic applied to a ``(batch, w, K)`` block.  Pass
        :func:`eig_rank` to keep the whole spectrum.
    rho : float, default 0.0
        Factor strength; 0 is the null.
    m : int, default 1
        Number of factors under the alternative.
    batch : int, default :data:`DEFAULT_BATCH`
        Windows generated per block.

    Returns
    -------
    ndarray
        Concatenated statistic values, of shape ``(n,)`` or ``(n, K)``
        depending on ``fn``.

    Notes
    -----
    Under the null (``rho <= 0``) batching only bounds memory: the stream is
    consumed in the same order regardless of ``batch``.  Under the alternative it
    is **not** neutral -- :func:`gen_factors` draws the noise and then the factors
    once per block, so a different block size interleaves the two draws
    differently and yields a different (equally valid) sample.  Keep ``batch``
    fixed when comparing power numbers.
    """
    out, done = [], 0
    while done < n:
        b = min(batch, n - done)
        out.append(fn(gen_factors(K, w, rho, m, b, rng)))
        done += b
    return np.concatenate(out)


def simulate_marginal(K, w, n, rng, kind, pipe, batch=DEFAULT_BATCH):
    """Simulate the largest eigenvalue for a given marginal law and pipeline.

    Parameters
    ----------
    K, w : int
        Window geometry.
    n : int
        Number of windows.
    rng : numpy.random.Generator
        Source of randomness.
    kind : str
        Marginal law, one of :data:`MARGINALS`.
    pipe : {'spearman', 'pearson'}
        Which correlation pipeline to run.
    batch : int, default :data:`DEFAULT_BATCH`
        Windows generated per block.

    Returns
    -------
    ndarray of shape (n,)
        Simulated largest eigenvalues under independence.
    """
    fn, out, done = PIPELINE_FUNCTIONS[pipe], [], 0
    while done < n:
        b = min(batch, n - done)
        out.append(fn(draw_marginal(kind, (b, w, K), rng)))
        done += b
    return np.concatenate(out)


# --------------------------------------------------------------------------
# The mechanism ladder: four statistics, identical data, one step apart.
# --------------------------------------------------------------------------

def lad_cov_known(X):
    """Rung 1 -- plain sample covariance (the mandatory control).

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue of the mean-centered sample covariance matrix.

    Notes
    -----
    The divisor is ``w - 1``, the unbiased choice once the mean has been
    subtracted.  Using ``w`` here is a degrees-of-freedom error *inside the
    control*, and in an earlier version of this project it consumed 46 % of the
    control's residual, making an honest control look biased.
    """
    Xc = X - X.mean(axis=1, keepdims=True)
    M = np.einsum('bwi,bwj->bij', Xc, Xc, optimize=True) / (X.shape[1] - 1)
    return np.linalg.eigvalsh(M)[:, -1]


def lad_cov_pinned(X):
    """Rung 2 -- covariance with the diagonal pinned to 1.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue after overwriting the diagonal with ones.

    Notes
    -----
    This rung isolates the pinning itself from the rescaling of the
    off-diagonal entries.  It carries about 95 % of the total effect, which is
    the paper's mechanistic claim.
    """
    Xc = X - X.mean(axis=1, keepdims=True)
    M = np.einsum('bwi,bwj->bij', Xc, Xc, optimize=True) / (X.shape[1] - 1)
    i = np.arange(X.shape[2])
    M[:, i, i] = 1.0
    return np.linalg.eigvalsh(M)[:, -1]


def lad_corr_pearson(X):
    """Rung 3 -- full Pearson correlation matrix.

    Parameters
    ----------
    X : ndarray of shape (B, w, K)
        Windows.

    Returns
    -------
    ndarray of shape (B,)
        Largest eigenvalue of the autoscaled matrix.
    """
    Xc = X - X.mean(axis=1, keepdims=True)
    Xc /= (np.linalg.norm(Xc, axis=1, keepdims=True) + 1e-300)
    return np.linalg.eigvalsh(np.einsum('bwi,bwj->bij', Xc, Xc, optimize=True))[:, -1]


#: The four rungs in order.  Rung 4 (``corr_rank``) is :func:`lmax_rank`.
LADDER = {'cov_known': lad_cov_known, 'cov_pinned': lad_cov_pinned,
          'corr_pearson': lad_corr_pearson, 'corr_rank': lmax_rank}
