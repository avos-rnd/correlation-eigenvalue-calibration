# -*- coding: utf-8 -*-
"""Render every figure of the manuscript from saved run artifacts.

Nothing here re-runs a simulation.  Each figure is a view of a CSV (or of the raw
``lmax_grid.npz``) produced by a recorded run under ``data/``, which is what makes
the numbers in the captions auditable: the figure and the claim share a file.

Usage
-----
Run from the repository root::

    python figures/make_figures.py

Output goes to ``manuscript/figures/*.pdf`` at 300 dpi with the Wong
colourblind-safe palette.  Figures 1--4 appear in the paper; ``fig5_evidence`` is
an optional overview of the freeze-then-confirm structure that did not fit the
five-page limit and is kept for talks and for the repository README.  The one exception to "no computation" is
:func:`tracy_widom_density`, which integrates Painlevé II to draw the theoretical
curve of Figure 1; it takes about a second and involves no random numbers.

Provenance of the runs used
---------------------------
``CALIB_PAPER_CPU``
    The consolidated run (run-stamped 2026-08-31; executed on the CPU
    provenance-reference path, see its manifest) that supersedes the three
    partial, cross-checked GPU runs used by earlier versions of this paper, of
    which ``PAPER_GPU3`` is kept. It carries the grid, the ladder, the
    method comparison, the Saccenti source comparison, the raw ``lmax_grid.npz``
    used in Fig. 1, and the AR(1) boundary table, all under one seed and one
    reproducibility scorecard (``scorecard.json``).
"""

from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from corrcalib import (C_PAPER, effective_sample_size, load, mu_johnstone,  # noqa: E402
                       sigma_johnstone)

#: Wong colourblind-safe palette.
C = {'blue': '#0072B2', 'orange': '#E69F00', 'green': '#009E73', 'red': '#D55E00',
     'purple': '#CC79A7', 'cyan': '#56B4E9', 'black': '#000000', 'grey': '#888888',
     'gold': '#B8860B'}

RUN_MAIN = 'data/CALIB_PAPER_CPU'
RUN_REPL1 = 'data/CALIB_PAPER_CPU'
RUN_REPL2 = 'data/CALIB_PAPER_CPU'
OUT_DIR = 'manuscript/figures'
#: README illustrations. GitHub does not render PDFs inline, so the same figures
#: are also written as PNGs, at screen resolution and on an opaque background.
PNG_DIR = 'docs/img'
PNG_DPI = 150

#: Text width of the NeurIPS style, in inches (``\textwidth`` = 397.485 TeX pt).
#: Every figure is drawn at the size it is *included* at, so the point sizes below
#: are the point sizes on paper: no silent shrink between the script and the page.
TEXTWIDTH_IN = 5.5


def width(frac):
    r"""Figure width in inches for an ``\includegraphics[width=frac\textwidth]``."""
    return frac * TEXTWIDTH_IN


plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Helvetica', 'Arial', 'DejaVu Sans'],
    'font.size': 8, 'axes.linewidth': 0.8, 'axes.labelsize': 9, 'legend.fontsize': 7,
    'xtick.labelsize': 7, 'ytick.labelsize': 7, 'axes.titlesize': 8,
    'figure.dpi': 300, 'savefig.dpi': 300,
    # No 'tight' bbox: it crops the canvas, so the saved width would no longer be
    # the requested width and the print scale would drift away from 1.00 again.
    'savefig.bbox': None, 'figure.constrained_layout.use': True,
    'mathtext.default': 'regular',
    # Type 3 fonts are rejected by the NeurIPS style instructions.
    'pdf.fonttype': 42, 'ps.fonttype': 42,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.alpha': 0.25,
})


def plain_log(ax, which='y'):
    """Label a log axis with plain decimals instead of powers of ten.

    A superscripted exponent is 0.7 of the tick label size, which at the sizes
    these figures are drawn at falls under the 6 pt floor for print.  Plain
    decimals cost a little width and read at full size.
    """
    from matplotlib.ticker import FuncFormatter, NullFormatter

    def fmt(v, _pos):
        if v <= 0:
            return ''
        if v >= 1:
            return f'{v:g}'
        return f'{v:.10f}'.rstrip('0')

    axis = ax.yaxis if which == 'y' else ax.xaxis
    axis.set_major_formatter(FuncFormatter(fmt))
    axis.set_minor_formatter(NullFormatter())


