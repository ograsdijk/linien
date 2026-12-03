# Linien 2.1.0+2f.np2: NumPy 2 without SciPy

Version `2.1.0+2f.np2` is the 2f build (`2.1.0+2f`) moved to NumPy 2. The NumPy pin
is `>=1.21.5,<3.0`, so NumPy 1.x still works (the test suite passes under 1.26.4 and
2.2.5).

## What changed

- **SciPy is gone from the run-time dependencies.** Linien used SciPy for six
  routines. `linien_common/dsp.py` has NumPy versions: `resample`, `correlate` (FFT
  for long inputs, as SciPy's default), the periodic Hann window, `welch`, a
  least-squares slope and Brent's bounded minimisation. The IIR stability check uses
  `np.roots`. `tests/test_dsp.py` compares each one with SciPy.
- **pylpsd is vendored** as `linien_server/lpsd.py` (MIT licence, notice kept). It
  needed SciPy only for its window. A test compares it with pylpsd.
- **pyrp3 2.1.0 pins `numpy<2.0`.** `pyrp3-2.1.0+np2` is the PyPI sdist of 2.1.0
  (sha256 `3fc1ea40…bcd323`) with only two lines of `pyproject.toml` changed:
  `version = "2.1.0+np2"` and `numpy>=1.21.5,<3.0`. The code is unchanged. Its
  `np.long` calls are in the signal generator, which Linien does not use, and
  NumPy 2 has `np.long` again.
- **All four Linien packages pin each other exactly** (`==2.1.0+2f.np2`), so pip
  cannot mix in PyPI's `linien-common` 2.1.0, which needs SciPy and NumPy < 2.
  Client and server compare only the part before `+`, so a 2.1.0 client and this
  server still talk to each other.
- The server imports `cma` with its stderr captured. On Red Pitaya OS 2.07, cma's
  optional SciPy and matplotlib come from apt, built for NumPy 1.x, and under
  NumPy 2 their failed import prints a long traceback. cma works without them.

SciPy and pylpsd are needed only to run the tests (`linien-common[dev]`).

## Build

```
uv build --wheel -o dist_np2 ./linien-common
uv build --wheel -o dist_np2 ./linien-server
uv build --wheel -o dist_np2 ./linien-client
uv build --wheel -o dist_np2 ./linien-gui
```

pyrp3: unpack `pyrp3-2.1.0.tar.gz` from PyPI, delete `PKG-INFO` and
`pyrp3.egg-info`, change the two lines above, and run `uv build --sdist`. The board
compiles its small C extension (`monitor.c`) when it installs it.

## Install on the Red Pitaya (OS 2.07)

The OS ships NumPy 2.2.5 in `/usr/local`, built on the board. An earlier install of
stock Linien replaces it with a NumPy 1.26.4 build, which takes about 30 minutes to
compile. pip's cache on the board still holds the OS's 2.2.5 wheel:

```
mkdir -p /root/np2
cp /root/.cache/pip/wheels/76/90/36/abe306e5ff3ddbaa0c25383bf255774ee657a7f06809336990/numpy-2.2.5-cp310-cp310-linux_armv7l.whl /root/np2/
```

(sha256 `6254743c…62fd2d`, 5.9 MB; a copy is kept with the built packages.) Copy
`pyrp3-2.1.0+np2.tar.gz` and the `linien_common` and `linien_server` wheels to
`/root/np2`, then:

```
linien-server stop
pip3 uninstall -y linien-server linien-common pyrp3 pylpsd
pip3 install --no-index /root/np2/numpy-2.2.5-cp310-cp310-linux_armv7l.whl
pip3 install /root/np2/pyrp3-2.1.0+np2.tar.gz \
    /root/np2/linien_common-2.1.0+2f.np2-py3-none-any.whl \
    /root/np2/linien_server-2.1.0+2f.np2-py3-none-any.whl
pip3 check
```

Leave apt's `python3-scipy` (1.8.0) installed: pandas and matplotlib depend on it,
and Linien no longer imports it.

## Speed on the board (Zynq 7010, NumPy 2.2.5)

| Call | Time |
|---|---|
| `correlate`, 4096 x 4096 points (autolock) | 7 ms (the direct sum: 102 ms) |
| `resample`, 16384 -> 4096 points | 12 ms |
| `welch`, 16184 points | 23 ms |
| `lpsd` in `calculate_psd`, 16384 points | 4.2 s (same algorithm as pylpsd) |
