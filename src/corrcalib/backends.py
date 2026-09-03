# -*- coding: utf-8 -*-
"""Optional CUDA backend for the heavy grids -- strictly float64.

The CPU (NumPy) path is the **provenance reference**.  This module provides a
drop-in replacement for :func:`corrcalib.pipelines.simulate` and
:func:`corrcalib.pipelines.simulate_marginal` that runs the same mathematics on
a CUDA device, and it is treated as an *independent replication* rather than a
faster copy: the random number generator differs (Philox vs PCG64), so bitwise
agreement is neither expected nor promised, and the claim tolerances are sized
for between-run variability.

Three rules, enforced by assertions rather than warnings
--------------------------------------------------------
1. **float64 only.**  TF32 is disabled explicitly.  On cards with crippled
   double precision (T4, L4: 1/32 rate) the constructor refuses to run unless
   the caller passes ``allow_weak_fp64=True``.  Silently degrading precision to
   gain speed is how calibration results become fiction.
2. **Stable sort is verified**, because rank semantics rest on it.
3. **Both validations must pass**: arithmetic agreement with the CPU path on
   *identical* data to :math:`10^{-10}`, and distributional agreement within
   Monte-Carlo noise.  A failure stops the run.

Deliberately left on the CPU: the mechanism ladder (except its rank rung) and
the tied margins.  There the tie-breaking semantics of ``np.argsort`` are the
object of study, and a GPU sort would substitute different semantics.
"""

from __future__ import annotations

import numpy as np

from .pipelines import (DEFAULT_BATCH, eig_rank, lmax_rank,
                        simulate as simulate_cpu,
                        simulate_marginal as simulate_marginal_cpu)

__all__ = ["CudaBackend", "resolve_backend"]

#: Cards whose float64 throughput is a usable fraction of float32.
STRONG_FP64_CARDS = ('A100', 'H100', 'H200', 'V100', 'GH200', 'B200')

#: Margins that must stay on the CPU: their ties make the sort kernel part of
#: the measured object.
CPU_ONLY_MARGINALS = ('discrete(8)', 'binary')


def resolve_backend(requested: str) -> str:
    """Resolve ``'auto'`` to ``'gpu'`` or ``'cpu'``.

    Parameters
    ----------
    requested : {'auto', 'gpu', 'cpu'}
        Requested backend.

    Returns
    -------
    {'gpu', 'cpu'}
        The backend that will actually be used.

    Raises
    ------
    AssertionError
        If ``'gpu'`` was requested explicitly but CUDA is unavailable -- an
        explicit request must never be downgraded silently.
    """
    if requested == 'auto':
        try:
            import torch
            return 'gpu' if torch.cuda.is_available() else 'cpu'
        except ImportError:
            return 'cpu'
    if requested == 'gpu':
        import torch
        assert torch.cuda.is_available(), \
            "backend='gpu' requested but CUDA is unavailable -- change the runtime"
    return requested