def save(fig, name):
    """Write one figure as a PDF for the manuscript and a PNG for the README.

    Parameters
    ----------
    fig : matplotlib.figure.Figure
        The finished figure.
    name : str
        Base name without extension.

    Notes
    -----
    Two outputs, two audiences.  The PDF goes into the manuscript and is written
    with the creation timestamp suppressed, so re-rendering the same data yields
    a byte-identical file: in a repository whose subject is reproducibility, a
    figure that changes on every run is a bad look and a useless diff.

    The PNG goes into ``docs/img/`` because GitHub does not render PDFs inline in
    a README.  It is written at a lower resolution and with an **explicit white
    background** rather than a transparent one -- a transparent figure is
    unreadable when the reader has GitHub in dark mode, which is the majority
    default.
    """
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f'{name}.pdf')
    fig.savefig(path, metadata={'CreationDate': None})

    os.makedirs(PNG_DIR, exist_ok=True)
    png = os.path.join(PNG_DIR, f'{name}.png')
    fig.savefig(png, dpi=PNG_DPI, facecolor='white', edgecolor='none',
                metadata={'Software': None})
    plt.close(fig)
    print('wrote', path, '+', png)


def tracy_widom_density(n_grid: int = 3001):
    """Density of the Tracy--Widom law of order 1, for the theory curve of Fig. 1.

    Parameters
    ----------
    n_grid : int, default 3001
        Grid resolution.

    Returns
    -------
    s, pdf : ndarray
        Argument grid and the corresponding density.

    Notes
    -----
    Integrating Painlevé II here rather than importing the package's
    :class:`~corrcalib.tracy_widom.TracyWidom1` keeps this script standalone and
    makes the figure independent of the interpolation choices inside the package --
    a small, cheap redundancy in a plot whose entire message is "the histogram sits
    on the curve".
    """
    from scipy.integrate import solve_ivp
    from scipy.special import airy

    ai, aip, _, _ = airy(8.0)
    sol = solve_ivp(lambda s, y: [y[1], s * y[0] + 2 * y[0] ** 3, -y[3], -y[0] ** 2, -y[0]],
                    [8.0, -10.0], [ai, aip, 0, 0, 0],
                    t_eval=np.linspace(8, -10, n_grid), rtol=1e-11, atol=1e-13,
                    method='DOP853')
    s, integral_I, integral_J = sol.t, sol.y[2], sol.y[4]
    F1 = np.sqrt(np.clip(np.exp(-integral_I), 0, 1)) * np.exp(-integral_J / 2)
    order = np.argsort(s)
    s, F1 = s[order], np.clip(F1[order], 0, 1)
    return s, np.clip(np.gradient(F1, s), 0, None)


def fig_law():
    """Figure 1 -- 20,000 real largest eigenvalues against the Tracy--Widom law.

    The whole paper in one plot: with the classical covariance centering the
    empirical distribution sits left of the law, and the single substitution puts
    the *same* values back on it.

    Drawn at the width it is included at, so every point size below is the point
    size on paper.  The legend carries no subscripted mathematics: a subscript is
    0.7 of its base size, which would put it under the 6 pt floor at this width.
    The formula itself is in the caption, where it is set in the body font.
    """
    s, pdf = tracy_widom_density()
    K, w = 20, 200
    raw = np.load(os.path.join(RUN_REPL1, 'raw', 'lmax_grid.npz'))
    lm = raw[f'K{K}_w{w}']
    n_eff = effective_sample_size(w, K, C_PAPER)
    t_raw = (lm - mu_johnstone(w, K)) / sigma_johnstone(w, K)
    t_eff = (lm - mu_johnstone(n_eff, K)) / sigma_johnstone(n_eff, K)

    fig, ax = plt.subplots(figsize=(width(0.80), 1.40))
    ax.hist(t_raw, bins=80, density=True, alpha=0.45, color=C['red'],
            label='classical centering (n = w)')
    ax.hist(t_eff, bins=80, density=True, alpha=0.55, color=C['green'],
            label=f'the same {lm.size:,} values, effective size')
    ax.plot(s, pdf, color=C['black'], lw=1.6, label='Tracy\u2013Widom law (theory)')
    # Right limit past the largest rescaled value, so the tail the caption is
    # about is drawn whole; top limit clear of the tallest bar, so the legend
    # never sits on the data (checked: max bar height is below 0.44).
    ax.set_xlim(-6, max(5.0, float(t_eff.max()) + 0.2))
    ax.set_ylim(0, 0.62)
    ax.set_xlabel(r'normalized $\lambda_{\max}$')
    ax.set_ylabel('density')
    ax.legend(frameon=False, loc='upper right')
    save(fig, 'fig1_law')


