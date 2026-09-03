# -*- coding: utf-8 -*-
"""Closed-form centering and scaling of the largest eigenvalue.

These are the finite-sample constants that turn the Tracy--Widom limit into a
usable threshold.  Two variants are provided:

``mu_johnstone`` / ``sigma_johnstone``
    Johnstone (2001), as used throughout the applied literature.
``mu_ma`` / ``sigma_ma``
    Ma's (2012) half-integer refinement, which improves the rate of
    convergence from :math:`n^{-1/3}` to :math:`n^{-2/3}`.

Both are written for the **covariance** case: :math:`n` is the number of
observations that entered the (uncentered or mean-centered) cross-product matrix
and :math:`p` is the number of variables.  Applying them unchanged to a
*correlation* matrix is exactly the defect this project quantifies -- see
:mod:`corrcalib.neff`, which repairs it by substituting an effective sample
size for :math:`n` while leaving the formulas below untouched.

Scaling convention
------------------
The eigenvalues these constants describe are those of :math:`X^\\top X / n`
with columns of :math:`X` normalized to unit length, i.e. the spectrum sums to
:math:`p`.  Published tables sometimes use :math:`X^\\top X` without the
division; the conversion factor is documented where it is needed
(:func:`corrcalib.artifacts.load_saccenti_si`).

References
----------
Johnstone, I. M. (2001). On the distribution of the largest eigenvalue in
principal components analysis. *Annals of Statistics*, 29(2), 295--327.

Ma, Z. (2012). Accuracy of the Tracy--Widom limits for the extreme eigenvalues
in white Wishart matrices. *Bernoulli*, 18(1), 322--359.
"""

from __future__ import annotations

import numpy as np

__all__ = ["mu_johnstone", "sigma_johnstone", "mu_ma", "sigma_ma",
           "johnstone_threshold"]


def mu_johnstone(n, p):
    """Johnstone centering constant :math:`\\mu(n, p)`.

    .. math:: \\mu = \\frac{(\\sqrt{n-1} + \\sqrt{p})^2}{n}

    Parameters
    ----------
    n : float or array_like
        Effective number of observations.  Not required to be an integer:
        :mod:`corrcalib.neff` deliberately feeds a non-integer effective size
        here, which is the whole point of the correction.
    p : float or array_like
        Number of variables.

    Returns
    -------
    float or ndarray
        The centering constant, on the same scale as eigenvalues of
        :math:`X^\\top X / n`.
    """
    return ((np.sqrt(n - 1) + np.sqrt(p)) ** 2) / n


def sigma_johnstone(n, p):
    """Johnstone scaling constant :math:`\\sigma(n, p)`.

    .. math::

        \\sigma = \\frac{(\\sqrt{n-1} + \\sqrt{p})
                         \\left(\\frac{1}{\\sqrt{n-1}} +
                                \\frac{1}{\\sqrt{p}}\\right)^{1/3}}{n}

    Parameters
    ----------
    n : float or array_like
        Effective number of observations.
    p : float or array_like
        Number of variables.

    Returns
    -------
    float or ndarray
        The scaling constant.
    """
    return ((np.sqrt(n - 1) + np.sqrt(p))
            * (1 / np.sqrt(n - 1) + 1 / np.sqrt(p)) ** (1 / 3)) / n


def mu_ma(n, p):
    """Ma's (2012) refined centering: same formula with :math:`n-\\tfrac12`,
    :math:`p-\\tfrac12`.

    Parameters
    ----------
    n : float or array_like
        Effective number of observations.
    p : float or array_like
        Number of variables.

    Returns
    -------
    float or ndarray
        The centering constant.

    Notes
    -----
    Ma's refinement improves the *covariance* approximation but does not touch
    the correlation defect: in the grids of this project the two variants agree
    to within a few percent of the level, both being one to two orders of
    magnitude off nominal on correlation matrices.
    """
    a, b = n - 0.5, p - 0.5
    return ((np.sqrt(a) + np.sqrt(b)) ** 2) / n


def sigma_ma(n, p):
    """Ma's (2012) refined scaling constant.

    Parameters
    ----------
    n : float or array_like
        Effective number of observations.
    p : float or array_like
        Number of variables.

    Returns
    -------
    float or ndarray
        The scaling constant.
    """
    a, b = n - 0.5, p - 0.5
    return ((np.sqrt(a) + np.sqrt(b))
            * (1 / np.sqrt(a) + 1 / np.sqrt(b)) ** (1 / 3)) / n


def johnstone_threshold(n, p, crit):
    """Critical value :math:`\\mu + \\sigma \\, q` for the largest eigenvalue.

    Parameters
    ----------
    n : float
        Effective number of observations fed to the centering/scaling.
    p : float
        Number of variables.
    crit : float
        Tracy--Widom quantile at the desired level, e.g.
        ``tw.ppf(1 - alpha)``.

    Returns
    -------
    float
        The threshold on the eigenvalue scale.

    See Also
    --------
    corrcalib.neff.neff_threshold : the same expression with the corrected
        effective sample size substituted for ``n``.
    """
    return mu_johnstone(n, p) + sigma_johnstone(n, p) * crit
