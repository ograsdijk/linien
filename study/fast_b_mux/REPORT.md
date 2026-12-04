# Timing impact of a runtime input MUX on `fast_b`

> **What this branch holds.** The scripts, the patch, each results set's `summary.md`/`summary.json`, the CSR maps and the synthesis reports. The per-run post-route reports (`results*/<variant>/<run>/`, including `analysis/path_*.rpt`), the Vivado logs and the bitstreams (about 66 MB) are not committed; `run_comparison.ps1` regenerates them.

Linien `v2.1.0`, target `xc7z010-clg400-1` (Red Pitaya STEMlab 125-14), Vivado 2026.1 on Windows, 2 December 2026. Every timing number in this report comes from post-route static timing analysis of builds that completed.

## Summary

- **The MUX adds no clock cycle.** It is one combinational `assign` in front of `fast_b`. The RTL tests check this cycle by cycle against the unmodified v2.1.0 design, and a deliberately registered MUX fails five of the seven tests.
- **Its cost is about one LUT level on `fast_b`'s input path:**
  - +1 logic level on ADC B → `fast_b`, the default selection
  - +37 LUTs after synthesis, +156 LUTs after implementation (+1%)
  - +1 flip-flop (the select bit)
  - +21 slices
  - no change in DSP or BRAM use
- **The primary feedback path is not measurably affected.** Every `fast_a` and PID path's slack changes by less than the run-to-run spread of the original design, and the averages actually move slightly positive. No new unconstrained paths or `check_timing` items appear, and there are no hold violations.
- **The baseline does not meet timing.** Unmodified Linien misses its 125 MHz system clock by about 7 ns, with about 10,000 failing endpoints, in every run. On the worst PID path the logic delay alone (8.6–9.3 ns) is longer than the clock period, so no tool setting can fix it. The design also fills 99% of the slices, so whether a given directive places at all is close to a coin flip.
- **The new ADC A → `fast_b` path fails setup by 2.3–4.0 ns,** just as the existing ADC A → `fast_a` path already does (−0.9 to −3.0 ns). The ADC A capture registers are placed next to the PID, far from both demodulators.

**Recommendation:** accept the MUX as no regression against the original. It is no worse than what the design already does. Treat any image from this design, with or without the MUX, as **timing-violating**, and don't rely on it as timing-clean. If the second-harmonic path goes ahead, duplicate the ADC A capture register for the MUX input (see *Follow-up*). That shortens the new path without adding latency.

## What was changed

[`patch/fast_b_input_mux.patch`](patch/fast_b_input_mux.patch) changes only `gateware/linien_module.py`:

```python
# after cross_connect(), before the CSR banks are built
self.fast_b.input_select = CSRStorage(1)          # reset 0
...
self.fast_b.adc.eq(Mux(self.fast_b.input_select.storage,
                       self.analog.adc_a, self.analog.adc_b))
```

- `fast_a`, the PID input, `FastChain` and everything else are unchanged.
- The generated Verilog is exactly one combinational assign:
  `assign linienmodule_fast_b_adc = (linienmodule_input_select_storage ? linienmodule_analog_adc_a : linienmodule_analog_adc_b);`
- **CSR addresses:** misoc orders a bank's CSRs by creation time, and `cross_connect()` adds CSRs to `fast_b` after its constructor runs. Creating the select CSR after `cross_connect()` therefore appends it to the end of the `fast_b` bank. The diff of the generated `csrmap.py` (in `results/{original,modified}/csrmap.py`) is a single added line: `'fast_b_input_select': (1, 0x094, 1, True)`. **No existing address moved.** A first attempt that created the CSR inside `FastChain` shifted 11 `fast_b` addresses, so that approach was dropped.
- The new CSR needs a server-side `csrmap.py` that knows about it. The old server keeps working because it never writes the new register, so the MUX stays at its reset value of 0 (ADC B).

## RTL verification

[`tests/test_fast_b_input_mux.py`](../../tests/test_fast_b_input_mux.py) simulates the **real** `LinienModule` in Migen. Vivado primitives (`Instance`, `Tristate`) are replaced by empty stubs. The reference is the unmodified v2.1.0 gateware: the test exports it with `git archive`, imports it under a separate package name, and simulates it **in the same simulation, with the same random ADC words**. Modulation and the demodulators run during the simulation.