def log_error_of(methods, name, alpha):
    """Median log-error of one method at one level, from the methods table."""
    sel = methods[(methods.alpha == alpha) & (methods['method'] == name)]
    return float(sel['log-error'].median())


def fig_calibration():
    """Figure 2 -- (a) the defect, (b) accuracy against simulation budget.

    Design notes.  Nothing is written inside the axes as a boxed legend: the
    three window lengths sit within 0.07 decades of each other over most of the
    grid, so three labelled curves cannot be told apart and a legend would have
    to be parked on the data.  Panel (a) therefore shows the min-max band over
    ``w`` with its median, and panel (b) labels its curves at their left ends
    and its two reference levels in the right margin.
    """
    grid = load(RUN_MAIN, 'grid')
    ladder = load(RUN_MAIN, 'ladder')
    methods = load(RUN_MAIN, 'methods')
    ALPHA = 0.01

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(width(0.85), 2.06))

    # (a) Realized level as a multiple of nominal: the paper's claim is a ratio
    # ("6 to more than 200 times too conservative"), so plot the ratio and let
    # the reader take it off the axis instead of dividing in their head.
    r = grid.assign(ratio=grid.FPR_johnstone / ALPHA)
    piv = r.pivot_table(index='K', columns='w', values='ratio').sort_index()
    # A cell with zero alarms has no place on a log axis; give it a floor half a
    # count below the smallest observable ratio and label that floor "0".
    floor = 0.5 / (20000 * ALPHA)
    lo = piv.min(axis=1).clip(lower=floor)
    hi = piv.max(axis=1).clip(lower=floor)
    md = piv.median(axis=1).clip(lower=floor)
    a1.fill_between(piv.index, lo, hi, color=C['red'], alpha=0.25, lw=0)
    a1.plot(piv.index, md, 'o-', color=C['red'], ms=3.5, lw=1.3)
    zero = piv.index[(piv == 0).any(axis=1)]
    a1.plot(zero, [floor] * len(zero), 'o', mfc='white', mec=C['red'], ms=5, mew=1.0)

    control = ladder[ladder['variant'] == 'cov_known']
    a1.plot(control.K, control['FPR johnstone'] / ALPHA, 'D', color=C['blue'], ms=4)
    a1.axhline(1.0, color=C['black'], ls='--', lw=1.0)

    a1.set_xscale('log')
    a1.set_yscale('log')
    ks = sorted(grid.K.unique())
    a1.set_xticks(ks)
    a1.set_xticklabels([str(k) for k in ks])
    a1.xaxis.set_minor_formatter(plt.NullFormatter())
    a1.set_yticks([floor, 0.01, 0.1, 1.0])
    a1.set_yticklabels(['0', '0.01', '0.1', '1'])
    a1.yaxis.set_minor_formatter(plt.NullFormatter())
    a1.set_ylim(floor / 1.8, 2.2)
    a1.set_xlabel('K (number of variables)')
    a1.set_ylabel('realized level / nominal')
    # Direct labels, in the two regions the data leaves empty.
    a1.text(5.2, 1.25, 'nominal', fontsize=6.5, color=C['black'])
    a1.text(5.2, 0.33, 'covariance control', fontsize=6.5, color=C['blue'])
    a1.text(46, 0.0030, 'correlation matrices,\nband over w = 100\u2013400', fontsize=6.5,
            color=C['red'], ha='right', va='center')
    a1.set_title('(a) the defect')

    # (b) Curves labelled at their left ends, reference levels in the margin.
    budgets = [20, 100, 500, 2000, 5000]
    mc = [log_error_of(methods, f'mc_{b}', ALPHA) for b in budgets]
    tg = [log_error_of(methods, f'turgeon_{b}', ALPHA) for b in budgets]
    a2.plot(budgets, mc, 'o-', color=C['blue'], lw=1.3, ms=3.5)
    a2.plot(budgets, tg, 's-', color=C['orange'], lw=1.3, ms=3.5)
    a2.annotate('Monte Carlo / PA', (budgets[0], mc[0]), xytext=(3, 4),
                textcoords='offset points', fontsize=6.5, color=C['blue'])
    # Not at this curve's left end: the Monte Carlo curve descends straight
    # through that spot.  The upper right is empty once both curves have fallen.
    a2.text(0.97, 0.60, 'moment matching', transform=a2.transAxes, fontsize=6.5,
            color=C['orange'], ha='right', va='center')

    y_ours = log_error_of(methods, 'n_eff_out_of_sample', ALPHA)
    y_plat = log_error_of(methods, 'saccenti_oracle', ALPHA)
    a2.axhline(y_ours, color=C['green'], ls='--', lw=1.5)
    a2.axhline(y_plat, color=C['orange'], ls=':', lw=1.1)
    for y, txt, col in [(y_ours, 'this work\n(0 sims)', C['green']),
                        (y_plat, 'plateau', C['orange'])]:
        a2.text(1.02, y, txt, transform=a2.get_yaxis_transform(), fontsize=6.5,
                color=col, va='center', ha='left', clip_on=False)

    a2.set_xscale('log')
    a2.set_yscale('log')
    # Decade ticks alone leave only 0.1 and 1 on this axis, and every value the
    # panel is about (0.109, 0.129, 0.243) falls between them.  Name the
    # intermediate levels so the reader can take them off the axis.
    a2.set_yticks([0.1, 0.2, 0.5, 1.0])
    plain_log(a2, 'y')
    a2.set_xticks(budgets)
    a2.set_xticklabels([str(b) for b in budgets])
    a2.xaxis.set_minor_formatter(plt.NullFormatter())
    a2.set_xlabel('replicates per application, B')
    a2.set_ylabel('log-error of the level')
    a2.set_title('(b) accuracy vs budget')
    save(fig, 'fig2_calibration')


