"""linien_common.dsp gives the same results as the SciPy routines it replaces.

SciPy is only needed to run these tests, not by Linien itself.
"""

import numpy as np
import pytest
from linien_common import dsp

scipy = pytest.importorskip("scipy")
from scipy import optimize, signal, stats  # noqa: E402

RNG = np.random.default_rng(0)


@pytest.mark.parametrize("n_in", [2048, 2047, 100, 101, 16384])
@pytest.mark.parametrize("num", [2048, 1000, 999, 3001, 50, 51])
def test_resample(n_in, num):
    x = RNG.normal(size=n_in) + np.sin(np.arange(n_in) / 7)
    np.testing.assert_allclose(
        dsp.resample(x, num), signal.resample(x, num), rtol=1e-10, atol=1e-10
    )


@pytest.mark.parametrize("na, nv", [(2048, 512), (100, 100), (37, 300)])
def test_correlate(na, nv):
    a, v = RNG.normal(size=na), RNG.normal(size=nv)
    np.testing.assert_allclose(
        dsp.correlate(a, v), signal.correlate(a, v), rtol=1e-9, atol=1e-9
    )


@pytest.mark.parametrize("n", [1, 2, 7, 256, 257])
def test_hann(n):
    np.testing.assert_allclose(dsp.hann(n), signal.get_window("hann", n), atol=1e-15)


@pytest.mark.parametrize("n", [16384, 1000, 513, 300, 200])
@pytest.mark.parametrize("nperseg", [256, 255])
def test_welch(n, nperseg):
    x = RNG.normal(size=n) + 3 + np.sin(np.arange(n) / 3)
    f, p = dsp.welch(x, 1e6, nperseg)
    f_ref, p_ref = signal.welch(
        x, 1e6, window="hann", nperseg=nperseg, scaling="density"
    )
    np.testing.assert_allclose(f, f_ref)
    np.testing.assert_allclose(p, p_ref, rtol=1e-10, atol=1e-20)


def test_linear_slope():
    x = np.arange(50.0)
    y = 3.2 * x + RNG.normal(size=50)
    assert dsp.linear_slope(x, y) == pytest.approx(stats.linregress(x, y).slope)


@pytest.mark.parametrize(
    "func",
    [
        lambda p: np.cos(np.deg2rad(p - 123.4)),
        lambda p: (p - 359.0) ** 2,
        lambda p: abs(p - 17.0),
        lambda p: -np.sin(np.deg2rad(p)) ** 2,
        lambda p: 5.0,
    ],
)
def test_minimize_scalar_bounded(func):
    x, fx = dsp.minimize_scalar_bounded(func, (0, 360))
    ref = optimize.minimize_scalar(func, bounds=(0, 360), method="Bounded")
    assert x == pytest.approx(ref.x, abs=1e-9)
    assert fx == pytest.approx(ref.fun, abs=1e-12)


def test_vendored_lpsd_matches_pylpsd():
    pylpsd = pytest.importorskip("pylpsd")
    from linien_server.lpsd import lpsd

    fs = 1e6
    x = RNG.normal(size=16184) + np.sin(np.arange(16184) / 5)
    kw = dict(fmin=fs / len(x) * 10, fmax=fs / 20, Jdes=256, Kmin=2)
    f, p = lpsd(x.copy(), fs, **kw)
    f_ref, p_ref = pylpsd.lpsd(x.copy(), fs, window="hann", **kw)
    np.testing.assert_allclose(f, f_ref)
    np.testing.assert_allclose(p, p_ref, rtol=1e-12)
