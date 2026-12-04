# Hardware tests of the 2f image

`fast_b_mux_loopback.py` and `closed_loop_soak.py` need one loopback cable, OUT1 -> IN1, and ask for the board's
SSH password (linien-client uses it to start the server). They change parameters
while running and restore them at the end. Do not run them on a board that locks a
laser. `psd_compare.py` only reads the server's last noise measurement and changes
nothing, so it is safe on a locked board; it needs scipy, pylpsd and matplotlib on
the PC.

| Script | What it checks | Time |
|---|---|---|
| `fast_b_mux_loopback.py` | fast_b input MUX: chain B through the MUX equals chain A, 2f reads ~0, `fast_b_input = 0` restores stock routing | 2 min |
| `closed_loop_soak.py` | closed loop through the worst-timing path (demodulator -> IIR -> limit -> PID integrator -> OUT1), lock point stepped every 30 s; flags jumps, spikes, unlocks | hours |
| `psd_compare.py` | noise spectra: recomputes the server's last PSD measurement with this build's code and with stock SciPy/pylpsd, prints the largest relative difference per decimation, and plots both | 1 min |

## Results

Board rp-f0fd8e, Red Pitaya OS 2.07, linien-server 2.1.0+2f (gateware sha256
3b0f8142…), 2026-12-03.

**MUX loopback: all pass.** Over a full turn of demodulation phase (1 MHz, 0.5 Vpp),
chain B matched chain A within 0.1 counts while A swung +/-747 counts; chain B at 2f
read at most 2.1 counts; `fast_b_input = 0` gave the stock trace set.

**Closed-loop soak: 0 events in 2.26 h** (51,498 frames, 270 lock-point steps of
+/-1500 counts, P = 50, I = 5), FPGA die temperature 76.4–81.7 °C. Settled control
output -1682 (range -1683…-1679) and +1945 (range +1941…+1946) for the two lock
points; error mean -0.3 counts, always within -6.3…+5.0; per-frame peak-to-peak at
most 12 counts (error) and 1 count (control).

**GUI 2.1.0+2f (858fe40), by hand:** the "demodulate FAST IN 1 in chain B" checkbox
appears, the Channel 2 spectroscopy tab unlocks with it, the "chain B (1f)" trace lies
on the error signal with equal settings, "chain B (2f)" drops to about zero, and
unticking restores the monitor trace and labels. With bf1624b, Channel 2 at "DC"
(phase 0) shows the unmodulated IN1 level (the sweep ramp, with the sweep on OUT1) as
"chain B (DC)".

**Signal-history fix (232c079), 15 min soak:** 0 events; the server delivered a
steady 1,004–1,009 frames/min for the whole lock, against 906 falling to 375
frames/min within 10 minutes before the fix.

**NumPy 2 build (2.1.0+2f.np2, see `NUMPY2.md`), NumPy 2.2.5 on the board and on
the PC:** MUX loopback all pass (worst |B-A| 0.1 counts, 2f at most 2.0 counts).
15 min soak: 0 events (15,405 frames, 29 steps); 1,023–1,029 frames/min
throughout; settled control 1945 (1942…1945) and -1682 (-1683…-1679), the same as
on NumPy 1.26; error mean -0.3 counts, within -5.8…+4.6; per-frame peak-to-peak at
most 10 counts (error) and 1 count (control). The first loopback run failed only at
the first phase point, where the freshly started server still delivered frames from
before the settings changed; the script now discards a warm-up batch.

The slow-corner timing analysis reports about -7 ns setup slack on this image, as on
the stock v2.1.0 image. A failure on the PID integrator or IIR paths, which run every
8 ns, would show as jumps or lost lock; none appeared at 76–82 °C. Frames are about
0.1–0.16 s apart and the loop recovers within a frame, so glitches that heal faster
than that are not excluded by this run. Timing margin differs between chips: run the
soak for 30–60 min on each board before use, and again if a board runs hotter than
here.
