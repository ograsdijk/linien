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

"""The server detects whether the loaded gateware has the fast_b input MUX and refuses
`fast_b_input = 1` when it has not (e.g. a stock image is on the FPGA)."""

from types import SimpleNamespace

import pytest
from linien_server import registers as registers_module
from linien_server.parameters import Parameters
from linien_server.registers import Registers
from linien_server.signal_routing import gateware_has_fast_b_input_select


class _FakeCSR:
    """Register file; on stock gateware `fast_b_input_select` does not exist, so
    writes to it are lost and reads return 0 (unmapped CSR address)."""

    def __init__(self, has_mux):
        self.has_mux = has_mux
        self.regs = {}
        self.writes = []

    def set(self, name, value):
        self.writes.append((name, value))
        if self.has_mux or name != "fast_b_input_select":
            self.regs[name] = value

    def get(self, name):
        return self.regs.get(name, 0)


@pytest.mark.parametrize("has_mux", [True, False])
def test_probe_detects_mux_and_leaves_adc_b_selected(has_mux):
    csr = _FakeCSR(has_mux)
    assert gateware_has_fast_b_input_select(csr) is has_mux
    assert csr.get("fast_b_input_select") == 0
    assert csr.writes[-1] == ("fast_b_input_select", 0)


class _FakeAcquisition:
    def __init__(self, supported):
        self.supported = supported
        self.fast_b_input_calls = []

    def exposed_fast_b_input_supported(self):
        return self.supported

    def exposed_set_fast_b_input(self, value):
        self.fast_b_input_calls.append(value)

    def exposed_set_lock_status(self, locked):
        pass

    def exposed_set_fetch_additional_signals(self, fetch):
        pass

    def exposed_set_dual_channel(self, dual_channel):
        pass


def _registers(monkeypatch, supported, start=0):
    acq = _FakeAcquisition(supported)
    monkeypatch.setattr(
        registers_module.rpyc, "connect", lambda *a, **k: SimpleNamespace(root=acq)
    )
    params = Parameters()
    params.fast_b_input.value = start  # e.g. restored from a saved parameter file
    regs = Registers(SimpleNamespace(exposed_is_locked=False), params, host="board")
    return regs, params, acq


def test_mux_gateware_accepts_fast_b_input_1(monkeypatch):
    regs, params, acq = _registers(monkeypatch, supported=True)
    assert params.fast_b_input_supported.value is True
    params.fast_b_input.value = 1
    assert params.fast_b_input.value == 1
    assert acq.fast_b_input_calls == [0, 1]


def test_stock_gateware_refuses_fast_b_input_1(monkeypatch):
    regs, params, acq = _registers(monkeypatch, supported=False)
    assert params.fast_b_input_supported.value is False
    params.fast_b_input.value = 1
    assert params.fast_b_input.value == 0
    assert 1 not in acq.fast_b_input_calls


def test_stock_gateware_resets_restored_fast_b_input(monkeypatch):
    regs, params, acq = _registers(monkeypatch, supported=False, start=1)
    assert params.fast_b_input.value == 0
    assert acq.fast_b_input_calls == [0]
