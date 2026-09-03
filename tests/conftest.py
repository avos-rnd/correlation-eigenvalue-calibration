# -*- coding: utf-8 -*-
"""Shared fixtures.

The Tracy--Widom law is integrated once per session: solving Painleve II is the
only genuinely slow thing in this package, and every test that needs a quantile
needs the same one.
"""

from __future__ import annotations

import os

import pytest

from corrcalib import TracyWidom1

#: Repository root, so that tests can reach the shipped run artifacts regardless
#: of the directory pytest was invoked from.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope='session')
def tw():
    """The Tracy--Widom law of order 1, integrated once for the whole session."""
    return TracyWidom1()


@pytest.fixture(scope='session')
def crit99(tw):
    """The 0.99 quantile -- the level the paper's headline numbers are stated at."""
    return tw.ppf(0.99)


@pytest.fixture(scope='session')
def run_dir():
    """The run the manuscript is built from.

    Every published number comes from this directory, so this is the one the
    schema tests must cover.  It was called ``CALIB_PAPER_GPU`` until
    2026-09-02, which was wrong: its manifest records a CPU backend.
    """
    return os.path.join(ROOT, 'data', 'CALIB_PAPER_CPU')


@pytest.fixture(scope='session')
def legacy_run_dir():
    """A run written by the earlier notebook, with Russian column names.

    Kept as a fixture of its own because the translation layer is only
    exercised by these runs; the consolidated run is English throughout.
    """
    return os.path.join(ROOT, 'data', 'PAPER_GPU3')
