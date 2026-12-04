"""Classify failing setup paths by where they start.

python classify_failing.py <failing_dir> [<failing_dir> ...]

Each <failing_dir> holds worst_per_endpoint.csv and live_per_endpoint.csv written by
failing_paths.tcl. Prints, per design:
  - failing endpoints, and how many of them also fail from a live (non-CSR) startpoint
  - the live failing endpoints grouped by startpoint and endpoint block
"""

import csv
import re
import sys
from collections import Counter
from pathlib import Path


def block(pin: str) -> str:
    """Coarse functional block from a netlist pin name."""
    name = pin.split("/")[0]
    name = re.sub(r"^linienmodule_", "", name)
    name = re.sub(r"\[\d+\].*$", "", name)  # bus index
    name = re.sub(r"_reg.*$", "", name)
    name = re.sub(r"\d+$", "", name)
    # keep the first two name components, e.g. fast_b_iir / pid_integrator
    parts = name.split("_")
    if parts[0] in ("fast", "scopegen", "logic") and len(parts) > 2:
        return "_".join(parts[:3])
    return "_".join(parts[:2])


# What a failing path can disturb, by the block it starts or ends in. Order matters:
# the first matching pattern wins.
CATEGORIES = [
    # sys reset flop (crg.py: FD driven by ~pll.locked); only toggles at power-up
    ("reset", r"^FD$"),
    # CSR bus: only active while the server reads or writes a register
    ("csr_bus", r"^(csr_adr|csr_dat|csr_we|interface\d+_bank|sys_ack|stb|bus_clk)"),
    ("csr_storage", r"storage_full"),
    # scope / acquisition / housekeeping: affect what is displayed, not the lock
    (
        "display",
        r"^(raw_acquisition|scopegen|red_pitaya|min_status|max_status|xadc|dna|"
        r"state_status|signal_)",
    ),
    ("autolock", r"^autolock"),
    ("sweep_mod", r"^(sweep|mod_)"),
    ("slow_chain", r"^(slow|slowchain)"),
    # the lock path: demodulation, filters, error combination, PID, output limits
    (
        "lock_path",
        r"^(fast_[ab]|mixed|limit_error|pid|limit_fast|chain_[ab]|combined_offset|"
        r"analog|out_offset|control_)",
    ),
]


def category(pin: str) -> str:
    raw = pin.split("/")[0]
    if "storage_full" in raw:
        return "csr_storage"
    b = block(pin)
    for cat, pattern in CATEGORIES:
        if re.search(pattern, b):
            return cat
    return f"other:{b}"


def load(path: Path) -> list[dict]:
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["slack_ns"] = float(r["slack_ns"])
    return rows


def summarise(d: Path) -> None:
    worst = load(d / "worst_per_endpoint.csv")
    live = load(d / "live_per_endpoint.csv")
    print(f"## {d.name}")
    print(f"failing endpoints: {len(worst)}")
    csr_start = sum("storage_full_reg" in r["startpoint"] for r in worst)
    print(f"  worst path starts at a CSR storage register: {csr_start}")
    print(f"endpoints that also fail from a live startpoint: {len(live)}")
    if live:
        print(f"  worst live slack: {min(r['slack_ns'] for r in live):.3f} ns")
    for bound in (-0.5, -1.0, -2.0):
        print(f"  live slack < {bound} ns: {sum(r['slack_ns'] < bound for r in live)}")
    clocks = Counter((r["start_clock"], r["end_clock"]) for r in live)
    print("  live by clock pair:", dict(clocks))
    print("  live by start category -> end category (endpoints, worst slack):")
    cats: dict[tuple, list] = {}
    for r in live:
        key = (category(r["startpoint"]), category(r["endpoint"]))
        cats.setdefault(key, []).append(r["slack_ns"])
    for (s, e), sl in sorted(cats.items(), key=lambda kv: min(kv[1])):
        print(f"    {s:20s} -> {e:20s} {len(sl):6d}  {min(sl):8.3f}")
    print("  lock_path -> lock_path, by block (endpoints, worst slack):")
    groups: dict[tuple, list] = {}
    for r in live:
        if category(r["startpoint"]) == category(r["endpoint"]) == "lock_path":
            key = (block(r["startpoint"]), block(r["endpoint"]))
            groups.setdefault(key, []).append(r["slack_ns"])
    for (s, e), sl in sorted(groups.items(), key=lambda kv: min(kv[1])):
        print(f"    {s:28s} -> {e:28s} {len(sl):6d}  {min(sl):8.3f}")
    print()


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        summarise(Path(arg))
