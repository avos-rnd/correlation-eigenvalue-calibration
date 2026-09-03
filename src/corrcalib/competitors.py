# -*- coding: utf-8 -*-
"""The three standard alternatives to a closed-form threshold.

Every existing way to obtain an honest threshold for :math:`\\lambda_{\\max}` of
a correlation matrix pays with simulation.  This module implements the three
that the paper compares against, each as published:

Direct Monte Carlo
    Simulate ``B`` null windows, take the empirical quantile.  Under the null
    of this paper this is *identical* to Horn's parallel analysis, the
    psychometric gold standard since 1965 -- worth stating explicitly, since
    the two literatures rarely cite each other.
Moment matching (Saccenti et al. 2011; Turgeon et al. 2018)
    Estimate location and scale once, then read the Tracy--Widom quantile.
    Packaged as lookup tables it costs nothing per application, which is its
    selling point; its accuracy plateaus, which is its weakness.
Parametric bootstrap (Forkman et al. 2019)
    Resample from a fitted Gaussian model.  Under the null on Gaussian data
    this coincides with direct Monte Carlo through the Pearson pipeline; away
    from Gaussianity it is misspecified, and the price of that misspecification
    is what the experiment measures.
:math:`\\chi^2` augmentation (Johnstone 2001, remark; Marino & Li 2017)
    Do not move the threshold -- move the matrix.  Multiply each standardized
    column by an independent :math:`\\chi_{n-1}` length, which turns the
    unit-sphere columns back into a Gaussian matrix, so the unmodified
    Johnstone constants apply again by construction.  This is the closest
    functional precedent to the correction of this paper, and the only prior
    remedy that targets the *level* rather than a component count.  It costs
    no simulation -- and no fitting either -- but it makes the test
    **randomized**: the verdict depends on ``K`` auxiliary draws that are not
    in the data.

References
----------
Forkman, J., Josse, J., Piepho, H.-P. (2019). Hypothesis tests for principal
component analysis when variables are standardized. *JABES*, 24(2), 289--308.

Saccenti, E., Smilde, A., Westerhuis, J., Hendriks, M. (2011). Tracy--Widom
statistic for the largest eigenvalue of autoscaled real matrices.
*Journal of Chemometrics*, 25(12), 644--652.

Horn, J. L. (1965). A rationale and test for the number of factors in factor
analysis. *Psychometrika*, 30(2), 179--185.

Marino, M., Li, Y. (2017). Factor analysis of correlation matrices when the
number of random variables exceeds the sample size. *Statistical Theory and
Related Fields*, 1(2), 246--256.
"""

from __future__ import annotations

import numpy as np

from .neff import moment_equating
from .pipelines import simulate_marginal

__all__ = ["forkman_threshold", "monte_carlo_threshold", "fit_saccenti_table",
           "chi2_augmented_lmax"]


def forkman_threshold(K, w, B, alpha, rng, simulate_fn=None):
    """Parametric-bootstrap threshold of Forkman, Josse & Piepho (2019).

    Under the null of complete independence their procedure for the first
    component is: draw ``B`` Gaussian matrices of shape ``(w, K)``, standardize,
    take :math:`\\lambda_1`, and report the empirical :math:`1-\\alpha`
    quantile.

    Parameters
    ----------
    K, w : int
        Window geometry.
    B : int
        Bootstrap replicates.
    alpha : float
        Nominal level.
    rng : numpy.random.Generator
        Source of randomness.
    simulate_fn : callable, optional
        Simulator with the signature of
        :func:`corrcalib.pipelines.simulate_marginal`.  Defaults to the CPU
        implementation; pass the active backend's simulator so that this
        competitor runs on the same device as everything it is compared with.

    Returns
    -------
    float
        The threshold.

    Notes
    -----
    The bootstrap is **parametric**: it always generates Gaussian data,
    whatever the observed margins are.  On Gaussian data it therefore *is*
    direct Monte Carlo through the Pearson pipeline -- comparing the two would
    be comparing a procedure with itself under different seeds, which is why
    the experiment reports the non-Gaussian case instead.
    """
    sim = simulate_fn or simulate_marginal
    return float(np.quantile(sim(K, w, B, rng, 'normal', 'pearson'), 1 - alpha))


