# -*- coding: utf-8 -*-
"""Readers for the saved run artifacts, with schema normalization.

Every number in the manuscript is rendered from the CSV files under ``data/``;
nothing is recomputed at figure time.  The artifacts shipped in this repository
were produced by the pre-release version of the pipeline, whose column names
and factor levels were Russian.  Those files are kept **byte-for-byte** as they
came out of the runs -- rewriting them would break the provenance chain that is
the point of the whole registry.

The translation therefore lives here instead: the loaders below accept either
schema and always return English column names and factor levels, so downstream
code (figures, tables, manuscripts) sees one vocabulary.  A fresh run of the
notebook writes the English schema directly, and the same loaders read it
unchanged.

Numbers are never touched, only labels.

Examples
--------
>>> grid = load('data/PAPER_GPU3', 'grid')               # doctest: +SKIP
>>> grid.columns.tolist()[:4]                            # doctest: +SKIP
['K', 'w', 'gamma', 'FPR_johnstone']
"""

from __future__ import annotations

import json
import os

import pandas as pd

__all__ = ["COLUMN_MAP", "VALUE_MAP", "load", "load_scorecard", "load_manifest",
           "load_saccenti_si", "normalize"]

#: Column-name translations, applied to any loaded table.  Keys are the legacy
#: names, values the canonical English ones.
COLUMN_MAP = {
    # grid / location-scale
    'среднее': 'mean', 'ст.откл.': 'sd', 'фробениус': 'frobenius',
    'c_положение': 'c_location', 'c_квантиль': 'c_quantile',
    'c_масштаб': 'c_scale', 'упорядочено': 'ordered',
    # ladder / forms / methods
    'вариант': 'variant', 'форма': 'form', 'подобрано': 'fitted',
    'медиана FPR': 'median FPR', 'макс |FPR-a|': 'max |FPR-alpha|',
    'лог-ошибка': 'log-error', 'метод': 'method', 'логош': 'log-error',
    'разброс FPR': 'FPR spread',
    # marginals / forkman
    'конвейер': 'pipeline', 'маргинал': 'marginal',
    'FPR mc (истинный закон)': 'FPR mc (true law)',
    # power
    'мощность n_eff': 'power n_eff', 'мощность johnstone': 'power johnstone',
    'потеря, п.п.': 'power loss, pp',
    # k>=w grid
    'c_шляпа': 'c_hat',
    # saccenti
    'colnorm2 по eta': 'colnorm2 from eta', 'colnorm2 по xi': 'colnorm2 from xi',
    'конвенция': 'convention', 'FPR Saccenti(перв.)': 'FPR Saccenti (source)',
    'мы не хуже': 'ours no worse',
    # cases
    'дата': 'date', 'порог johnstone': 'threshold johnstone',
    'порог n_eff': 'threshold n_eff', 'порог формулы': 'threshold formula',
    'порог перестановок': 'threshold permutation',
    'порог выравнивания (B=2000)': 'threshold moment-matching (B=2000)',
    'p-значение формулы': 'p-value formula',
    'p-значение перестановок': 'p-value permutation',
    'компонент по паралл. анализу': 'components by parallel analysis',
    # scorecard
    'ID': 'id', 'факт': 'fact', 'что': 'what', 'записано': 'recorded',
    'получено': 'obtained', 'порог': 'threshold', 'статус': 'status',
    'отклонение': 'deviation',
}

#: Factor-level translations, applied per column.
VALUE_MAP = {
    'method': {
        'n_eff_вне выборки': 'n_eff_out_of_sample',
        'n_eff_оракул': 'n_eff_oracle',
        'saccenti_оракул': 'saccenti_oracle',
        'saccenti_таблица': 'saccenti_table',
    },
    'marginal': {
        'нормальное': 'normal', 'логнормальное': 'lognormal',
        'равномерное': 'uniform', 'дискретное(8)': 'discrete(8)',
        'двоичное': 'binary',
    },
    'pipeline': {'спирмен': 'spearman', 'пирсон': 'pearson'},
    'form': {'w(K+1)/(K-1) [вывод]': 'w(K+1)/(K-1) [derived]'},
    'status': {'СОВПАЛО': 'MATCH', 'РАСХОЖДЕНИЕ': 'MISMATCH',
               'СПРАВОЧНО': 'REFERENCE', 'НЕТ МОЩНОСТИ': 'NO POWER',
               'не проверено': 'not checked'},
}