| test | checks |
|---|---|
| `test_csr_default_is_adc_b` | the select CSR is 1 bit with reset value 0 |
| `test_csr_appended_last_in_fast_b_bank` | the new CSR is last in the `fast_b` bank, and `fast_a` has none |
| `test_default_selection_matches_original[None/0]` | CSR never written, or written 0: `fast_b.adc` = ADC B, and `fast_a`/`fast_b` outputs, PID input, PID output and both DACs are identical to v2.1.0 every cycle |
| `test_select_adc_a_routes_adc_a_without_latency[pid_only_mode 0/1]` | select = 1: `fast_b.adc` = ADC A in the same cycle; `fast_b` outputs equal `fast_a` outputs in the same cycle, so no register was added; the primary path is identical to v2.1.0 |
| `test_switching_takes_effect_in_the_same_cycle` | toggling the select changes `fast_b.adc` as soon as the CSR register updates |

**Results:**
- All 7 tests pass, and the whole suite passes (33 tests).
- **Mutation check:** making the MUX registered (`self.sync`) fails 5 of the 7 tests, so the tests do detect one cycle of added latency.
- **Limitation:** the PID output stays constant in these simulations, because the PID only runs while a lock is active. The PID *input*, the demodulator outputs and the DACs all vary and are compared.
- In the full design, testbench writes must target `storage_full`, not `storage`. The CSR bank drives `storage` combinationally, so a write to `storage` is silently overwritten.

## Build flow

- [`scripts/gen_sources.py`](scripts/gen_sources.py) runs Migen only. It writes `top.v`, `top.xdc` and `csrmap.py` for a given gateware tree, and never touches `linien-server/`.
- [`scripts/vivado_flow.tcl`](scripts/vivado_flow.tcl) has two modes:
  - `synth`: one synthesis per variant, saved as `synth.dcp`.
  - `impl`: implementation from that `synth.dcp` with a named directive set. It mirrors upstream's Migen flow (`opt_design`, `place_design`, `phys_opt_design -directive AddRetime`, `route_design`, `phys_opt_design`), adds the named directives, and writes the reports.
- [`scripts/analyze_paths.tcl`](scripts/analyze_paths.tcl) extracts path groups from the routed checkpoint, along with ADC fan-out and placement.
- [`scripts/collect.py`](scripts/collect.py) builds `results/summary.md` and `summary.json`.
- [`run_comparison.ps1`](run_comparison.ps1) runs all of the above end to end: tests, both variants, every run, the analysis, and the copy into `results/`.

Both variants use the same Vivado build (2026.1, SW Build 6511674), part, XDC and flow.

### Deviation from upstream: directive sets

The upstream default flow does **not place** v2.1.0 on Vivado 2026.1: it needs 2,262 slices and 1,954 are available. Upstream ships images built with Vivado **2020.2**, which this machine doesn't have. I tried eight directive sets on both variants:

| run (opt / place / route directives) | original | modified |
|---|---|---|
| `r1_default` (upstream flow) | **fails to place** | placed |
| `r2_explore` (Explore ×3) | **fails to place** | placed |
| `r3_extratiming` (– / ExtraTimingOpt / AggressiveExplore) | placed | **fails to place** |
| `x_optarea` (ExploreArea / – / –) | placed | placed |
| `x_optarea_spread` (ExploreArea / AltSpreadLogic_high / –) | placed | placed |
| `x_optarea_extratiming` (ExploreArea / ExtraTimingOpt / AggressiveExplore) | placed | placed |
| `x_optarea_netdelay` (ExploreArea / ExtraNetDelay_high / –) | fails to place | fails to place |
| `x_optarea_spreadmed` (ExploreArea / AltSpreadLogic_medium / –) | fails to place | placed |

