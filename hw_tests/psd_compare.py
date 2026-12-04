"""Recompute the server's last PSD measurement with the original pylpsd and SciPy.

    python hw_tests/psd_compare.py rp-xxxxxx.local [--out psd_compare.png]

Reads the last complete PSD acquisition (raw signals per decimation) from the
server, without starting a new one or changing parameters. For each decimation it
computes the PSD with linien's own code (linien_common.dsp.welch, the vendored
lpsd) and with scipy.signal.welch / pylpsd.lpsd, prints the largest relative
difference, and plots all curves. Needs scipy, pylpsd and matplotlib on the PC.
"""

import argparse
import getpass
import pickle

import matplotlib.pyplot as plt
import numpy as np
import pylpsd
from linien_client.connection import LinienClient
from linien_client.device import Device
from linien_common.common import PSDAlgorithm
from linien_server.noise_analysis import calculate_psd
from scipy import signal


def reference_psd(sig, fs, algorithm):
    """calculate_psd as in stock Linien 2.1.0 (SciPy and pylpsd)."""
    sig = sig[100:-100].astype(np.float64)
    if algorithm == PSDAlgorithm.WELCH:
        return signal.welch(sig, fs, window="hann", nperseg=256, scaling="density")
    return pylpsd.lpsd(
        sig, fs, window="hann", fmin=fs / len(sig) * 10, fmax=fs / 20.0,
        Jdes=256, Kmin=2, scaling="density",
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host")
    ap.add_argument("--user", default="root")
    ap.add_argument("--out", default="psd_compare.png")
    args = ap.parse_args()
    dev = Device(host=args.host, username=args.user, password=getpass.getpass())
    c = LinienClient(dev)
    c.connect(autostart_server=False, use_parameter_cache=False)

    raw = c.parameters.psd_data_complete.value
    if raw is None:
        raise SystemExit("No complete PSD measurement on the server yet.")
    data = pickle.loads(raw)
    algorithm = PSDAlgorithm(c.parameters.psd_algorithm.value)
    print(f"curve {data['uuid']}, P={data['p']} I={data['i']}, algorithm now set:"
          f" {algorithm.name} (the curve may have used the other one)")

    fig, ax = plt.subplots(figsize=(9, 6))
    for decimation, sig in sorted(data["signals"].items()):
        sig = np.asarray(sig[0])
        fs = 125e6 / 2**decimation
        f_srv, p_srv = data["psds"][decimation]  # as computed on the board
        for alg in PSDAlgorithm:
            f_new, p_new = calculate_psd(sig, fs, alg)
            f_ref, p_ref = reference_psd(sig, fs, alg)
            rel = np.max(np.abs(p_new - p_ref) / np.abs(p_ref))
            match = (len(f_srv) == len(f_new) and np.allclose(np.sqrt(p_new), p_srv))
            print(f" decimation {decimation:2d} {alg.name:5s}: new vs stock max rel diff"
                  f" {rel:.1e}{'  <- board curve' if match else ''}")
            ax.loglog(f_ref, np.sqrt(p_ref), lw=3, alpha=0.35,
                      color="C0" if alg == PSDAlgorithm.WELCH else "C1")
            ax.loglog(f_new, np.sqrt(p_new), lw=0.8, color="k" if match else "0.5")
    ax.set_xlabel("frequency (Hz)")
    ax.set_ylabel("counts / sqrt(Hz)")
    ax.set_title("thick: stock (C0 welch, C1 lpsd); thin: this build (black = board's)")
    fig.savefig(args.out, dpi=120)
    print(f"plot: {args.out}")


if __name__ == "__main__":
    main()
