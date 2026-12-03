"""Hardware check of the fast_b input MUX (2f image) with a loopback cable.

Cabling: OUT1 -> IN1 (ADC A). Nothing else needed; IN2 may stay open.

    python hw_tests/fast_b_mux_loopback.py rp-xxxxxx.local

Asks for the board's SSH password (used by linien-client to start the server).
Changes some parameters while it runs and restores them at the end.

Modulation goes out on OUT1 and comes back on IN1. Both demodulation chains then
see the same sine, chain B through the MUX (fast_b_input = 1):
  1. same settings in both chains  -> chain B equals chain A at every phase
  2. chain B at 2f                  -> chain B close to 0 (a clean sine has no 2f)
  3. fast_b_input = 0               -> monitor_signal is back, secondary signal gone
"""

import argparse
import getpass
import pickle
import time

import numpy as np
from linien_client.connection import LinienClient
from linien_client.device import Device
from linien_common.common import MHz, Vpp

SETTINGS = dict(
    mod_channel=0,  # modulation on OUT1
    sweep_channel=1,  # sweep on OUT2, so the loopback carries only the sine
    modulation_frequency=int(1 * MHz),
    modulation_amplitude=int(0.5 * Vpp),
    dual_channel=False,
    pid_only_mode=False,
    fetch_additional_signals=True,
    demodulation_multiplier_a=1,
    demodulation_multiplier_b=1,
    filter_automatic_a=True,
    filter_automatic_b=True,
    offset_a=0,
    offset_b=0,
    invert_a=False,
    invert_b=False,
    fast_b_input=1,
)
PHASES = range(0, 360, 30)


def frames(c, n=8, settle=1.0):
    """Mean of each trace over n new acquisitions."""
    time.sleep(settle)
    acc = {}
    last = None
    while len(next(iter(acc.values()), [])) < n:
        raw = c.parameters.to_plot.value
        if raw is None or raw == last:
            time.sleep(0.05)
            continue
        last = raw
        data = pickle.loads(raw)
        if not data:
            continue
        for k, v in data.items():
            acc.setdefault(k, []).append(float(np.mean(v)))
        time.sleep(0.1)
    return {k: (np.mean(v), np.std(v)) for k, v in acc.items()}


def apply(c, **values):
    for k, v in values.items():
        getattr(c.parameters, k).value = v
    c.connection.root.write_registers()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host")
    ap.add_argument("--user", default="root")
    args = ap.parse_args()
    dev = Device(host=args.host, username=args.user, password=getpass.getpass())
    c = LinienClient(dev)
    c.connect(autostart_server=True, use_parameter_cache=False)

    if c.parameters.lock.value:
        raise SystemExit("The laser is locked; unlock it before running this test.")
    keys = list(SETTINGS) + ["demodulation_phase_a", "demodulation_phase_b"]
    saved = {k: getattr(c.parameters, k).value for k in keys}
    ok = True
    try:
        apply(c, **SETTINGS)
        print(f"server {c.connection.root.get_server_version()}")
        # Discard frames acquired before the new settings took effect (a freshly
        # started server lags most), so the first phase point is not a mix.
        apply(c, demodulation_phase_a=PHASES[0], demodulation_phase_b=PHASES[0])
        frames(c, settle=3.0)

        print("\n1. chain B (via MUX, 1f) vs chain A, same phase")
        print(" phase   A mean     B mean    B-A   (A, B in ADC counts)")
        a_vals, diffs = [], []
        for ph in PHASES:
            apply(c, demodulation_phase_a=ph, demodulation_phase_b=ph)
            f = frames(c)
            a, b = f["error_signal_1"][0], f["secondary_demod_signal"][0]
            a_vals.append(a)
            diffs.append(b - a)
            print(f" {ph:5d} {a:9.1f} {b:10.1f} {b - a:7.1f}")
        span = np.ptp(a_vals)
        worst = np.max(np.abs(diffs))
        pass1 = span > 200 and worst < 0.05 * span
        ok &= pass1
        print(f" A swings {span:.0f} counts over phase; worst |B-A| = {worst:.1f}"
              f" -> {'PASS' if pass1 else 'FAIL'}")

        print("\n2. chain B at 2f (same phase sweep)")
        apply(c, demodulation_multiplier_b=2)
        b2 = []
        for ph in PHASES:
            apply(c, demodulation_phase_b=ph)
            b2.append(frames(c)["secondary_demod_signal"][0])
        worst2 = np.max(np.abs(b2))
        pass2 = worst2 < 0.1 * span / 2
        ok &= pass2
        print(f" max |B(2f)| = {worst2:.1f} counts vs 1f amplitude {span / 2:.0f}"
              f" -> {'PASS' if pass2 else 'FAIL'}")

        print("\n3. fast_b_input = 0 (stock routing)")
        apply(c, fast_b_input=0, demodulation_multiplier_b=1)
        f = frames(c)
        pass3 = "monitor_signal" in f and "secondary_demod_signal" not in f
        ok &= pass3
        print(f" traces: {sorted(f)} -> {'PASS' if pass3 else 'FAIL'}")
    finally:
        apply(c, **saved)
        print("\nparameters restored")
    print("\nALL PASS" if ok else "\nSOME CHECKS FAILED")


if __name__ == "__main__":
    main()
