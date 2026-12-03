"""Power spectrum on a logarithmic frequency axis (LPSD).

Vendored from pylpsd 0.1.4 (https://github.com/bleykauf/py-lpsd), which needs SciPy
only for its window. Changes: the window is the periodic Hann window from
`linien_common.dsp` (pylpsd's default, `scipy.signal.get_window("hann", L)`), and
the `window` argument is dropped.

pylpsd is distributed under the MIT License:

    The MIT License (MIT)

    Copyright © 2018  Rudolf Byker
    Copyright © 2021  Bastian Leykauf, Conrad Zimmermann

    Permission is hereby granted, free of charge, to any person obtaining a copy of
    this software and associated documentation files (the "Software"), to deal in the
    Software without restriction, including without limitation the rights to use,
    copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the
    Software, and to permit persons to whom the Software is furnished to do so,
    subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
    FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
    COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN
    AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
    WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

References: Michael Tröbs and Gerhard Heinzel, "Improved spectrum estimation from
digitized time series on a logarithmic frequency axis", Measurement 39 (2006)
120-129, and its corrigendum. Equation numbers in the comments refer to it.
"""

import numpy as np
from linien_common.dsp import hann


def lpsd(
    x,
    fs=1.0,
    fmin=None,
    fmax=None,
    Jdes=1000,
    Kdes=100,
    Kmin=1,
    xi=0.5,
    scaling="density",
):
    """LPSD estimate of `x` (Hann window): returns frequencies and Pxx.

    Arguments as in pylpsd: `Jdes` desired number of frequencies, `Kdes` desired and
    `Kmin` minimum number of averages, `xi` fractional segment overlap, `scaling`
    "density" (V**2/Hz) or "spectrum" (V**2)."""
    assert scaling in ["density", "spectrum"]

    N = len(x)  # Table 1
    jj = np.arange(Jdes, dtype=int)  # Table 1

    if not fmin:
        fmin = fs / N  # Lowest frequency possible
    if not fmax:
        fmax = fs / 2  # Nyquist rate

    g = np.log(fmax) - np.log(fmin)  # (12)
    f = fmin * np.exp(jj * g / (Jdes - 1))  # (13)
    rp = fmin * np.exp(jj * g / (Jdes - 1)) * (np.exp(g / (Jdes - 1)) - 1)  # (15)

    # r' holds the desired resolution of each frequency bin; adjust it for the
    # minimum and desired number of averages.
    ravg = (fs / N) * (1 + (1 - xi) * (Kdes - 1))  # (16)
    rmin = (fs / N) * (1 + (1 - xi) * (Kmin - 1))  # (17)

    case1 = rp >= ravg  # (18)
    case2 = np.logical_and(rp < ravg, np.sqrt(ravg * rp) > rmin)  # (18)
    case3 = np.logical_not(np.logical_or(case1, case2))  # (18)

    rpp = np.zeros(Jdes)
    rpp[case1] = rp[case1]  # (18)
    rpp[case2] = np.sqrt(ravg * rp[case2])  # (18)
    rpp[case3] = rmin  # (18)

    # round r'' to the nearest DFT bin to get the final resolutions r
    L = np.around(fs / rpp).astype(int)  # segment lengths (19)
    r = fs / L  # actual resolution (20)
    m = f / r  # Fourier transform bin number (7)

    Pxx = np.empty(Jdes)
    S1 = np.empty(Jdes)
    S2 = np.empty(Jdes)

    # For each frequency, Welch's method with its own transform length.
    for jj in range(len(f)):
        D = int(np.around((1 - xi) * L[jj]))  # (2)
        K = int(np.floor((N - L[jj]) / D + 1))  # (3)

        # one segment per column
        a = np.arange(L[jj])
        b = D * np.arange(K)
        ii = a[:, np.newaxis] + b
        data = x[ii]  # x(l+kD(j)) in (5)

        data -= np.mean(data, axis=0)  # (4) & (5)

        w = hann(L[jj])  # (5)
        sinusoid = np.exp(
            -2j * np.pi * np.arange(L[jj])[:, np.newaxis] * m[jj] / L[jj]
        )  # (6)
        data = data * (sinusoid * w[:, np.newaxis])  # (5,6)

        Pxx[jj] = np.mean(np.abs(np.sum(data, axis=0)) ** 2)  # (8)

        S1[jj] = np.sum(w)  # (23)
        S2[jj] = np.sum(w**2)  # (24)

    if scaling == "spectrum":
        Pxx = Pxx * 2.0 / (S1**2)  # (28)
    elif scaling == "density":
        Pxx = Pxx * 2.0 / (fs * S2)  # (29)

    return f, Pxx