def monte_carlo_threshold(sample, alpha):
    """Empirical quantile threshold -- direct Monte Carlo / parallel analysis.

    Parameters
    ----------
    sample : array_like
        Simulated null values of :math:`\\lambda_{\\max}`.
    alpha : float
        Nominal level.

    Returns
    -------
    float
        The :math:`1-\\alpha` empirical quantile.

    Notes
    -----
    Accuracy improves with the replicate budget as :math:`B^{-1/2}` in the
    quantile's standard error, so this method converges -- unlike moment
    matching.  The comparison in the paper is whether it converges *fast
    enough to be worth its cost*: at :math:`\\alpha \\le 0.01` it has not caught
    the closed-form formula even at :math:`B = 5000`.
    """
    return float(np.quantile(np.asarray(sample, dtype=float), 1 - alpha))


def fit_saccenti_table(cells, samples, tw_mean, tw_sd):
    """Reconstruct the Saccenti lookup-table method from simulated anchors.

    Their published tables are moment-matched constants :math:`(\\eta, \\xi)`
    tabulated over :math:`(n, p)`.  This function reproduces the *method*:
    match moments on the anchor cells, then interpolate :math:`\\log(\\eta - 1)`
    and :math:`\\log \\xi` linearly in :math:`(\\log K, \\log w)`.

    Parameters
    ----------
    cells : sequence of (int, int)
        Anchor cells as ``(K, w)`` pairs.
    samples : sequence of array_like
        Simulated null :math:`\\lambda_{\\max}` values, one array per cell, in
        the same order as ``cells``.
    tw_mean, tw_sd : float
        Moments of :math:`F_1`.

    Returns
    -------
    callable
        ``table(K, w) -> (eta, xi)``, the interpolated constants.

    Notes
    -----
    This is a reconstruction of their *approach* from its description, not a
    copy of their numbers, and it is labelled as such wherever it appears.
    The paper additionally validates against their **genuine** published
    tables, extracted from the supplementary material -- see
    :func:`corrcalib.artifacts.load_saccenti_si`.  Keeping the two clearly
    separate matters: a reconstruction can be blamed on the reconstructor, the
    published tables cannot.
    """
    X = np.column_stack([np.ones(len(cells)),
                         np.log([K for K, _ in cells]),
                         np.log([w for _, w in cells])])
    eta, xi = zip(*[moment_equating(s, tw_mean, tw_sd) for s in samples])
    b_eta, *_ = np.linalg.lstsq(X, np.log(np.array(eta) - 1.0), rcond=None)
    b_xi, *_ = np.linalg.lstsq(X, np.log(np.array(xi)), rcond=None)

    def table(K, w):
        v = np.array([1.0, np.log(K), np.log(w)])
        return 1.0 + float(np.exp(v @ b_eta)), float(np.exp(v @ b_xi))

    return table


