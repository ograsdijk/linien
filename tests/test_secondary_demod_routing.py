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

"""Server-side routing of chain B when it reads ANALOG IN 0 (`fast_b_input = 1`).

With `fast_b_input = 0` everything must behave exactly as in stock Linien v2.1.0; the
reference functions below are verbatim copies of the v2.1.0 logic.
"""

import itertools

import numpy as np
import pytest
from linien_server import csrmap
from linien_server.parameters import Parameters
from linien_server.registers import Registers
from linien_server.signal_routing import name_signals, scope_signal_selection

# --- v2.1.0 reference behaviour --------------------------------------------------


def _v210_scope_selection(locked, dual_channel, raw_filter_enabled):
    if locked:
        return {
            "scopegen_adc_a_sel": (
                "logic_combined_error_signal"
                if not raw_filter_enabled
                else "logic_combined_error_signal_filtered"
            ),
            "scopegen_adc_a_q_sel": "fast_b_x",
            "scopegen_adc_b_sel": "logic_control_signal",
            "scopegen_adc_b_q_sel": "zero",
        }
    return {
        "scopegen_adc_a_sel": "fast_a_out_i",
        "scopegen_adc_a_q_sel": "fast_a_out_q",
        "scopegen_adc_b_sel": "fast_b_out_i" if dual_channel else "fast_b_x",
        "scopegen_adc_b_q_sel": "fast_b_out_q" if dual_channel else "zero",
    }


def _v210_name_signals(signals, locked, dual_channel, fetch_additional_signals):
    signals_named = {}
    if not locked:
        signals_named["error_signal_1"] = signals[0]
        if fetch_additional_signals and len(signals) >= 3:
            signals_named["error_signal_1_quadrature"] = signals[2]
        if dual_channel:
            signals_named["error_signal_2"] = signals[1]
            if fetch_additional_signals and len(signals) >= 3:
                signals_named["error_signal_2_quadrature"] = signals[3]
        else:
            signals_named["monitor_signal"] = signals[1]
    else:
        signals_named["error_signal"] = signals[0]
        signals_named["control_signal"] = signals[1]
        if not dual_channel and len(signals) >= 3:
            signals_named["monitor_signal"] = signals[2]
    return signals_named


def _traces(n):
    # distinct objects so that we can check which trace got which name
    return [np.full(4, i) for i in range(n)]


BOOLS = (False, True)


# --- scope selection ----------------------------------------------------------------


@pytest.mark.parametrize(
    "locked,dual_channel,raw_filter", list(itertools.product(BOOLS, BOOLS, BOOLS))
)
def test_scope_selection_default_input_matches_v210(locked, dual_channel, raw_filter):
    assert scope_signal_selection(
        locked, dual_channel, 0, raw_filter
    ) == _v210_scope_selection(locked, dual_channel, raw_filter)


@pytest.mark.parametrize("raw_filter", BOOLS)
def test_scope_selection_secondary_demod_locked(raw_filter):
    sel = scope_signal_selection(True, False, 1, raw_filter)
    ref = _v210_scope_selection(True, False, raw_filter)
    # error and control signal unchanged, monitor replaced by chain B I/Q
    assert sel["scopegen_adc_a_sel"] == ref["scopegen_adc_a_sel"]
    assert sel["scopegen_adc_b_sel"] == "logic_control_signal"
    assert sel["scopegen_adc_a_q_sel"] == "fast_b_out_i"
    assert sel["scopegen_adc_b_q_sel"] == "fast_b_out_q"


def test_scope_selection_secondary_demod_unlocked():
    assert scope_signal_selection(False, False, 1, False) == {
        "scopegen_adc_a_sel": "fast_a_out_i",
        "scopegen_adc_a_q_sel": "fast_a_out_q",
        "scopegen_adc_b_sel": "fast_b_out_i",
        "scopegen_adc_b_q_sel": "fast_b_out_q",
    }


@pytest.mark.parametrize("locked,raw_filter", list(itertools.product(BOOLS, BOOLS)))
def test_dual_channel_ignores_fast_b_input_for_routing(locked, raw_filter):
    """In dual-channel mode chain B is already shown demodulated; the input select
    only changes which ADC it demodulates."""
    assert scope_signal_selection(locked, True, 1, raw_filter) == (
        scope_signal_selection(locked, True, 0, raw_filter)
    )


@pytest.mark.parametrize(
    "locked,dual_channel,fast_b_input,raw_filter",
    list(itertools.product(BOOLS, BOOLS, (0, 1), BOOLS)),
)
def test_all_selected_signals_exist_in_csrmap(
    locked, dual_channel, fast_b_input, raw_filter
):
    for signal in scope_signal_selection(
        locked, dual_channel, fast_b_input, raw_filter
    ).values():
        assert signal in csrmap.signals


# --- naming of acquired traces --------------------------------------------------------


