# This file is part of Linien and based on redpid.
#
# Copyright (C) 2016-2024 Linien Authors (https://github.com/linien-org/linien#license)
#
# Linien is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Linien is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Linien.  If not, see <http://www.gnu.org/licenses/>.

"""NumPy versions of the few SciPy routines Linien uses.

SciPy has no prebuilt packages for the Red Pitaya's 32-bit ARM CPU, and its system
SciPy is built for NumPy 1.x. These functions follow the SciPy routines named in each
docstring (same conventions and defaults as used by Linien); tests compare them with
SciPy.
"""

import math
from typing import Callable, Tuple

import numpy as np


def resample(x, num: int) -> np.ndarray:
    """`scipy.signal.resample(x, num)` for real 1-D input: Fourier method."""
    x = np.asarray(x, dtype=np.float64)
    n_in = len(x)
    spectrum = np.fft.rfft(x)
    out = np.zeros(num // 2 + 1, dtype=spectrum.dtype)
    n = min(num, n_in)
    nyquist = n // 2 + 1
    out[:nyquist] = spectrum[:nyquist]
    if n % 2 == 0:
        if num < n_in:
            out[n // 2] *= 2.0
        elif num > n_in:
            out[n // 2] *= 0.5
    return np.fft.irfft(out, num) * (num / n_in)


def correlate(a, v) -> np.ndarray:
    """`scipy.signal.correlate(a, v)` (mode "full") for real 1-D input.

    Like SciPy's default, long inputs go through the FFT: the direct sum for two
    4096-point signals is far slower on the Red Pitaya."""
    a = np.asarray(a, dtype=np.float64)
    v = np.asarray(v, dtype=np.float64)
    n = len(a) + len(v) - 1
    if min(len(a), len(v)) < 64:
        return np.correlate(a, v, mode="full")
    nfft = 1 << (n - 1).bit_length()
    spectrum = np.fft.rfft(a, nfft) * np.fft.rfft(v[::-1], nfft)
    return np.fft.irfft(spectrum, nfft)[:n]


def hann(n: int) -> np.ndarray:
    """`scipy.signal.get_window("hann", n)`: periodic (DFT-even) Hann window."""
    if n == 1:
        return np.ones(1)
    return 0.5 - 0.5 * np.cos(2.0 * np.pi * np.arange(n) / n)


def welch(x, fs: float, nperseg: int) -> Tuple[np.ndarray, np.ndarray]:
    """`scipy.signal.welch(x, fs, window="hann", nperseg=nperseg,
    scaling="density")`: one-sided PSD, 50 % overlap, constant detrend, mean of the
    segments."""
    x = np.asarray(x, dtype=np.float64)
    if len(x) < nperseg:
        nperseg = len(x)
    noverlap = nperseg // 2
    step = nperseg - noverlap
    n_seg = (len(x) - noverlap) // step
    idx = np.arange(nperseg)[None, :] + step * np.arange(n_seg)[:, None]
    segments = x[idx]
    segments = segments - segments.mean(axis=1, keepdims=True)
    win = hann(nperseg)
    spectra = np.fft.rfft(segments * win, n=nperseg, axis=1)
    psd = (spectra.real**2 + spectra.imag**2) / (fs * np.sum(win**2))
    if nperseg % 2:
        psd[:, 1:] *= 2
    else:
        psd[:, 1:-1] *= 2
    return np.fft.rfftfreq(nperseg, 1 / fs), psd.mean(axis=0)


def linear_slope(x, y) -> float:
    """Slope of a least-squares line, as `scipy.stats.linregress(x, y).slope`."""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    dx = x - x.mean()
    return float(np.sum(dx * (y - y.mean())) / np.sum(dx * dx))


def minimize_scalar_bounded(
    func: Callable[[float], float],
    bounds: Tuple[float, float],
    xatol: float = 1e-5,
    maxiter: int = 500,
) -> Tuple[float, float]:
    """Minimum of `func` in `bounds` as (x, func(x)): Brent's bounded method, as
    `scipy.optimize.minimize_scalar(func, bounds=bounds, method="Bounded")`."""
    a, b = bounds
    golden = 0.5 * (3.0 - math.sqrt(5.0))
    sqrt_eps = math.sqrt(2.2e-16)

    fulc = a + golden * (b - a)
    nfc, xf = fulc, fulc
    rat = e = 0.0
    x = xf
    fx = func(x)
    fu = np.inf
    ffulc = fnfc = fx
    xm = 0.5 * (a + b)
    tol1 = sqrt_eps * abs(xf) + xatol / 3.0
    tol2 = 2.0 * tol1

    for _ in range(maxiter):
        if abs(xf - xm) <= (tol2 - 0.5 * (b - a)):
            break
        golden_step = True
        # try a parabolic step
        if abs(e) > tol1:
            golden_step = False
            r = (xf - nfc) * (fx - ffulc)
            q = (xf - fulc) * (fx - fnfc)
            p = (xf - fulc) * q - (xf - nfc) * r
            q = 2.0 * (q - r)
            if q > 0.0:
                p = -p
            q = abs(q)
            r, e = e, rat
            if (abs(p) < abs(0.5 * q * r)) and (p > q * (a - xf)) and (p < q * (b - xf)):
                rat = (p + 0.0) / q
                x = xf + rat
                if ((x - a) < tol2) or ((b - x) < tol2):
                    si = np.sign(xm - xf) + ((xm - xf) == 0)
                    rat = tol1 * si
            else:
                golden_step = True
        if golden_step:
            e = (a - xf) if xf >= xm else (b - xf)
            rat = golden * e

        si = np.sign(rat) + (rat == 0)
        x = xf + si * max(abs(rat), tol1)
        fu = func(x)

        if fu <= fx:
            if x >= xf:
                a = xf
            else:
                b = xf
            fulc, ffulc = nfc, fnfc
            nfc, fnfc = xf, fx
            xf, fx = x, fu
        else:
            if x < xf:
                a = x
            else:
                b = x
            if (fu <= fnfc) or (nfc == xf):
                fulc, ffulc = nfc, fnfc
                nfc, fnfc = x, fu
            elif (fu <= ffulc) or (fulc == xf) or (fulc == nfc):
                fulc, ffulc = x, fu

        xm = 0.5 * (a + b)
        tol1 = sqrt_eps * abs(xf) + xatol / 3.0
        tol2 = 2.0 * tol1
    return float(xf), float(fx)
