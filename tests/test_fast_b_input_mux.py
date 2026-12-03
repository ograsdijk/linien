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

"""RTL tests for the runtime-selectable input MUX of the second fast chain (fast_b).

The real ``LinienModule`` is simulated (Vivado primitives replaced by empty stubs).
Where a reference is needed, the unmodified gateware of tag ``v2.1.0`` is loaded from
git under a separate package name and simulated side by side with the same ADC
stimulus, so "unchanged" is checked cycle by cycle against the original design.
"""

import importlib
import importlib.util
import io
import random
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest
from migen import ClockDomain, Instance, Module, run_simulation
from migen.fhdl.specials import Tristate

from gateware.hw_platform import Platform
from gateware.linien_module import LinienModule

REPO_ROOT = Path(__file__).resolve().parents[1]
REFERENCE_TAG = "v2.1.0"
N_CYCLES = 160
CLOCKS = {"sys": 8, "sys_double": 4, "sys_quad": 2, "sys_slow": 64, "sys_ps": 8}


class _Stub:
    """Replace a special that Migen cannot simulate (Vivado primitive) by nothing."""

    @staticmethod
    def lower(_):
        return Module()


OVERRIDES = {Instance: _Stub, Tristate: _Stub}


@pytest.fixture(scope="module")
def original_linien_module(tmp_path_factory):
    """The unmodified LinienModule class from the reference tag."""
    try:
        tar = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "archive", REFERENCE_TAG, "gateware"],
            check=True,
            capture_output=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        pytest.skip(f"reference gateware {REFERENCE_TAG} not available: {e}")
    dest = tmp_path_factory.mktemp("gateware_reference")
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        t.extractall(dest, filter="data")

    name = "gateware_reference"
    spec = importlib.util.spec_from_file_location(
        name,
        dest / "gateware" / "__init__.py",
        submodule_search_locations=[str(dest / "gateware")],
    )
    pkg = importlib.util.module_from_spec(spec)
    sys.modules[name] = pkg
    spec.loader.exec_module(pkg)
    return importlib.import_module(f"{name}.linien_module").LinienModule


class _Side(Module):
    def __init__(self, module_cls):
        self.platform = Platform()
        self.submodules.linien = module_cls(self.platform)
        self.adc = self.platform.lookup_request("adc")


class _Pair(Module):
    """Original and modified LinienModule, simulated with identical ADC pins."""

    def __init__(self, original_cls):
        # the design uses ResetSignal("sys"), so the sys domain needs a reset
        self.clock_domains.cd_sys = ClockDomain()
        self.submodules.orig = _Side(original_cls)
        self.submodules.mod = _Side(LinienModule)


class _Single(Module):
    def __init__(self):
        self.clock_domains.cd_sys = ClockDomain()
        self.submodules.side = _Side(LinienModule)


def _random_adc_words(seed):
    rng = random.Random(seed)
    return [(rng.getrandbits(16), rng.getrandbits(16)) for _ in range(N_CYCLES)]


def _configure(lm):
    """Identical, non-trivial settings: modulation running, demodulation active.

    Inside the full design a CSRStorage's ``storage`` is driven combinatorially from
    ``storage_full`` by the CSR bank, so testbench writes must target ``storage_full``.
    """
    yield lm.logic.mod.freq.storage_full.eq(0x1234567)
    yield lm.logic.mod.amp.storage_full.eq(0x1000)
    yield lm.logic.pid.kp.storage_full.eq(4096)
    yield lm.logic.pid.ki.storage_full.eq(100)


def _observed(lm):
    """Signals of the primary path that must not change."""
    return {
        "fast_a.adc": lm.fast_a.adc,
        "fast_a.out_i": lm.fast_a.out_i,
        "fast_a.out_q": lm.fast_a.out_q,
        "pid.input": lm.logic.pid.input,
        "pid.pid_out": lm.logic.pid.pid_out,
        "analog.dac_a": lm.analog.dac_a,
        "analog.dac_b": lm.analog.dac_b,
    }


def _run(pair, select, pid_only_mode, check):
    """Drive both designs with the same ADC words and call check() every cycle."""
    o, m = pair.orig.linien, pair.mod.linien
    words = _random_adc_words(seed=(select or 0) * 2 + pid_only_mode)
    errors = []

    def tb():
        for lm in (o, m):
            yield from _configure(lm)
            yield lm.logic.pid_only_mode.storage_full.eq(pid_only_mode)
        if select is not None:
            yield m.fast_b.input_select.storage_full.eq(select)
        for cycle, (a, b) in enumerate(words):
            for side in (pair.orig, pair.mod):
                yield side.adc.data_a.eq(a)
                yield side.adc.data_b.eq(b)
            yield
            # skip the first cycles while CSR writes and pipelines settle
            if cycle >= 4:
                err = yield from check(o, m, cycle)
                if err:
                    errors.append(err)
                    if len(errors) > 5:
                        break

    run_simulation(pair, tb(), clocks=CLOCKS, special_overrides=OVERRIDES)
    assert not errors, "\n".join(errors)


def _compare(o, m, cycle, names=None):
    so, sm = _observed(o), _observed(m)
    for name in names or so:
        vo = yield so[name]
        vm = yield sm[name]
        if vo != vm:
            return f"cycle {cycle}: {name} original={vo} modified={vm}"
    return None