Which directive sets place has nothing to do with the MUX: the modified design placed in more of them (6 of 8) than the original (4 of 8). The comparison below uses the **three sets that placed for both**: `x_optarea`, `x_optarea_spread` and `x_optarea_extratiming`. Each variant was synthesised once, and its three runs differ only in placement and routing, which gives the run-to-run spread.

## Endpoints in the routed netlist

These names come from querying `all_fanout` on the routed checkpoints, not from the RTL:

| role | netlist cells |
|---|---|
| ADC capture registers | `linienmodule_analog_adca_reg[2..15]`, `linienmodule_analog_adcb_reg[2..15]`: fabric FDREs, **not IOB-packed** (upstream has `IOB TRUE` commented out) |
| first registered stage of `fast_a` | `linienmodule_fast_a_cordic*` (demodulator CORDIC; worst endpoint `fast_a_cordic17_reg[16]`) |
| first registered stage of `fast_b` | `linienmodule_fast_b_cordic*` (worst endpoint `fast_b_cordic17_reg[16]`) |
| PID, fed by ADC A in `pid_only_mode` | `linienmodule_pid_int_reg_reg[*]`, `linienmodule_pid_pid_sum_reg[*]`, plus a DSP48E1 |
| MUX select | `linienmodule_input_select_storage_full_reg` (the Verilog name lost its `fast_b_` prefix; the CSR map name is `fast_b_input_select`) |
| other ADC A loads | `fast_a_dx/dy`, `fast_b_dx/dy` (cross-connect), `scopegen_adc_*`, `min/max_status*` |

## Results: means over 3 runs, with [min, max]

The system clock is `clk_2`, the PLL's CLKOUT2 at 125 MHz (8 ns). All setup failures are in this clock. `clk_1` (250 MHz) and `clk_fpga_0` meet timing.

### Whole design

| metric | original | modified | Δ mean |
|---|---|---|---|
| WNS (ns) | −7.43 [−8.28, −6.94] | −7.04 [−7.12, −7.00] | +0.39 |
| TNS (ns) | −24,692 [−31,032, −21,292] | −20,984 [−25,540, −17,386] | +3,708 |
| setup failing endpoints | 10,651 [8,842, 12,350] | 10,653 [8,969, 12,488] | +2 |
| WHS (ns) | 0.025 [0.025, 0.026] | 0.023 [0.017, 0.028] | −0.002 |
| THS (ns) / hold failing endpoints | 0 / 0 | 0 / 0 | – |
| LUT (post-route) | 15,525 | 15,681 | +156 (+1.0%) |
| LUT (post-synthesis) | 16,150 | 16,187 | +37 |
| FF | 12,458 | 12,469 | +11 |
| Slices (of 4,400) | 4,361 (99.1%) | 4,382 (99.6%) | +21 |
| DSP48E1 | 80 / 80 | 80 / 80 | 0 |
| BRAM tiles | 35 / 60 | 35 / 60 | 0 |
| `check_timing`: no_clock / unconstrained_internal_endpoints / no_input_delay / no_output_delay | 192 / 253 / 44 / 46 | 192 / 253 / 44 / 46 | **identical** |

### Path groups: worst path per group

Each cell gives the setup slack, then the data path delay split into logic + route, then the number of logic levels.

| path | original | modified |
|---|---|---|
| **ADC A → `fast_a` first stage** | −2.57 [−3.00, −1.80]; ~10.4 ns (2.6 logic + 7.8 route); 5–7 levels | −1.57 [−1.96, −0.93]; ~9.5 ns (2.4 logic + 7.1 route); 4–7 levels |
| **ADC B → `fast_b` first stage** | −0.18 [−1.46, +1.71]; logic 2.29–2.61 ns; 5–7 levels | +0.57 [+0.22, +0.94]; logic 2.46–2.53 ns; **6–8 levels (+1, the MUX LUT)** |
| **ADC A → `fast_b` first stage** (new) | no path | −3.08 [−3.99, −2.35]; 10.2–11.8 ns (2.4–3.1 logic + 7.1–9.0 route); 7 levels |
| **select → `fast_b` first stage** (new) | – | −1.11 [−1.34, −0.70]; 8.7–9.2 ns (2.5–3.0 logic + 6.2–6.3 route) |
| ADC A → PID (`pid_only_mode`) | −6.70 [−8.04, −5.95]; logic 8.8–9.0 ns, 18–21 levels | −6.23 [−6.35, −6.11]; logic 8.6–8.7 ns, 19–20 levels |
| any → PID | −7.09 [−8.28, −6.46] | −6.79 [−7.09, −6.55] |
| any → error-signal limiter | −7.20 [−7.80, −6.79] | −7.02 [−7.12, −6.95] |
| from `fast_a` (any endpoint) | −7.19 [−7.80, −6.76] | −6.80 [−6.86, −6.69] |
| from `fast_b` (any endpoint) | −6.91 [−7.46, −6.55] | −7.00 [−7.07, −6.93] |