def fig_saccenti():
    """Figure 3 -- adversarial validation on the competitor\'s published tables."""
    sac = load(RUN_MAIN, 'saccenti_source')
    fig, ax = plt.subplots(figsize=(width(0.42), 2.01))
    x, y = sac['FPR Saccenti'], sac['FPR n_eff']
    lo = min(x.min(), y.min()) * 0.96
    hi = max(x.max(), y.max()) * 1.04
    # Equal aspect: without it the drawn identity line has a slope of 0.86 on the
    # page, and "above or below the line" stops meaning what it looks like.
    ax.plot([lo, hi], [lo, hi], color=C['grey'], lw=0.8, label='equal level (y = x)')
    ax.axvline(0.01, color=C['grey'], ls=':', lw=1, label='nominal 0.01')
    ax.axhline(0.01, color=C['grey'], ls=':', lw=1)
    ax.scatter(x, y, s=18, color=C['blue'], alpha=0.75, zorder=3)
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_aspect('equal')
    ax.set_xlabel('their published tables')
    ax.set_ylabel('this work')
    # The vertical nominal guide passes through the upper left, so the legend
    # needs an opaque ground: without it the dotted line crosses its glyphs.
    ax.legend(frameon=True, framealpha=1.0, edgecolor='none', fontsize=6.5,
              loc='upper left')
    save(fig, 'fig3_saccenti')