def test_csr_default_is_adc_b():
    lm = LinienModule(Platform())
    assert lm.fast_b.input_select.storage.reset.value == 0
    assert len(lm.fast_b.input_select.storage) == 1


def test_csr_appended_last_in_fast_b_bank():
    """The new CSR is the last one of the fast_b bank, so no address moves."""
    lm = LinienModule(Platform())
    banks = {name: csrs for name, csrs, *_ in lm.csrbanks.banks}
    assert banks["fast_b"][-1].name == "input_select"
    assert not any(c.name == "input_select" for c in banks["fast_a"])


@pytest.mark.parametrize("select", [None, 0])
def test_default_selection_matches_original(original_linien_module, select):
    """Reset value (None: CSR never written) and explicit 0 behave exactly like the
    original: fast_b sees ADC B and every observed signal is identical."""
    pair = _Pair(original_linien_module)

    def check(o, m, cycle):
        err = yield from _compare(o, m, cycle)
        if err:
            return err
        for sig in ("adc", "out_i", "out_q"):
            vo = yield getattr(o.fast_b, sig)
            vm = yield getattr(m.fast_b, sig)
            if vo != vm:
                return f"cycle {cycle}: fast_b.{sig} original={vo} modified={vm}"
        adc_b = yield m.analog.adc_b
        fb = yield m.fast_b.adc
        if fb != adc_b:
            return f"cycle {cycle}: fast_b.adc={fb} != adc_b={adc_b}"
        return None

    _run(pair, select, pid_only_mode=0, check=check)


@pytest.mark.parametrize("pid_only_mode", [0, 1])
def test_select_adc_a_routes_adc_a_without_latency(
    original_linien_module, pid_only_mode
):
    """With select=1, fast_b.adc equals ADC A in the same cycle, and fast_b produces
    the same outputs as fast_a in the same cycle (identical chain settings), so the
    MUX adds no register. The primary path stays identical to the original."""
    pair = _Pair(original_linien_module)

    def check(o, m, cycle):
        err = yield from _compare(o, m, cycle)
        if err:
            return err
        adc_a = yield m.analog.adc_a
        fb = yield m.fast_b.adc
        if fb != adc_a:
            return f"cycle {cycle}: fast_b.adc={fb} != adc_a={adc_a}"
        for sig in ("out_i", "out_q"):
            va = yield getattr(m.fast_a, sig)
            vb = yield getattr(m.fast_b, sig)
            if va != vb:
                return f"cycle {cycle}: fast_a.{sig}={va} != fast_b.{sig}={vb}"
        return None

    _run(pair, 1, pid_only_mode, check)


def test_switching_takes_effect_in_the_same_cycle():
    """Changing the select switches fast_b.adc combinatorially: the cycle after the
    CSR register updates, fast_b.adc already follows the newly selected ADC."""
    top = _Single()
    side = top.side
    lm = side.linien
    rng = random.Random(7)
    errors = []

    def tb():
        for cycle in range(40):
            sel = (cycle // 5) % 2
            yield lm.fast_b.input_select.storage_full.eq(sel)
            yield side.adc.data_a.eq(rng.getrandbits(16))
            yield side.adc.data_b.eq(rng.getrandbits(16))
            yield
            stored = yield lm.fast_b.input_select.storage
            want = yield (lm.analog.adc_a if stored else lm.analog.adc_b)
            got = yield lm.fast_b.adc
            if got != want:
                errors.append(f"cycle {cycle}: select={stored} got={got} want={want}")

    run_simulation(top, tb(), clocks=CLOCKS, special_overrides=OVERRIDES)
    assert not errors, "\n".join(errors[:5])


def _bus_access(lm, addr, write=None):
    """One access through the PS bus port (sys2csr), as the server's PythonCSR does:
    byte address (bank << 11) + (csr_addr << 2)."""
    bus = lm.syscdc.target
    yield bus.addr.eq(addr)
    if write is None:
        yield bus.ren.eq(1)
    else:
        yield bus.wdata.eq(write)
        yield bus.wen.eq(1)
    yield
    yield bus.ren.eq(0)
    yield bus.wen.eq(0)
    for _ in range(4):
        yield
    return (yield bus.rdata)


def test_server_probe_reads_back_only_on_mux_gateware(original_linien_module):
    """The server's start-up probe writes 1 to fast_b_input_select and reads it back.
    On the v2.1.0 gateware that address is unmapped: the read must return 0 and the
    write must not change any other register of the fast_b bank."""
    from linien_server import csrmap

    bank, csr_addr, _, _ = csrmap.csr["fast_b_input_select"]
    probe = (bank << 11) + (csr_addr << 2)
    bank_addrs = [(bank << 11) + (a << 2) for a in range(csr_addr)]
    pair = _Pair(original_linien_module)
    results = {}

    def read_bank(side):
        values = []
        for a in bank_addrs:
            values.append((yield from _bus_access(side, a)))
        return values

    def tb():
        for name, side in (("orig", pair.orig.linien), ("mod", pair.mod.linien)):
            before = yield from read_bank(side)
            yield from _bus_access(side, probe, write=1)
            readback = yield from _bus_access(side, probe)
            after = yield from read_bank(side)
            results[name] = (readback, before == after)

    run_simulation(pair, tb(), clocks=CLOCKS, special_overrides=OVERRIDES)
    assert results["mod"] == (1, True)
    assert results["orig"] == (0, True)
