"""Long closed-loop run through the worst-timing path of the gateware.

Cabling: OUT1 -> IN1 (same loopback cable as fast_b_mux_loopback.py).

    python hw_tests/closed_loop_soak.py rp-xxxxxx.local --hours 4

Asks for the board's SSH password (used by linien-client to start the server).

How the loop closes with one cable: chain A runs with demodulation multiplier 0, so
its "demodulator" passes the DC level of IN1 straight through (rotated by the
demodulation phase). Sweep, control and modulation all go to OUT1 with the
modulation amplitude at 0. The error signal therefore takes the normal lock path,
demodulator -> IIR filters -> limit_error_signal -> PID -> limit_fast -> OUT1, which
contains the paths that fail timing at the slow corner (PID integrator about -6.5 ns,
IIR feedback about -4 ns). Chain B demodulates IN1 at 2f through the MUX meanwhile.

Every `--step-s` seconds combined_offset toggles between +/-`--step`, which moves the
lock point and makes the integrator travel. Each acquired frame is logged to CSV.
Flagged events:
  jump       control mean leaves its settled value (outside the settling window)
  spike      peak-to-peak of the error within one frame far above normal
  unlocked   the lock dropped, or the control signal hit a rail
A timing failure in the PID or IIR would show up as jumps or spikes; a clean run
shows none. Run the board warm (no fan, closed box): the slow corner is hot silicon.
"""

import argparse
import csv
import getpass
import pickle
import time
from collections import deque
from datetime import datetime
from pathlib import Path

import numpy as np
from linien_client.connection import LinienClient
from linien_client.device import Device
from linien_common.common import AutolockMode, MHz

SETTINGS = dict(
    mod_channel=0,
    control_channel=0,
    sweep_channel=0,
    modulation_frequency=int(1 * MHz),
    modulation_amplitude=0,
    dual_channel=False,
    pid_only_mode=False,
    pid_on_slow_enabled=False,
    demodulation_multiplier_a=0,  # pass DC: closes the loop through chain A
    demodulation_phase_a=0,
    offset_a=0,
    invert_a=False,
    filter_automatic_a=True,
    fast_b_input=1,  # chain B demodulates IN1 at 2f through the MUX
    demodulation_multiplier_b=2,
    filter_automatic_b=True,
    fetch_additional_signals=True,
    sweep_amplitude=0.5,
    p=50,
    i=5,
    d=0,
    autolock_mode=AutolockMode.SIMPLE,
    autolock_target_position=0,
    combined_offset=0,
)
RAIL = 8000


def apply(c, **values):
    for k, v in values.items():
        getattr(c.parameters, k).value = v
    c.connection.root.write_registers()


def frame(c, last):
    """Next new acquisition as a dict of arrays (waits for new data)."""
    while True:
        raw = c.parameters.to_plot.value
        if raw is not None and raw != last:
            data = pickle.loads(raw)
            if data:
                return raw, data
        time.sleep(0.02)