def fig_ar1():
    """Figure 4 -- the measured AR(1) applicability boundary.

    Colour carries the cell and line style carries the method, so four series
    need two facts rather than four legend entries; the four curves are labelled
    directly where they are furthest apart, and the clipped floor is a tick on
    the axis rather than a note floating on top of it.
    """
    ar = load(RUN_REPL2, 'ar1_boundary')
    floor = 2.5e-5
    fig, ax = plt.subplots(figsize=(width(0.50), 2.09))
    for (K, w), col, mk in [((10, 200), C['blue'], 'o'), ((30, 400), C['red'], 's')]:
        d = ar[(ar.K == K) & (ar.w == w)].sort_values('phi')
        ax.plot(d.phi, d['FPR n_eff'], mk + '-', color=col, lw=1.4, ms=4)
        ax.plot(d.phi, d['FPR n_eff(w_ess)'].clip(lower=floor), mk + '--', color=col,
                lw=1.0, ms=3, alpha=0.6)
    # A colour-keyed block in the empty upper-left corner: no frame, no leader
    # lines, and nothing written on top of a curve.
    for y, txt, col in [(0.62, 'K = 30, w = 400', C['red']),
                        (0.30, 'K = 10, w = 200', C['blue']),
                        (0.145, 'dashed: ESS heuristic', C['grey'])]:
        ax.text(0.015, y, txt, fontsize=6.5, color=col, va='center')
    ax.axhline(0.01, color=C['black'], ls=':', lw=1.1)
    ax.set_yscale('log')
    plain_log(ax, 'y')
    ticks = [floor, 1e-4, 1e-3, 1e-2, 1e-1, 1.0]
    ax.set_yticks(ticks)
    ax.set_yticklabels(['0', '0.0001', '0.001', '0.01', '0.1', '1'])
    ax.yaxis.set_minor_formatter(plt.NullFormatter())
    ax.set_ylim(floor / 2.2, 2.0)
    ax.text(0.52, 0.0115, 'nominal', fontsize=6.5, color=C['grey'], ha='right')
    ax.set_xlabel(r'AR(1) coefficient $\varphi$')
    ax.set_ylabel('realized level')
    save(fig, 'fig4_ar1')


def fig_evidence():
    """Figure 5 -- the evidence chain: everything after the freeze is confirmatory.

    Not included in the manuscript; kept for talks and for the repository README.
    """
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    frozen = log_error_of(load(RUN_MAIN, 'methods'), 'n_eff_frozen', 0.01)
    stages = [('Fit c on\nexploratory\n5 x 5 grid', C['blue'], ''),
              (f'FREEZE\nc = {C_PAPER:g}', C['gold'], ''),
              (f'Out-of-sample\n9 held-out cells\nlog-err {frozen:.3f}', C['green'], 'ok'),
              ('Preregistered\nfresh grid\nboth criteria met', C['green'], 'ok'),
              ('Adversarial:\ntheir published\ntables, 25/30', C['green'], 'ok'),
              ('Open data\nMTBLS1\nwithin 1.7%', C['green'], 'ok'),
              ('AR(1) boundary\nmeasured,\nnot asserted', C['green'], 'ok')]
    fig, ax = plt.subplots(figsize=(TEXTWIDTH_IN, 1.16))
    ax.axis('off')
    # Left limit below zero: the rounded box corner is drawn at x = -0.03 and was
    # being clipped by the axes edge.
    ax.set_xlim(-0.06, 7.35)
    ax.set_ylim(0, 1)
    for i, (txt, col, mark) in enumerate(stages):
        x = i * 1.05
        ax.add_patch(FancyBboxPatch((x, 0.16), 0.92, 0.68, boxstyle='round,pad=0.03',
                                    fc='white', ec=col, lw=1.4))
        ax.text(x + 0.46, 0.5, txt, ha='center', va='center', fontsize=6, color='#222222')
        if mark:
            ax.text(x + 0.84, 0.76, r'$\checkmark$', ha='center', va='center', fontsize=8,
                    color=col, fontweight='bold')
        if i < len(stages) - 1:
            ax.add_patch(FancyArrowPatch((x + 0.96, 0.5), (x + 1.04, 0.5),
                                         arrowstyle='-|>', mutation_scale=10,
                                         color=C['grey']))
    ax.text(0.0, 0.995, 'calibration', fontsize=6.5, color=C['grey'], va='top')
    ax.text(2.12, 0.995,
            'confirmation only \u2014 nothing re-fitted past this point',
            fontsize=6.5, color=C['grey'], va='top')
    save(fig, 'fig5_evidence')


def main():
    """Render every figure."""
    fig_law()
    fig_calibration()
    fig_saccenti()
    fig_ar1()
    fig_evidence()
    print('all figures done')


if __name__ == '__main__':
    main()
