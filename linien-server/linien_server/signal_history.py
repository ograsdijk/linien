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

"""Control/monitor signal history kept by the server while locked.

Same result as `linien_common.common.update_signal_history`, which thins the whole
history with a Python loop after every acquired frame. With a full 10-minute history
(N_POINTS points) that loop takes about 50 ms per call on the Red Pitaya, twice per
frame, and limits the server to about 6 frames/s while locked.

The history is already thinned before each update, so only the new point has to be
checked against the newest kept point; that is what the full pass decides too.
Dropping old points from the front keeps the remaining spacing. The full pass is kept
as a fallback for the rare case that the history is longer than thinning allows
(e.g. after `control_signal_history_length` was increased).
"""

from time import time

import numpy as np
from linien_common.common import N_POINTS, downsample_history, truncate


def _add(times: list, values: list, t: float, value, max_time_diff: float) -> None:
    truncate(times, values, max_time_diff)
    if times and abs(t - times[-1]) < max_time_diff / N_POINTS:
        return  # the full pass would remove this newer point
    times.append(t)
    values.append(value)
    if len(times) > N_POINTS + 1:
        downsample_history(times, values, max_time_diff)


def update_signal_history(
    control_history: dict,
    monitor_history: dict,
    to_plot: dict,
    is_locked: bool,
    max_time_diff: float,
) -> tuple[dict, dict]:
    if not to_plot:
        return control_history, monitor_history

    if not is_locked:
        for history in (control_history, monitor_history):
            for key in list(history):
                history[key] = []
        control_history.setdefault("slow_times", [])
        control_history.setdefault("slow_values", [])
        return control_history, monitor_history

    now = time()
    _add(
        control_history["times"],
        control_history["values"],
        now,
        np.mean(to_plot["control_signal"]),
        max_time_diff,
    )
    if "slow_control_signal" in to_plot:
        _add(
            control_history.setdefault("slow_times", []),
            control_history.setdefault("slow_values", []),
            now,
            to_plot["slow_control_signal"],
            max_time_diff,
        )
    else:
        truncate(
            control_history.setdefault("slow_times", []),
            control_history.setdefault("slow_values", []),
            max_time_diff,
        )
    if "monitor_signal" in to_plot:
        _add(
            monitor_history["times"],
            monitor_history["values"],
            now,
            np.mean(to_plot["monitor_signal"]),
            max_time_diff,
        )
    else:
        truncate(monitor_history["times"], monitor_history["values"], max_time_diff)
    return control_history, monitor_history
