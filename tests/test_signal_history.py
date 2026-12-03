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

"""The server's incremental signal history gives the same history as the original
full-pass `linien_common.common.update_signal_history`."""

import copy
import random
import time

import numpy as np
import pytest
from linien_common import common
from linien_common.common import N_POINTS
from linien_server import signal_history


class _Clock:
    def __init__(self):
        self.now = 1_000_000.0

    def __call__(self):
        return self.now


def _empty():
    control = {"times": [], "values": [], "slow_times": [], "slow_values": []}
    monitor = {"times": [], "values": []}
    return control, monitor


def _frames(seed, n, locked_fraction=0.9995):
    rng = random.Random(seed)
    for k in range(n):
        dt = rng.choice([0.01, 0.05, 0.16, 0.3, 1.0]) * rng.uniform(0.5, 1.5)
        to_plot = {"control_signal": np.full(4, rng.uniform(-8000, 8000))}
        if rng.random() < 0.8:
            to_plot["slow_control_signal"] = rng.randint(-8000, 8000)
        if rng.random() < 0.5:
            to_plot["monitor_signal"] = np.full(4, rng.uniform(-8000, 8000))
        yield dt, to_plot, rng.random() < locked_fraction


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("max_time_diff", [600, 60])
def test_matches_full_pass(monkeypatch, seed, max_time_diff):
    clock = _Clock()
    monkeypatch.setattr(common, "time", clock)
    monkeypatch.setattr(signal_history, "time", clock)
    old, new = _empty(), _empty()
    longest = 0
    for dt, to_plot, locked in _frames(seed, 8000):
        clock.now += dt
        old = common.update_signal_history(*old, to_plot, locked, max_time_diff)
        new = signal_history.update_signal_history(*new, to_plot, locked, max_time_diff)
        assert new == old
        longest = max(longest, len(old[0]["times"]))
    assert longest > 150  # the history grew well past a few points


def test_bounded_when_history_length_increases(monkeypatch):
    clock = _Clock()
    monkeypatch.setattr(signal_history, "time", clock)
    hist = _empty()
    for max_time_diff in (60, 600, 6000):
        for _ in range(3 * N_POINTS):
            clock.now += max_time_diff / N_POINTS / 3
            hist = signal_history.update_signal_history(
                *hist, {"control_signal": np.zeros(4)}, True, max_time_diff
            )
        assert len(hist[0]["times"]) <= N_POINTS + 1


def test_full_history_update_is_fast():
    hist = _empty()
    now = time.time()
    hist[0]["times"] = [now - 600 + 600 * i / N_POINTS for i in range(N_POINTS)]
    hist[0]["values"] = [0.0] * N_POINTS
    to_plot = {"control_signal": np.zeros(4), "slow_control_signal": 0}
    old_hist = copy.deepcopy(hist)

    t0 = time.perf_counter()
    for _ in range(20):
        signal_history.update_signal_history(*hist, to_plot, True, 600)
    new_s = (time.perf_counter() - t0) / 20
    t0 = time.perf_counter()
    for _ in range(5):
        common.update_signal_history(*copy.deepcopy(old_hist), to_plot, True, 600)
    old_s = (time.perf_counter() - t0) / 5
    assert new_s < old_s / 20, (new_s, old_s)