@pytest.mark.parametrize(
    "locked,dual_channel,fetch,n",
    [
        (locked, dual, fetch, n)
        for locked, dual, fetch in list(itertools.product(BOOLS, BOOLS, BOOLS))
        # the acquisition reads 4 traces when locked or fetching additional signals
        for n in ((4,) if (locked or fetch) else (2,))
    ],
)
def test_naming_default_input_matches_v210(locked, dual_channel, fetch, n):
    signals = _traces(n)
    got = name_signals(signals, locked, dual_channel, 0, fetch)
    want = _v210_name_signals(signals, locked, dual_channel, fetch)
    assert got.keys() == want.keys()
    for k in got:
        assert got[k] is want[k]


@pytest.mark.parametrize("fetch,n", [(False, 2), (True, 4)])
def test_naming_secondary_demod_unlocked(fetch, n):
    s = _traces(n)
    got = name_signals(s, False, False, 1, fetch)
    assert "monitor_signal" not in got
    assert got["error_signal_1"] is s[0]
    assert got["secondary_demod_signal"] is s[1]
    if fetch:
        assert got["error_signal_1_quadrature"] is s[2]
        assert got["secondary_demod_signal_quadrature"] is s[3]
    else:
        assert "secondary_demod_signal_quadrature" not in got


def test_naming_secondary_demod_locked():
    s = _traces(4)
    got = name_signals(s, True, False, 1, False)
    assert got == {
        "error_signal": s[0],
        "control_signal": s[1],
        "secondary_demod_signal": s[2],
        "secondary_demod_signal_quadrature": s[3],
    }


@pytest.mark.parametrize("locked,fetch", list(itertools.product(BOOLS, BOOLS)))
def test_naming_and_selection_agree(locked, fetch):
    """Each acquired trace name matches the FPGA signal routed to that scope input."""
    sel = scope_signal_selection(locked, False, 1, False)
    s = _traces(4 if (locked or fetch) else 2)
    named = name_signals(s, locked, False, 1, fetch)
    inputs = [
        "scopegen_adc_a_sel",
        "scopegen_adc_b_sel",
        "scopegen_adc_a_q_sel",
        "scopegen_adc_b_q_sel",
    ]
    for name, trace in named.items():
        fpga_signal = sel[inputs[[t is trace for t in s].index(True)]]
        if name.startswith("secondary_demod_signal"):
            want = "fast_b_out_q" if name.endswith("_quadrature") else "fast_b_out_i"
            assert fpga_signal == want


# --- CSR map and register writes ------------------------------------------------------


def test_csrmap_has_input_select_appended_to_fast_b_bank():
    bank, addr, width, writable = csrmap.csr["fast_b_input_select"]
    assert (bank, width, writable) == (1, 1, True)
    others = [
        a
        for k, (b, a, *_) in csrmap.csr.items()
        if b == 1 and k != "fast_b_input_select"
    ]
    assert addr > max(others)


class _FakeAcquisition:
    def __init__(self):
        self.csr = {}

    def exposed_set_csr(self, key, value):
        self.csr[key] = value

    def exposed_set_iir_csr(self, name, b, a):
        pass

    def exposed_set_sweep_speed(self, speed):
        pass

    def exposed_set_raw_acquisition(self, enabled, decimation):
        pass


class _FakeControl:
    def __init__(self):
        self._cached_data = {}
        self.exposed_is_locked = False


def _registers():
    regs = Registers.__new__(Registers)  # skip __init__: it connects to the board
    regs.control = _FakeControl()
    regs.parameters = Parameters()
    regs.acquisition = _FakeAcquisition()
    regs._last_sweep_speed = None
    regs._last_raw_acquisition_settings = None
    regs._iir_cache = {}
    return regs


def _sel_names(csr):
    return {
        k: csrmap.signals[v] for k, v in csr.items() if k.startswith("scopegen_adc_")
    }


def test_write_registers_default_is_stock():
    regs = _registers()
    regs.write_registers()
    csr = regs.acquisition.csr
    assert csr["fast_b_input_select"] == 0
    assert _sel_names(csr) == _v210_scope_selection(False, False, False)


@pytest.mark.parametrize("locked", BOOLS)
def test_write_registers_secondary_demod(locked):
    regs = _registers()
    regs.parameters.fast_b_input.value = 1
    regs.parameters.demodulation_multiplier_b.value = 2
    regs.parameters.lock.value = locked
    regs.write_registers()
    csr = regs.acquisition.csr
    assert csr["fast_b_input_select"] == 1
    assert csr["fast_b_demod_multiplier"] == 2
    # chain B must not leak into the error signal in single-channel mode
    assert csr["logic_dual_channel"] == 0
    assert csr["logic_chain_b_factor"] == 0
    assert _sel_names(csr) == scope_signal_selection(locked, False, 1, False)