**Hold slack:** worst-path hold slack is positive in every group for both variants. The smallest is 0.017 ns, between two registers inside `fast_b`'s IIR filter (`fast_b_iir0_z0r1_reg` → `fast_b_iir0_zr3_reg`), not on the MUX path. ADC → first stage hold slack is 0.4–2.1 ns in both variants.

Detailed `report_timing` output for every group and run is in `results/<variant>/<run>/analysis/path_*.rpt`.

### ADC fan-out and placement

| | original | modified |
|---|---|---|
| ADC A Q-net fan-out per bit | 19–21 | 22–24 (+1 to +3: the MUX LUT inputs) |
| ADC B Q-net fan-out per bit | 19–21 | 2–3 (fast_b, cross-connect and scope now take ADC B through the MUX/`x` logic) |
| ADC A register location (slice Y) | 78–88 | 66–90 |
| `fast_a` / `fast_b` CORDIC location (slice Y) | 0–27 / 14–45 | 1–31 / 0–44 |
| PID flip-flops (slice Y) | 0–99, mostly 55–99 | 42–99 |

In both variants the placer puts the ADC A capture registers next to the PID, at the top of the device. That PID area holds the design's most critical paths, and the placer pulls ADC A's registers toward it, leaving 7–9 ns of routing to the demodulators at the bottom. This is why ADC A → `fast_a` already fails in the original, and why the new ADC A → `fast_b` path fails by a similar amount. Adding the MUX did not move the ADC A registers away from the PID region.

## Propagation delay vs clock latency

- **Clock latency: zero cycles.** The RTL contains no new register, which the generated Verilog confirms. The simulation shows `fast_b.adc` = selected ADC in the same cycle, and `fast_b` outputs equal `fast_a` outputs in the same cycle when both chains see ADC A.
- **Extra combinational delay: one LUT level** on the capture-register → CORDIC path. Comparing ADC B → `fast_b` across runs shows +1 logic level and about 0.0–0.2 ns more logic delay. Routing on these paths varies by several ns between runs, so the slack difference is dominated by placement, not by the LUT itself. The modified runs even had *better* ADC B → `fast_b` slack on average (+0.57 vs −0.18 ns).

## Effect on the primary feedback path

The `fast_a` demodulator, `fast_a` → limiter → mixing → error limiter → PID, and ADC A → PID all show modified-variant slacks inside the original's run-to-run range. The means moved slightly positive, by +0.2 to +1.0 ns. The extra ADC A load (+1 to +3 per bit) did not degrade them measurably. The original's spread on the PID path alone is 1.8 ns (−8.28 to −6.46), larger than any difference between the variants.

## Are the baseline violations a problem?

Three follow-up checks on the routed designs, all offline. Scripts: `scripts/failing_paths.tcl` and `scripts/classify_failing.py`. Results: `results_v2020.2/`.

**1. Where the failing paths start** (`x_optarea`, 2026.1, worst failing path per endpoint). Settings registers (CSR storage) start almost none of them: in the original, 10,746 of the 10,762 failing endpoints also fail from a register that changes during operation. Sorted by what the paths can disturb:

| start → end | endpoints | worst slack | matters? |
|---|---:|---:|---|
| CSR bus → CSR storage and others | ~4,000 | −4.8 ns | only during a register write |
| sys reset flop → everything | ~2,850 | −3.3 ns | only once, at power-up |
| scope/raw acquisition → scope/raw acquisition | 913 | −7.1 ns | displayed data only |
| **lock path → lock path** | **2,711** | **−6.5 ns** | **yes, every clock cycle** |
| autolock → autolock, GPIO | 64 | −5.7 ns | during autolock |

