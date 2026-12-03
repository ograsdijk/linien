# This file is part of Linien and based on redpid.
#
# Copyright (C) 2016-2024 Linien Authors (https://github.com/linien-org/linien#license)
#
# Linien is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Linien is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Linien.  If not, see <http://www.gnu.org/licenses/>.

"""Which FPGA signals go to the scope, and how acquired traces are named.

Kept free of hardware imports so that the register writer (`registers.py`) and the
acquisition process (`acquisition.py`, Red Pitaya only) share one definition.

The scope has two channels with two sub-channels each:
    channel 0x10000: (adc_a, adc_b)
    channel 0x20000: (adc_a_q, adc_b_q), only read when locked or when additional
                     signals are fetched

"Secondary demodulation" means: chain B (fast_b) reads ANALOG IN 0 through the input
multiplexer (`fast_b_input == 1`) while dual-channel mode is off. Chain B then
demodulates the same photodiode signal as chain A, for example at 2f via
`demodulation_multiplier_b`, without contributing to the error signal. Its I/Q output
replaces the un-demodulated monitor signal in the acquired data.
"""

from typing import Sequence


def uses_secondary_demodulation(dual_channel: bool, fast_b_input: int) -> bool:
    return (not dual_channel) and fast_b_input == 1


def scope_signal_selection(
    locked: bool,
    dual_channel: bool,
    fast_b_input: int,
    raw_filter_enabled: bool,
) -> dict[str, str]:
    """Names of the FPGA signals (see `csrmap.signals`) for each scope input."""
    secondary = uses_secondary_demodulation(dual_channel, fast_b_input)
    if locked:
        # combined error signal and control signal, plus chain B
        return {
            "scopegen_adc_a_sel": (
                "logic_combined_error_signal_filtered"
                if raw_filter_enabled
                else "logic_combined_error_signal"
            ),
            "scopegen_adc_a_q_sel": "fast_b_out_i" if secondary else "fast_b_x",
            "scopegen_adc_b_sel": "logic_control_signal",
            "scopegen_adc_b_q_sel": "fast_b_out_q" if secondary else "zero",
        }
    # both demodulated error signals (dual channel), error signal 1 + secondary
    # demodulation, or error signal 1 + monitor signal
    demodulated_b = dual_channel or secondary
    return {
        "scopegen_adc_a_sel": "fast_a_out_i",
        "scopegen_adc_a_q_sel": "fast_a_out_q",
        "scopegen_adc_b_sel": "fast_b_out_i" if demodulated_b else "fast_b_x",
        "scopegen_adc_b_q_sel": "fast_b_out_q" if demodulated_b else "zero",
    }


def name_signals(
    signals: Sequence,
    locked: bool,
    dual_channel: bool,
    fast_b_input: int,
    fetch_additional_signals: bool,
) -> dict:
    """Name the acquired traces (adc_a, adc_b[, adc_a_q, adc_b_q]) to match
    `scope_signal_selection`."""
    secondary = uses_secondary_demodulation(dual_channel, fast_b_input)
    have_q = len(signals) >= 4
    named = {}
    if not locked:
        named["error_signal_1"] = signals[0]
        if fetch_additional_signals and have_q:
            named["error_signal_1_quadrature"] = signals[2]
        if dual_channel:
            named["error_signal_2"] = signals[1]
            if fetch_additional_signals and have_q:
                named["error_signal_2_quadrature"] = signals[3]
        elif secondary:
            named["secondary_demod_signal"] = signals[1]
            if fetch_additional_signals and have_q:
                named["secondary_demod_signal_quadrature"] = signals[3]
        else:
            named["monitor_signal"] = signals[1]
    else:
        named["error_signal"] = signals[0]
        named["control_signal"] = signals[1]
        if not dual_channel and len(signals) >= 3:
            if secondary:
                named["secondary_demod_signal"] = signals[2]
                if have_q:
                    named["secondary_demod_signal_quadrature"] = signals[3]
            else:
                named["monitor_signal"] = signals[2]
    return named


def gateware_has_fast_b_input_select(csr) -> bool:
    """Whether the loaded gateware has the fast_b input multiplexer.

    Writes 1 to `fast_b_input_select`, reads it back and restores 0 (ADC B, the reset
    default). Stock gateware has no register at that address: the write is ignored and
    the read returns 0. `csr` is a `PythonCSR` (or anything with its `get`/`set`).
    """
    csr.set("fast_b_input_select", 1)
    present = csr.get("fast_b_input_select") == 1
    csr.set("fast_b_input_select", 0)
    return present