def lock(c, phase):
    c.connection.root.start_sweep()
    apply(c, demodulation_phase_a=phase, combined_offset=0)
    time.sleep(1)
    c.connection.root.start_lock()
    t0 = time.time()
    last = None
    while time.time() - t0 < 10:
        last, d = frame(c, last)
        if "control_signal" in d:
            time.sleep(1)
            _, d = frame(c, last)
            ctrl, err = np.mean(d["control_signal"]), np.mean(d["error_signal"])
            return abs(ctrl) < RAIL and abs(err) < 200, ctrl, err
    return False, None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("host")
    ap.add_argument("--user", default="root")
    ap.add_argument("--hours", type=float, default=4)
    ap.add_argument("--step", type=int, default=1500, help="combined_offset step")
    ap.add_argument("--step-s", type=float, default=30, help="seconds per step")
    ap.add_argument("--settle-s", type=float, default=3, help="ignored after a step")
    ap.add_argument("--out", default=None, help="CSV path")
    args = ap.parse_args()

    out = Path(args.out or f"soak_{datetime.now():%Y%m%d_%H%M%S}.csv")
    dev = Device(host=args.host, username=args.user, password=getpass.getpass())
    c = LinienClient(dev)
    c.connect(autostart_server=True, use_parameter_cache=False)
    if c.parameters.lock.value:
        raise SystemExit("The laser is locked; unlock it before running this test.")

    saved = {k: getattr(c.parameters, k).value for k in SETTINGS}
    events = []
    f = None
    try:
        apply(c, **SETTINGS)
        for phase in (0, 180):  # the phase sets the loop sign
            ok, ctrl, err = lock(c, phase)
            print(f"lock with demodulation phase {phase}: control {ctrl}, error {err}"
                  f" -> {'locked' if ok else 'not stable'}")
            if ok:
                break
        else:
            raise SystemExit("Could not lock the loopback; check the cable OUT1 -> IN1.")

        print(f"logging to {out.resolve()}  (Ctrl+C stops early)")
        f = out.open("w", newline="")
        w = csv.writer(f)
        w.writerow(["t", "offset", "err_mean", "err_pp", "ctrl_mean", "ctrl_pp",
                    "sec_mean", "event"])
        end = time.time() + args.hours * 3600
        sign, t_step = 1, time.time()
        apply(c, combined_offset=args.step)
        settled = deque(maxlen=30)  # ctrl means since settling, this step
        pps = deque(maxlen=500)  # error peak-to-peak, recent normal frames
        last, n, t_report = None, 0, time.time()
        while time.time() < end:
            if time.time() - t_step > args.step_s:
                sign = -sign
                apply(c, combined_offset=sign * args.step)
                t_step = time.time()
                settled.clear()
            last, d = frame(c, last)
            n += 1
            t = time.time()
            event = ""
            if "control_signal" not in d:
                event = "unlocked"
                ctrl = err = epp = cpp = sec = float("nan")
            else:
                e, cs = d["error_signal"], d["control_signal"]
                err, epp = float(np.mean(e)), float(np.ptp(e))
                ctrl, cpp = float(np.mean(cs)), float(np.ptp(cs))
                sec = float(np.mean(d.get("secondary_demod_signal", np.nan)))
                if abs(ctrl) > RAIL:
                    event = "unlocked"
                elif t - t_step > args.settle_s:
                    if len(settled) >= 10:
                        med = np.median(settled)
                        mad = np.median(np.abs(np.array(settled) - med)) + 1
                        if abs(ctrl - med) > max(20, 10 * mad):
                            event = "jump"
                    if len(pps) >= 100 and epp > max(50, 5 * np.median(pps)):
                        event = event or "spike"
                    if not event:
                        settled.append(ctrl)
                        pps.append(epp)
            w.writerow([f"{t:.3f}", sign * args.step, f"{err:.1f}", f"{epp:.0f}",
                        f"{ctrl:.1f}", f"{cpp:.0f}", f"{sec:.1f}", event])
            if event:
                events.append((datetime.now(), event, err, ctrl, epp))
                print(f"{datetime.now():%H:%M:%S} {event}: error {err:.1f} (pp {epp:.0f})"
                      f", control {ctrl:.1f}")
                if event == "unlocked":
                    lock(c, c.parameters.demodulation_phase_a.value)
                    t_step = time.time()
                    settled.clear()
            if t - t_report > 600:
                f.flush()
                print(f"{datetime.now():%H:%M:%S} {n} frames, {len(events)} events")
                t_report = t
    except KeyboardInterrupt:
        print("stopped")
    finally:
        if f:
            f.close()
        c.connection.root.start_sweep()
        apply(c, **saved)
        print("sweeping again, parameters restored")
    print(f"\n{len(events)} events")
    for ev in events:
        print(" ", *ev)


if __name__ == "__main__":
    main()
