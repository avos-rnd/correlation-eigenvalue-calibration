# -*- coding: utf-8 -*-
"""Loading the shipped run artifacts.

The artifacts are kept byte-for-byte in the pre-release schema, with Russian
column names, and are translated on load. That design only works if the
translation actually covers what is shipped -- these tests check exactly that,
against the real files, so a missing entry in ``COLUMN_MAP`` cannot slip
through as a stray Cyrillic column name in a figure axis.
"""

from __future__ import annotations

import glob
import os
import re

import pandas as pd
import pytest

from corrcalib import load, load_manifest, load_scorecard
from corrcalib.artifacts import COLUMN_MAP, VALUE_MAP, normalize

CYRILLIC = re.compile('[Ѐ-ӿ]')
#: Every table the consolidated run ships.  The list was half this length and
#: left the case studies, the AR(1) boundary and all of R19--R22 unchecked --
#: including three tables the figure script reads.
TABLES = ['grid', 'forms', 'ladder', 'location_scale', 'power', 'methods',
          'marginals', 'forkman', 'kgw', 'prereg', 'drift_w', 'ar1_boundary',
          'saccenti_source', 'case_market', 'case_metabolights',
          'extrapolation', 'long_windows', 'mp_edge', 'chi2_augmentation']


@pytest.mark.parametrize('name', TABLES)
def test_every_shipped_table_loads_with_english_columns(run_dir, name):
    df = load(run_dir, name)
    assert len(df) > 0
    stray = [c for c in df.columns if CYRILLIC.search(str(c))]
    assert not stray, f'{name}.csv has untranslated columns: {stray}'


@pytest.mark.parametrize('name', TABLES)
def test_no_stray_cyrillic_in_factor_levels(run_dir, name):
    df = load(run_dir, name)
    for col in df.columns:
        if df[col].dtype == object:
            bad = {v for v in df[col].dropna().unique()
                   if isinstance(v, str) and CYRILLIC.search(v)}
            assert not bad, f'{name}.csv column {col!r} has untranslated values: {bad}'


def test_scorecard_loads_and_has_a_status_column(run_dir):
    sc = load_scorecard(run_dir)
    assert 'status' in sc.columns
    assert set(sc['status']) <= {'MATCH', 'MISMATCH', 'REFERENCE', 'NO POWER',
                                 'not checked'}


def test_manifest_carries_the_provenance_fields(run_dir):
    m = load_manifest(run_dir)
    for key in ('seed', 'mode', 'versions', 'params'):
        assert key in m, f'manifest lost {key}; the run is no longer traceable'
    assert m['seed'] == 20260815


def test_ladder_has_the_four_declared_rungs(run_dir):
    lad = load(run_dir, 'ladder')
    assert set(lad['variant']) == {'cov_known', 'cov_pinned', 'corr_pearson', 'corr_rank'}


def test_normalize_is_idempotent(run_dir):
    """Translating an already-English table must be a no-op, not a corruption."""
    once = load(run_dir, 'grid')
    twice = normalize(once.copy())
    pd.testing.assert_frame_equal(once, twice)


def test_translation_maps_are_not_self_referential():
    """A key that equals its value would mask a genuinely missing translation."""
    for k, v in COLUMN_MAP.items():
        assert k != v, f'COLUMN_MAP maps {k!r} to itself'
    for col, mapping in VALUE_MAP.items():
        for k, v in mapping.items():
            assert k != v, f'VALUE_MAP[{col}] maps {k!r} to itself'


def test_shipped_runs_are_present_and_actually_load():
    """Presence is not enough: the previous version of this test compared
    directory names only, so it would have passed on empty or corrupted CSVs."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    runs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(root, 'data', '*'))
                  if os.path.isdir(p))
    for expected in ('CALIB_PAPER_CPU', 'PAPER_GPU3', 'CALIB_PAPER_NOPOWER_RUN',
                     'saccenti_si'):
        assert expected in runs, f'{expected} is missing from data/'
    for run in ('CALIB_PAPER_CPU', 'PAPER_GPU3'):
        grid = load(os.path.join(root, 'data', run), 'grid')
        assert len(grid) == 18, f'{run}/grid.csv should carry the 18-cell grid'
        assert {'K', 'w', 'FPR_johnstone'} <= set(grid.columns)
        assert grid.notna().all().all(), f'{run}/grid.csv has holes'
