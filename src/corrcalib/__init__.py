# -*- coding: utf-8 -*-
"""corrcalib -- simulation-free calibration of the largest eigenvalue of a
sample correlation matrix.

The Tracy--Widom threshold of Johnstone (2001) is exact for sample
*covariance* matrices.  Applied unchanged to *correlation* matrices -- the
object that monitoring, chemometrics and psychometrics actually use -- its
realized level falls one to two orders of magnitude below nominal.  This
package implements the one-line repair,

.. math:: n_{\\mathrm{eff}} = w\\left(1 + \\frac{c}{K}\\right), \\quad c = 3.581,

together with everything needed to check it: the Tracy--Widom law with two
independent validation anchors, both correlation pipelines, the competing
methods it is measured against, the metrics, the measured applicability
boundaries, and the claim registry that turns the reproduction notebook into a
regression test.

Quick start
-----------
>>> from corrcalib import TracyWidom1, neff_threshold, C_PAPER
>>> tw = TracyWidom1()                                        # doctest: +SKIP
>>> neff_threshold(K=20, w=200, c=C_PAPER, crit=tw.ppf(0.99)) # doctest: +SKIP
2.218...

Module map
----------
:mod:`corrcalib.tracy_widom`
    The law :math:`F_1` and its validation against Johnstone's percentiles and
    Chiani's gamma approximation.
:mod:`corrcalib.johnstone`
    Closed-form centering and scaling constants (Johnstone; Ma).
:mod:`corrcalib.neff`
    The correction itself, its inverse calibration, and the candidate forms.
:mod:`corrcalib.pipelines`
    Data generation, the Spearman and Pearson pipelines, and the mechanism
    ladder with its mandatory control.
:mod:`corrcalib.metrics`
    Realized level, Wilson intervals, the canonical log-error and its noise
    floor.
:mod:`corrcalib.competitors`
    Monte Carlo / parallel analysis, moment matching, Forkman's parametric
    bootstrap.
:mod:`corrcalib.ar1`
    The measured autocorrelation boundary.
:mod:`corrcalib.claims`
    Registry of recorded values with derived tolerances.
:mod:`corrcalib.backends`
    Optional float64 CUDA backend, with two mandatory validations.
:mod:`corrcalib.artifacts`
    Loaders for the saved run artifacts, normalizing the legacy schema.

Scope and honesty notes
-----------------------
The constant 3.581 is *measured*, not derived; the :math:`1/K` form and part of
its magnitude are derived.  The validated envelope is
:math:`\\alpha \\in [0.005, 0.05]`, :math:`w \\ge 40`, :math:`K/w \\le 4`, with
observations independent in time.  Two failure modes are documented rather than
hidden: autocorrelation inflates the level badly (see :mod:`corrcalib.ar1`), and
naive rank computation on tied data destroys the test outright (see the
companion repository ``argsort-ties-spectral``).
"""

from __future__ import annotations

__version__ = "1.0.0"

from .ar1 import ess_bartlett, simulate_ar1_lmax
from .artifacts import load, load_manifest, load_saccenti_si, load_scorecard
from .claims import ClaimRegistry
from .competitors import (chi2_augmented_lmax, fit_saccenti_table,
                          forkman_threshold, monte_carlo_threshold)
from .johnstone import (johnstone_threshold, mu_johnstone, mu_ma,
                        sigma_johnstone, sigma_ma)
from .metrics import denoise, fpr, log_error, logerr_floor, wilson
from .neff import (C_PAPER, CANDIDATE_FORMS, calibrate_c_from_quantile,
                   effective_sample_size, moment_equating, neff_threshold)
from .pipelines import (LADDER, MARGINALS, PIPELINE_FUNCTIONS, draw_marginal,
                        eig_rank, gen_factors, lmax_pearson, lmax_rank,
                        lmax_rank_midranks, simulate, simulate_marginal)
from .tracy_widom import (TracyWidom1, tw1_moments, validate_against_chiani,
                          validate_against_johnstone)

__all__ = [
    "__version__",
    # core law
    "TracyWidom1", "tw1_moments", "validate_against_johnstone",
    "validate_against_chiani",
    # constants
    "mu_johnstone", "sigma_johnstone", "mu_ma", "sigma_ma", "johnstone_threshold",
    # the correction
    "C_PAPER", "effective_sample_size", "neff_threshold",
    "calibrate_c_from_quantile", "moment_equating", "CANDIDATE_FORMS",
    # pipelines
    "eig_rank", "lmax_rank", "lmax_rank_midranks", "lmax_pearson",
    "gen_factors", "draw_marginal", "MARGINALS", "PIPELINE_FUNCTIONS",
    "simulate", "simulate_marginal", "LADDER",
    # metrics
    "fpr", "wilson", "log_error", "logerr_floor", "denoise",
    # competitors
    "forkman_threshold", "monte_carlo_threshold", "fit_saccenti_table",
    "chi2_augmented_lmax",
    # boundaries
    "simulate_ar1_lmax", "ess_bartlett",
    # infrastructure
    "ClaimRegistry", "load", "load_scorecard", "load_manifest",
    "load_saccenti_si",
]