class CudaBackend:
    """CUDA implementation of the two simulation entry points.

    Parameters
    ----------
    allow_weak_fp64 : bool, default False
        Permit cards with crippled double precision.  Slow but honest; the
        alternative (float32) is fast and wrong.

    Attributes
    ----------
    device : torch.device
        The CUDA device in use.
    name : str
        Device name as reported by the driver.
    strong_fp64 : bool
        Whether the device is in :data:`STRONG_FP64_CARDS`.

    Raises
    ------
    RuntimeError
        If the device has weak float64 and ``allow_weak_fp64`` is False.
    AssertionError
        If stable sorting does not behave as expected on this device.
    """

    def __init__(self, allow_weak_fp64: bool = False) -> None:
        import torch
        self._torch = torch
        self.device = torch.device('cuda')
        self.name = torch.cuda.get_device_name(0)
        self.strong_fp64 = any(t in self.name for t in STRONG_FP64_CARDS)
        if not self.strong_fp64 and not allow_weak_fp64:
            raise RuntimeError(
                f'Runtime provided {self.name}: float64 is crippled on this card '
                '(typically by a factor of 32). This package does not trade '
                'precision for speed. Either switch to an A100-class runtime, or '
                'pass allow_weak_fp64=True (slow, but honestly float64).')
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        probe = torch.tensor([1.0, 0.0, 0.0, 1.0, 0.0], device=self.device)
        assert torch.argsort(probe, stable=True).tolist() == [1, 2, 4, 0, 3], \
            'stable sort behaves unexpectedly on this device'

    # -- internals ---------------------------------------------------------

    def _rank(self, X):
        """Double stable argsort on the device -- the GPU twin of the idiom."""
        torch = self._torch
        o1 = torch.argsort(X, dim=1, stable=True)
        return torch.argsort(o1, dim=1, stable=True).to(torch.float64)

    def _spectrum(self, M, full: bool):
        """Centre, normalize, and return the spectrum (or only its top)."""
        torch = self._torch
        M = M - M.mean(dim=1, keepdim=True)
        M = M / (M.norm(dim=1, keepdim=True) + 1e-300)
        ev = torch.linalg.eigvalsh(torch.bmm(M.transpose(1, 2), M))
        return ev if full else ev[:, -1]

    def _factors(self, K, w, rho, m, B, gen):
        """Device-side twin of :func:`corrcalib.pipelines.gen_factors`."""
        torch = self._torch
        e = torch.randn((B, w, K), generator=gen, device=self.device,
                        dtype=torch.float64)
        if rho <= 0 or m <= 0:
            return e
        f = torch.randn((B, w, m), generator=gen, device=self.device,
                        dtype=torch.float64)
        L = torch.zeros((K, m), device=self.device, dtype=torch.float64)
        for j, ii in enumerate(np.array_split(np.arange(K), m)):
            L[torch.as_tensor(ii, device=self.device), j] = 1.0
        return (1 - rho) ** 0.5 * e + rho ** 0.5 * torch.matmul(f, L.T)

    def _marginal(self, kind, shape, gen):
        """Device-side twin of :func:`corrcalib.pipelines.draw_marginal`."""
        torch = self._torch
        if kind == 'normal':
            return torch.randn(shape, generator=gen, device=self.device,
                               dtype=torch.float64)
        if kind == 'lognormal':
            return torch.exp(torch.randn(shape, generator=gen, device=self.device,
                                         dtype=torch.float64))
        if kind == 'uniform':
            return torch.rand(shape, generator=gen, device=self.device,
                              dtype=torch.float64)
        if kind == 't(5)':
            # Student-t as a normal over the root of a chi-square with 5 df,
            # built from six standard normals: torch has no direct t sampler.
            z = torch.randn((6,) + tuple(shape), generator=gen, device=self.device,
                            dtype=torch.float64)
            return z[0] / torch.sqrt((z[1:] ** 2).sum(dim=0) / 5.0)
        raise ValueError(kind)

    def _batch(self, w, K, n_left):
        """Choose a block size under two memory constraints.

        The data buffer scales as ``w*K`` and the Gram buffer as ``K*K``; the
        second dominates at the large ``K`` of the chemometric cells
        (``p = 590``), so both are capped.
        """
        return int(min(n_left, max(64, min(6.0e7 // (w * K), 4.0e8 // (K * K)))))

    # -- public API --------------------------------------------------------

    def simulate(self, K, w, n, rng, fn=lmax_rank, rho=0.0, m=1, batch=None):
        """Device version of :func:`corrcalib.pipelines.simulate`.

        Parameters
        ----------
        K, w, n : int
            Geometry and replicate count.
        rng : numpy.random.Generator
            Used only to seed the device generator, so that a run remains
            reproducible from a single seed.
        fn : callable, default :func:`corrcalib.pipelines.lmax_rank`
            Statistic; only :func:`~corrcalib.pipelines.lmax_rank` and
            :func:`~corrcalib.pipelines.eig_rank` are accelerated.
        rho, m : float, int
            Alternative parameters, as on the CPU.
        batch : int, optional
            Overrides the automatic block size; used only by the CPU fallback.

        Returns
        -------
        ndarray
            Simulated statistic values.

        Notes
        -----
        Statistics outside the accelerated pair fall back to the CPU
        implementation **without consuming the device stream**, so the
        reference path is not perturbed by the presence of a GPU.
        """
        torch = self._torch
        full = fn is eig_rank
        if not (full or fn is lmax_rank):
            return simulate_cpu(K, w, n, rng, fn=fn, rho=rho, m=m,
                                batch=(batch or DEFAULT_BATCH))
        gen = torch.Generator(device=self.device).manual_seed(int(rng.integers(0, 2 ** 63 - 1)))
        out, done = [], 0
        while done < n:
            b = self._batch(w, K, n - done)
            X = self._factors(K, w, rho, m, b, gen)
            out.append(self._spectrum(self._rank(X), full).cpu().numpy())
            done += b
        return np.concatenate(out)

    def simulate_marginal(self, K, w, n, rng, kind, pipe, batch=None):
        """Device version of :func:`corrcalib.pipelines.simulate_marginal`.

        Parameters
        ----------
        K, w, n : int
            Geometry and replicate count.
        rng : numpy.random.Generator
            Seeds the device generator.
        kind : str
            Marginal law.  Tied margins in :data:`CPU_ONLY_MARGINALS` are
            routed to the CPU implementation.
        pipe : {'spearman', 'pearson'}
            Pipeline.
        batch : int, optional
            Block size for the CPU fallback.

        Returns
        -------
        ndarray of shape (n,)
            Simulated largest eigenvalues.
        """
        torch = self._torch
        if kind in CPU_ONLY_MARGINALS:
            return simulate_marginal_cpu(K, w, n, rng, kind, pipe,
                                         batch=(batch or DEFAULT_BATCH))
        gen = torch.Generator(device=self.device).manual_seed(int(rng.integers(0, 2 ** 63 - 1)))
        out, done = [], 0
        while done < n:
            b = self._batch(w, K, n - done)
            X = self._marginal(kind, (b, w, K), gen)
            M = self._rank(X) if pipe == 'spearman' else X
            out.append(self._spectrum(M, False).cpu().numpy())
            done += b
        return np.concatenate(out)

    # -- validation --------------------------------------------------------

    def validate_arithmetic(self, atol: float = 1e-10) -> float:
        """Tier 1: same numbers through both paths must agree.

        NumPy-generated data are pushed to the device and both implementations
        are run on them, which separates *arithmetic* correctness from the
        change of random generator.

        Parameters
        ----------
        atol : float, default 1e-10
            Largest tolerated absolute deviation of eigenvalues.

        Returns
        -------
        float
            The worst deviation across the three probes (rank pipeline,
            Pearson pipeline, and a wide ``K = 160`` case).

        Raises
        ------
        AssertionError
            If the deviation exceeds ``atol``; the run must stop.
        """
        torch = self._torch
        from .pipelines import lmax_pearson
        Xv = np.random.default_rng(123).standard_normal((64, 200, 14))
        Xt = torch.tensor(Xv, device=self.device, dtype=torch.float64)
        d1 = float(np.max(np.abs(eig_rank(Xv)
                                 - self._spectrum(self._rank(Xt), True).cpu().numpy())))
        d2 = float(np.max(np.abs(lmax_pearson(Xv)
                                 - self._spectrum(Xt.clone(), False).cpu().numpy())))
        Xv2 = np.random.default_rng(124).standard_normal((16, 40, 160))
        Xt2 = torch.tensor(Xv2, device=self.device, dtype=torch.float64)
        d3 = float(np.max(np.abs(eig_rank(Xv2)
                                 - self._spectrum(self._rank(Xt2), True).cpu().numpy())))
        worst = max(d1, d2, d3)
        assert worst < atol, 'GPU arithmetic diverged from CPU -- run stopped'
        return worst

    def validate_distribution(self, seed, n: int = 4000,
                              min_p: float = 1e-3, max_dq: float = 0.03):
        """Tier 2: the two paths must produce indistinguishable distributions.

        Parameters
        ----------
        seed : int
            Base seed; two disjoint streams are derived from it.
        n : int, default 4000
            Replicates per side.
        min_p : float, default 1e-3
            Smallest acceptable two-sample Kolmogorov--Smirnov p-value.
        max_dq : float, default 0.03
            Largest acceptable difference of the 0.99 quantiles -- the
            quantile that thresholds actually use.

        Returns
        -------
        p_value : float
            KS p-value.
        dq99 : float
            Absolute difference of the 0.99 quantiles.

        Raises
        ------
        AssertionError
            If either criterion fails; the run must stop.
        """
        import scipy.stats as st
        a_cpu = simulate_cpu(14, 200, n, np.random.default_rng([seed, 900]))
        a_gpu = self.simulate(14, 200, n, np.random.default_rng([seed, 901]))
        ks = st.ks_2samp(a_cpu, a_gpu)
        dq = abs(float(np.quantile(a_cpu, 0.99)) - float(np.quantile(a_gpu, 0.99)))
        assert ks.pvalue > min_p, 'GPU and CPU distributions are distinguishable -- run stopped'
        assert dq < max_dq, 'the 0.99 quantile diverged beyond Monte-Carlo noise -- run stopped'
        return float(ks.pvalue), dq