The lock-path violations are real per-cycle paths. These figures are with the boards' actual mode fixed by case analysis (`dual_channel = 0`, `pid_only_mode = 0`, `single` mode in `failing_paths.tcl`), which removes only the dual-channel multiplier path:
- error-signal limiter → PID integrator: −6.5 ns (21 logic levels, 14.4 ns of data path)
- error-signal limiter → PID P/D: −5.2 ns
- the demodulation IIR filters' feedback (`fast_{a,b}_iir{0,1}`, about 500 endpoints each): −4.1 to −4.3 ns
- PID → output limiters: −4.2 to −4.5 ns

The IIRs are in `pipelined` mode, and the PID integrator multiplies and accumulates in a single cycle (`gateware/logic/iir.py`, `pid.py`), so none of these are multicycle paths in disguise.

**2. Fast process corner** (`single+fast` mode). Both variants meet setup with **zero** failing endpoints: worst slack +1.26 ns (original) and +0.71 ns (modified). Hold is still met (+0.026 / +0.017 ns). The PID integrator path is 6.3 ns at the fast corner against 14.4 ns at the slow one. Real silicon lies between the two corners, so whether a board computes the PID correctly depends on the individual chip, its supply voltage and its temperature. Static timing cannot say where a given board falls.

**3. Vivado 2020.2,** the version upstream builds its images with (`gateware/build_fpga_image.sh`). Same sources, same flow script, run via `run_comparison.ps1 -Out _v2020.2`:
- **The 2026.1 picture is unchanged.** WNS is −6.7 to −7.6 ns (original) and −7.7 to −7.8 ns (modified), with 9,100–12,600 failing endpoints. The PID integrator path is again about 14.4 ns, and hold is met.
- **With today's Migen (0.10.0) and misoc, upstream's default flow (`r1_default`) does not place v2.1.0 under 2020.2 either.** It needs 2,090 slices where 1,946 are free (2,289 for the modified design).

**4. The toolchain of the shipped image.** The deployed `gateware.bin` was last built on 7 July 2023 (commit `ed2114f`). The later gateware changes up to v2.1.0 are cosmetic. Upstream pins no Migen or misoc version. In July 2023 `pip install migen` gave 0.9.2, which needs Python ≤ 3.10, and misoc's tip was `6d48ce7` (30 May 2023). With that environment (`scripts/requirements_2023.txt`, Python 3.10), 2020.2 and `run_comparison.ps1 -Out _2023 -GenPython ...`, results in `results_2023/`:
- **The generated Verilog** has the same length and the same CSR map as with Migen 0.10.0. The differences are signal names (for example `interface0_adr` vs `interface0_bank_bus_adr`).
- **v2.1.0 now places with upstream's default flow:** WNS −7.21 ns, 11,067 failing endpoints, PID path −6.7 ns. This is the first build here that matches upstream's recipe. Its bitstream is not byte-identical to the shipped one (about 30% of the bytes differ), which fits a different OS. **So the shipped image almost certainly carries the same violations.**
- **The modified design still does not place with the default flow** (2,283 slices for 1,951). It does place with all three `x_optarea*` sets: WNS −7.49 to −7.64 ns.
- **Netlist names alone decide whether the design fits.** With the logic unchanged, renaming signals moved the stock design from not placing to placing. This is how close to full the device is.

**5. Vivado 2026.2** (current Migen 0.10.0 / misoc `98227d9`; `run_comparison.ps1 -Out _v2026.2`, results in `results_v2026.2/`):
- **The default flow does not fit either design:** 2,338 slices needed (original), 2,391 (modified).
- **`r3_extratiming`** fits the original (WNS −7.11 ns) but not the modified design (2,219 slices).
- **`r2_explore`** fits both: WNS −7.00 ns (original) and −6.86 ns (modified), with 9,403 and 8,467 failing endpoints. The PID path is −6.5 / −6.7 ns. That is the same range as every other toolchain.
- **All `x_optarea*` sets hang in 2026.2,** in `opt_design -directive ExploreArea`, phase 8 (Resynthesis). It used under 1 CPU minute in 35+ minutes, and also hung when run alone. On 2026.1 that phase takes 44 s. The runs were stopped, so there are no results for them.

