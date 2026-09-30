"""Figures of the merged manuscript that come from runs R33 and R34.

Rendering only: every number is read from the stored CSV artifacts of the runs; nothing is
simulated here. Palette: Wong (2011), colour-blind safe.

Usage: python make_figs.py <R33 run dir> <R34 spearman merge dir> [<R34 pearson merge dir>]
"""
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

WONG = {'black': '#000000', 'orange': '#E69F00', 'sky': '#56B4E9', 'green': '#009E73',
        'yellow': '#F0E442', 'blue': '#0072B2', 'vermillion': '#D55E00', 'purple': '#CC79A7'}
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'savefig.dpi': 300, 'figure.dpi': 110})
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'figures')


def fig_sensitivity(r33):
    """Error of the level as a function of c, with the bootstrap noise band (alpha = 0.01)."""
    band = pd.read_csv(os.path.join(r33, 'c_sensitivity_band.csv'))
    sens = pd.read_csv(os.path.join(r33, 'c_sensitivity.csv'))
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8))
    ax[0].fill_between(band.c, band.band_lo, band.band_hi, color=WONG['sky'], alpha=.4, lw=0,
                       label='95% bootstrap band')
    ax[0].plot(band.c, band.log_error, color=WONG['blue'], lw=1.5, label='CPU sample')
    g = sens[(sens.implementation == 'gpu') & (sens.alpha == 0.01)].sort_values('c')
    ax[0].plot(g.c, g.log_error, color=WONG['vermillion'], lw=1.1, ls='--', label='GPU sample')
    ax[0].axvline(3.581, color=WONG['black'], lw=.8)
    ax[0].axvspan(3.481, 3.681, color=WONG['black'], alpha=.06, lw=0)
    ax[0].set_xlabel('constant $c$')
    ax[0].set_ylabel(r'median $|\log(\mathrm{FPR}/\alpha)|$, $\alpha = 0.01$')
    ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title('(a)', loc='left', fontsize=9)
    for a, col in [(0.005, WONG['green']), (0.01, WONG['blue']), (0.05, WONG['orange'])]:
        s = sens[(sens.implementation == 'cpu') & (sens.alpha == a)].sort_values('c')
        ax[1].plot(s.c, s.ratio_median, color=col, lw=1.4, label=fr'$\alpha = {a:g}$')
        ax[1].fill_between(s.c, s.ratio_min, s.ratio_max, color=col, alpha=.12, lw=0)
    ax[1].axhline(1, color=WONG['black'], lw=.8)
    ax[1].axvline(3.581, color=WONG['black'], lw=.8)
    ax[1].set_xlabel('constant $c$')
    ax[1].set_ylabel(r'$\mathrm{FPR}/\alpha$ (median; range over 18 cells)')
    ax[1].legend(frameon=False, fontsize=7)
    ax[1].set_title('(b)', loc='left', fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, 'fig_r33_sensitivity.pdf'))
    plt.close(fig)


def fig_far_tail(merges):
    """(a) Realized level against alpha for three thresholds, both pipelines.
    (b) Rank pipeline: expected Monte-Carlo error against its budget, the formula's error, and
    the equivalent budget B* where the two meet."""
    import numpy as np
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.9))
    styles = {'frozen': (WONG['blue'], 'this work, frozen $c$'),
              'affine': (WONG['orange'], 'two-constant (affine)'),
              'johnstone': (WONG['black'], 'Johnstone, unadjusted')}
    for d, ls in merges:
        summ = pd.read_csv(os.path.join(d, 'r34_summary.csv'))
        main = summ[summ.alpha >= 1e-4]
        for m, (col, lab) in styles.items():
            ax[0].plot(main.alpha, main[f'ratio_median_{m}'], marker='o', ms=3, color=col, ls=ls,
                       lw=1.2, label=lab if ls == '-' else None)
            if m == 'frozen':
                ax[0].fill_between(main.alpha, main[f'ratio_min_{m}'], main[f'ratio_max_{m}'],
                                   color=col, alpha=.10 if ls == '-' else .05, lw=0)
    ax[0].set_xscale('log'); ax[0].set_yscale('log'); ax[0].axhline(1, color='grey', lw=.6)
    ax[0].set_xlabel(r'nominal level $\alpha$')
    ax[0].set_ylabel(r'$\mathrm{FPR}/\alpha$ (median over 18 cells)')
    ax[0].legend(frameon=False, fontsize=7, loc='center right')
    ax[0].set_title('(a)  solid: rank, dashed: Pearson', loc='left', fontsize=8)
    d, _ = merges[0]
    summ = pd.read_csv(os.path.join(d, 'r34_summary.csv'))
    curves = pd.read_csv(os.path.join(d, 'mc_metric_curves.csv'))
    eq = pd.read_csv(os.path.join(d, 'mc_equivalence.csv'))
    for a, col in [(1e-2, WONG['green']), (1e-3, WONG['blue']), (1e-4, WONG['vermillion'])]:
        c = curves[(curves.alpha == a) & np.isfinite(curves.mc_metric_mean_measured_at_N)]
        ax[1].plot(c.B, c.mc_metric_mean_measured_at_N, color=col, lw=1.3,
                   label=fr'Monte Carlo, $\alpha = {a:g}$')
        le = float(summ[summ.alpha == a].logerr_frozen.iloc[0])
        ax[1].axhline(le, color=col, ls=':', lw=1.0)
        bs = float(eq[eq.alpha == a].B_star_MC_same_noise.iloc[0])
        ax[1].plot([bs], [le], marker='o', ms=4, color=col)
    ax[1].set_xscale('log'); ax[1].set_yscale('log')
    ax[1].set_xlabel('Monte Carlo replicates per configuration')
    ax[1].set_ylabel(r'expected median $|\log(\mathrm{FPR}/\alpha)|$')
    ax[1].legend(frameon=False, fontsize=7)
    ax[1].set_title('(b)  rank; dotted: formula; dot: equal accuracy', loc='left', fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, 'fig_r34_far_tail.pdf'))
    plt.close(fig)


if __name__ == '__main__':
    r33, sp = sys.argv[1], sys.argv[2]
    merges = [(sp, '-')] + ([(sys.argv[3], '--')] if len(sys.argv) > 3 else [])
    fig_sensitivity(r33)
    fig_far_tail(merges)
    print('figures written to', OUT)
