# 2f gateware image: build record

`linien-server` version `2.1.0+2f` is stock Linien v2.1.0 plus

- a runtime input MUX in front of the second fast chain (`fast_b_input_select`,
  0 = ANALOG IN 1 as in stock Linien, 1 = ANALOG IN 0), and
- server support for demodulating ANALOG IN 0 a second time in chain B
  (parameter `fast_b_input`, e.g. at 2f via `demodulation_multiplier_b = 2`).

The bundled `linien-server/linien_server/gateware.bin` contains the MUX. At start the
server writes `fast_b_input_select` and reads it back; if the loaded image has no MUX
(stock gateware) it logs a warning and refuses `fast_b_input = 1`.

Clients stay stock Linien 2.1.0: the version check compares only the part before `+`.

## Toolchain

| | |
|---|---|
| Vivado | 2026.2 (Windows 11), part xc7z010-clg400-1 |
| Python | 3.12 |
| Migen | 0.10.0 |
| misoc | `98227d90be73ead8b797eca74da7c58d0c18f378` (git, m-labs/misoc) |
| Flow | `vivado_flow.tcl`: upstream Migen flow with `-directive Explore` on `opt_design`, `place_design` and `route_design` |

Vivado results are reproducible only with the same Vivado version, inputs and OS.
With these settings the design fits; with Vivado's default directives it does not
(more slices than the xc7z010 has). The area-optimising `opt_design -directive
ExploreArea` hangs in Vivado 2026.2; on 2026.1 it works.

## Timing

The image does not meet timing at the slow (worst-case) corner, exactly like the
stock v2.1.0 image shipped upstream: worst setup slack about -7 ns, mostly in the PID
integrator path. All directive sets and Vivado versions tried (2020.2, 2026.1,
2026.2, and the July 2023 Migen/misoc that upstream used) give the same picture, and
the fast corner passes. See `reports/` for this build. Test on a spare board before
relying on it.

## Rebuild

```powershell
pwsh -File gateware\build_2f\build.ps1
```

Generates the Verilog, checks that the generated CSR map equals
`linien-server/linien_server/csrmap.py`, runs Vivado, writes `gateware.bin` into
`linien-server/linien_server/` and copies the timing/utilization reports to `reports/`.

## Install on a board

On a PC with this branch checked out (gateware.bin is in Git LFS; `git lfs pull` first):

```powershell
python -m build --wheel linien-server
```

Copy `linien-server/dist/linien_server-2.1.0+2f-py3-none-any.whl` to the Red Pitaya,
then on the board:

```sh
linien-server stop
pip3 install ./linien_server-2.1.0+2f-py3-none-any.whl
linien-server start
```

`linien-common==2.1.0` comes from PyPI as usual. To go back to stock Linien:
`pip3 install --force-reinstall linien-server==2.1.0` and restart.