**Conclusion.** The violations are not a Vivado 2026.1 artefact, and they are not limited to harmless settings or reset paths. Linien's lock path is designed beyond what this FPGA guarantees at 125 MHz. That it works in practice is presumably because real chips at lab temperature are much faster than the worst-case corner; this was not measured. The MUX image is no worse in this respect than the stock one. The open question is margin, and only hardware can answer that:
- run the stock and MUX images on the same spare board
- compare the error and control signals for glitches over long recordings
- repeat with the board warm (the XADC temperature is readable through Linien)

The real fix is to pipeline the PID multiply-accumulate and the IIR stages. That adds latency and changes loop behaviour, so it is a separate project.

## Caveats

- **The toolchain differs from upstream's release builds.** The main results are 2026.1 builds with non-default directives. The 2020.2 runs (see above) show the same violations. With the July 2023 Migen/misoc, the stock design places with upstream's own flow, but the result is not byte-identical to the deployed image. The comparison between the variants is like-for-like.
- **The baseline violates timing.** About 10,000 endpoints fail, by up to 8 ns, in both 2026.1 and 2020.2 builds. Do not load the bitstreams in `results/` onto a board as anything other than an experiment. They are study artifacts, built with the same violations as the original.
- **ADC inputs are unconstrained at the pins.** There is no `set_input_delay` (44 `no_input_delay` ports, identical in both variants), so pin → capture-register timing is not analysed. This is upstream's setup and unchanged by the patch.
- **Not done:** post-route SDF timing simulation, dropped in favour of static timing analysis.

## Follow-up for the second-harmonic work

The cheapest timing fix that adds **no latency** is to give the MUX its own copy of the ADC A capture register. Keep `adc_a` for `fast_a` and the PID, and add `adc_a_fb = Signal.like(...)` registered from the same pins in the same cycle, with `DONT_TOUCH`/`KEEP` so it isn't merged. Vivado can then place it next to `fast_b`. Pin-level IOB packing (`IOB TRUE`) would fix the placement of both capture registers and is worth trying at the same time. If lock detection can tolerate one cycle, a pipeline register after the MUX is simpler still.

## Files

```
study/fast_b_mux/
  REPORT.md                       this report
  run_comparison.ps1              full reproduction
  patch/fast_b_input_mux.patch    gateware diff against v2.1.0
  scripts/                        gen_sources.py, vivado_flow.tcl, analyze_paths.tcl, write_bit.tcl, collect.py
  results/summary.md|json         all numbers per run
  results/original|modified/
      csrmap.py                   generated CSR map
      linien_<variant>.bit        bitstream (x_optarea run)
      gateware_<variant>.bin      Linien-format image (bit2bin, flip=True)
      synth/                      post-synthesis reports and log
      <run>/                      timing_summary*.rpt, utilization*.rpt, check_timing.rpt,
                                  clock_interaction.rpt, route_status.rpt, drc.rpt,
                                  methodology.rpt, vivado.log, analysis/ (paths.csv, path_*.rpt,
                                  adc_fanout.txt, placement.txt)
  work/                           Vivado checkpoints and scratch (git-ignored, ~130 MB)
tests/test_fast_b_input_mux.py    RTL tests
```

**Reproduce.** `run_comparison.ps1` was run end to end from an empty `work/`. It reproduced `results/summary.md` byte for byte and gave identical bitstream CRCs (original `8fe74950`, modified `e7a42bde`).

```powershell
cd C:\Users\ogras\Documents\GitHub\linien
uv venv -p 3.12 .venv
uv pip install -p .venv\Scripts\python.exe pytest pytest-plt migen "git+https://github.com/m-labs/misoc" ./linien-common ./linien-server
pwsh -File study\fast_b_mux\run_comparison.ps1
```
