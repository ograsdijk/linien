"""Collect Vivado reports of the fast_b MUX study into summary tables.

python collect.py <results_dir>

<results_dir>/<variant>/<run>/ must contain timing_summary_short.rpt, utilization.rpt,
check_timing.rpt and analysis/paths.csv (from analyze_paths.tcl).
Writes <results_dir>/summary.json and <results_dir>/summary.md.
"""

import csv
import json
import re
import sys
from pathlib import Path

VARIANTS = ("original", "modified")
RUNS = ("x_optarea", "x_optarea_spread", "x_optarea_extratiming")


def design_timing(rpt):
    text = rpt.read_text()
    # first numeric row after the "Design Timing Summary" header
    sec = text.split("Design Timing Summary", 1)[1]
    row = next(
        line for line in sec.splitlines() if re.match(r"^\s+-?\d+\.\d+\s", line)
    )
    v = row.split()
    keys = ["WNS", "TNS", "TNS_fail", "TNS_total", "WHS", "THS", "THS_fail",
            "THS_total", "WPWS", "TPWS", "TPWS_fail", "TPWS_total"]
    out = dict(zip(keys, (float(x) if "." in x else int(x) for x in v)))
    m = re.search(r"^\s+clk_2\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(\d+)", text, re.M)
    if m:
        out["clk_2_WNS"], out["clk_2_TNS"], out["clk_2_fail"] = (
            float(m[1]), float(m[2]), int(m[3]))
    return out


def utilization(rpt):
    text = rpt.read_text()
    out = {}
    for label, key in [("Slice LUTs", "LUT"), ("Slice Registers", "FF"),
                       ("DSPs", "DSP"), ("Block RAM Tile", "BRAM"), ("Slice", "Slice")]:
        m = re.search(r"^\|\s+" + re.escape(label) + r"\*?\s+\|\s+([\d.]+)\s+\|", text, re.M)
        if m:
            out[key] = float(m[1])
    return out


def check_timing(rpt):
    text = rpt.read_text()
    out = {}
    for m in re.finditer(r"^(\d+)\.\s+checking (\w+) \((\d+)\)", text, re.M):
        out[m[2]] = int(m[3])
    return out


def paths(csv_path):
    rows = {}
    with open(csv_path) as f:
        for r in csv.DictReader(f):
            rows[(r["group"], r["delay_type"])] = r
    return rows


def main():
    root = Path(sys.argv[1])
    runs = sys.argv[2:] or RUNS
    data = {}
    for var in VARIANTS:
        for run in runs:
            d = root / var / run
            if not (d / "timing_summary_short.rpt").exists():
                continue
            data[f"{var}/{run}"] = {
                "timing": design_timing(d / "timing_summary_short.rpt"),
                "util": utilization(d / "utilization.rpt"),
                "check_timing": check_timing(d / "check_timing.rpt"),
                "paths": {f"{g}|{t}": r for (g, t), r in paths(d / "analysis" / "paths.csv").items()},
            }
    (root / "summary.json").write_text(json.dumps(data, indent=1))

    keys = list(data)
    lines = []

    def table(title, rows):
        lines.append(f"### {title}\n")
        lines.append("| metric | " + " | ".join(keys) + " |")
        lines.append("|---|" + "---|" * len(keys))
        for label, fn in rows:
            vals = []
            for k in keys:
                try:
                    v = fn(data[k])
                except (KeyError, ValueError, TypeError):
                    v = ""
                vals.append("" if v in (None, "") else str(v))
            lines.append(f"| {label} | " + " | ".join(vals) + " |")
        lines.append("")

    table("Design timing", [
        ("WNS (ns)", lambda x: x["timing"]["WNS"]),
        ("TNS (ns)", lambda x: x["timing"]["TNS"]),
        ("setup failing endpoints", lambda x: x["timing"]["TNS_fail"]),
        ("WHS (ns)", lambda x: x["timing"]["WHS"]),
        ("THS (ns)", lambda x: x["timing"]["THS"]),
        ("hold failing endpoints", lambda x: x["timing"]["THS_fail"]),
    ])
    table("Utilization", [(k, lambda x, k=k: x["util"].get(k)) for k in ("LUT", "FF", "DSP", "BRAM", "Slice")])
    ct_keys = sorted({c for v in data.values() for c in v["check_timing"]})
    table("check_timing", [(k, lambda x, k=k: x["check_timing"].get(k)) for k in ct_keys])

    groups = ["adcA_to_fastA_first", "adcA_to_fastB_first", "adcB_to_fastB_first",
              "select_to_fastB_first", "adcA_to_pid", "any_to_pid",
              "any_to_limit_error_signal", "fastA_to_any", "fastB_to_any"]
    for g in groups:
        rows = []
        for t, tl in (("max", "setup"), ("min", "hold")):
            rows.append((f"{tl} slack (ns)", lambda x, g=g, t=t: x["paths"][f"{g}|{t}"]["slack_ns"] or x["paths"][f"{g}|{t}"]["status"]))
        rows += [
            ("setup datapath (ns)", lambda x, g=g: x["paths"][f"{g}|max"]["datapath_ns"]),
            ("setup logic (ns)", lambda x, g=g: x["paths"][f"{g}|max"]["logic_ns"]),
            ("setup route (ns)", lambda x, g=g: x["paths"][f"{g}|max"]["route_ns"]),
            ("logic levels", lambda x, g=g: x["paths"][f"{g}|max"]["logic_levels"]),
            ("setup endpoint", lambda x, g=g: x["paths"][f"{g}|max"]["endpoint"]),
        ]
        table(f"Path group `{g}`", rows)

    (root / "summary.md").write_text("\n".join(lines))
    print(f"wrote {root / 'summary.md'} ({len(keys)} runs)")


if __name__ == "__main__":
    main()