def normalize(df: pd.DataFrame) -> pd.DataFrame:
    """Translate legacy column names and factor levels in place-safe fashion.

    Parameters
    ----------
    df : pandas.DataFrame
        Table as read from disk, in either schema.

    Returns
    -------
    pandas.DataFrame
        A copy with canonical English labels.  Columns already in the canonical
        schema pass through untouched, so the function is idempotent.

    Notes
    -----
    A column that also carries a threshold column named ``'порог'`` inside a
    case table (``threshold johnstone``/``threshold n_eff``) is handled by the
    explicit entries in :data:`COLUMN_MAP`; the generic ``'порог' ->
    'threshold'`` entry only fires for the scorecard, where the name is
    unambiguous.
    """
    out = df.rename(columns=COLUMN_MAP)
    for col, mapping in VALUE_MAP.items():
        if col in out.columns:
            out[col] = out[col].replace(mapping)
    return out



#: Deprecated British-spelled alias of :func:`normalize`.  The package was
#: unified on US spelling on 2026-09-02; this alias keeps code written against
#: the earlier name working and is deliberately absent from ``__all__``.
normalise = normalize

def load(run_dir: str, name: str) -> pd.DataFrame:
    """Load one artifact table and normalize its schema.

    Parameters
    ----------
    run_dir : str
        Directory of a run, e.g. ``'data/PAPER_GPU3'``.
    name : str
        Table name without extension, e.g. ``'grid'`` or ``'methods'``.

    Returns
    -------
    pandas.DataFrame
        The table with canonical labels.

    Raises
    ------
    FileNotFoundError
        If the table is absent from that run -- runs differ in coverage, and a
        missing table is a fact about the run, not a defect to paper over.
    """
    path = os.path.join(run_dir, f'{name}.csv')
    if not os.path.exists(path):
        raise FileNotFoundError(
            f'{path} does not exist: this run does not contain table {name!r}')
    return normalize(pd.read_csv(path))


def load_scorecard(run_dir: str) -> pd.DataFrame:
    """Load the reproducibility scorecard of a run.

    Parameters
    ----------
    run_dir : str
        Directory of a run.

    Returns
    -------
    pandas.DataFrame
        Columns ``id``, ``fact``, ``what``, ``recorded``, ``obtained``,
        ``threshold``, ``status`` (and ``deviation`` where present), with
        statuses translated to ``MATCH``/``MISMATCH``/``REFERENCE``/
        ``NO POWER``.
    """
    return load(run_dir, 'scorecard')


def load_manifest(run_dir: str) -> dict:
    """Load the run manifest (parameters, versions, timings, environment).

    Parameters
    ----------
    run_dir : str
        Directory of a run.

    Returns
    -------
    dict
        The manifest as written by the notebook.  Keys are left untranslated:
        this is the machine-readable provenance record and is quoted verbatim
        in the paper's reproducibility statement.
    """
    with open(os.path.join(run_dir, 'manifest.json'), encoding='utf-8') as fh:
        return json.load(fh)


def load_saccenti_si(si_dir: str = 'data/saccenti_si'):
    """Load the published Saccenti et al. (2011) supplementary tables.

    Parameters
    ----------
    si_dir : str, default ``'data/saccenti_si'``
        Directory holding ``eta.csv`` and ``xi.csv``, extracted from the
        supplementary material of the published paper (43 054 cells,
        :math:`n = 2 \\ldots 210`, :math:`p = 2 \\ldots 207`).

    Returns
    -------
    eta, xi : pandas.DataFrame
        The two constant tables, indexed by :math:`n` with columns :math:`p`.

    Notes
    -----
    Extraction was integrity-checked three ways before use: the two grids
    coincide; the row :math:`n = 2` satisfies the exact identity
    :math:`\\eta = p` in all 206 columns -- which incidentally *proves* the
    scaling convention (their :math:`\\lambda` is ours times :math:`n-1`)
    without needing an oracle; and monotonicity holds throughout.

    These are the competitor's own numbers.  The comparison against them is the
    adversarial part of the validation, and the direction of the discrepancy
    was predicted in writing before the tables were obtained.
    """
    eta = pd.read_csv(os.path.join(si_dir, 'eta.csv'), index_col=0)
    xi = pd.read_csv(os.path.join(si_dir, 'xi.csv'), index_col=0)
    return eta, xi