def chi2_augmented_lmax(X, rng):
    """:math:`\\lambda_{\\max}` of the :math:`\\chi^2`-augmented pseudo-covariance matrix.

    The correlation correction of Marino & Li (2017, \u00a72.3), which credits the
    device to a remark in Johnstone (2001).  Under the null of complete
    independence the standardized columns of a window lie on the unit sphere
    :math:`S^{w-1}`; multiplying column :math:`j` by an independent length
    :math:`\\psi_j \\sim \\chi_{w-1}` restores a Gaussian matrix, so the Gram
    matrix :math:`\\tilde X^{T} \\tilde X` is approximately Wishart with
    :math:`w - 1` degrees of freedom and the *unmodified* Johnstone centering and
    scaling apply -- with :math:`n = w - 1`, which is the convention their own
    worked example uses (:math:`\\mu = (\\sqrt{p-1} + \\sqrt{n})^2 = 189.89` at
    :math:`p = 59`, :math:`n = 38`).

    This is the competitor to beat, and the one this package implements last,
    because it is the only prior remedy aimed at the level rather than at a
    component count.  Note what it is not: it is not a threshold.  It leaves
    the threshold alone and randomizes the statistic, so two evaluations on the
    same window disagree.  That is the demarcation the paper argues, and this
    function exists so the argument can be measured rather than asserted.

    Parameters
    ----------
    X : ndarray, shape (B, w, K)
        Batch of windows.  Columns are standardized internally, exactly as the
        rank/Pearson pipelines of :mod:`corrcalib.pipelines` do, so that the
        input contract is identical across the comparison.
    rng : numpy.random.Generator
        Source of the auxiliary lengths.  Pass an explicitly seeded generator:
        the auxiliary draws are part of the statistic, so a run is reproducible
        only if they are.

    Returns
    -------
    ndarray, shape (B,)
        Largest eigenvalue of :math:`\\tilde X^{T} \\tilde X / (w-1)` for each
        window.  The division puts the result on the same scale as
        :func:`corrcalib.johnstone.mu_johnstone`, so the threshold to use is
        ``mu_johnstone(w - 1, K) + sigma_johnstone(w - 1, K) * crit`` with the
        *unchanged* constants -- that is the whole point of the augmentation.
        Never compare it against :func:`corrcalib.neff.neff_threshold`: the
        corrected threshold belongs to the unaugmented correlation matrix, and
        mixing the two silently compares a repair with the wrong control.

        Note also which branch of Johnstone's constants applies.  Marino & Li
        state them for both orderings and their headline application is
        :math:`p > n`; :func:`corrcalib.johnstone.mu_johnstone` implements the
        :math:`n \\ge p` branch only, which is the branch every cell of this
        paper's grid falls in (:math:`w - 1 \\ge 99 > K`).  Outside that
        regime the constants must be swapped before this function's output
        means anything.

    Notes
    -----
    Two properties worth keeping in mind when reading a result from this
    function.  The augmentation is exact only under :math:`H_0`; under the
    alternative the auxiliary lengths add variance to a statistic that is
    already inflated by signal, so a power comparison is not a formality.  And
    the level it delivers has been published only near :math:`\\alpha = 0.05`
    (Marino & Li report 0.02--0.03 realized against a first-stage nominal
    0.025, over 1500 replicates at four :math:`(p, n)` configurations); its
    behavior at :math:`\\alpha = 0.005` is unmeasured, which is the gap this
    function is meant to close.

    Examples
    --------
    >>> import numpy as np
    >>> from corrcalib.johnstone import mu_johnstone, sigma_johnstone
    >>> rng = np.random.default_rng(0)
    >>> X = rng.standard_normal((4, 200, 20))
    >>> lam = chi2_augmented_lmax(X, rng)                       # doctest: +SKIP
    >>> thr = (mu_johnstone(199, 20)
    ...        + sigma_johnstone(199, 20) * 2.0234)             # doctest: +SKIP
    """
    B, w, K = X.shape
    Z = X - X.mean(axis=1, keepdims=True)
    Z = Z / (Z.std(axis=1, ddof=1, keepdims=True) + 1e-300)
    # columns now sit on a sphere of radius sqrt(w - 1); normalize to the unit
    # sphere so that the chi length is the only thing setting the scale
    Z = Z / np.sqrt(w - 1.0)
    psi = np.sqrt(rng.chisquare(df=w - 1, size=(B, 1, K)))
    Xt = np.ascontiguousarray(Z * psi)
    gram = np.einsum('bwi,bwj->bij', Xt, Xt, optimize=True)
    return np.linalg.eigvalsh(gram)[:, -1] / (w - 1.0)
