# This code is part of Tergite
#
# (C) Copyright Eleftherios Moschandreou 2024
# (C) Copyright Chalmers Next Labs AB 2026
#
# This code is licensed under the Apache License, Version 2.0. You may
# obtain a copy of this license in the LICENSE.txt file in the root directory
# of this source tree or at http://www.apache.org/licenses/LICENSE-2.0.
#
# Any modifications or derivative works of this code must retain this
# copyright notice, and modified files need to carry a notice indicating
# that they have been altered from the originals.


import numpy as np
import xarray
from qblox_scheduler.instrument_coordinator.instrument_coordinator import (
    CompiledSchedule,
    InstrumentCoordinator,
)


def run_schedule(
    coordinator: InstrumentCoordinator,
    compiled_schedule: CompiledSchedule,
    timeout: float,
) -> xarray.Dataset:
    """Runs ``compiled_schedule`` on the instruments, waiting ``timeout`` seconds at most, and returns their acquisitions."""
    coordinator.prepare(compiled_schedule)
    coordinator.start()
    coordinator.wait_done(timeout_sec=timeout)
    acquisitions = coordinator.retrieve_acquisition()
    coordinator.stop()
    return get_flat_acquisitions(acquisitions)


def get_flat_acquisitions(dataset: xarray.Dataset) -> xarray.Dataset:
    """Each label's values in one dimension, ``acq_index`` fastest, then repetition.

    The schedules tag each acquisition with an ``acq_index`` coordinate, and the
    scheduler returns repetitions interleaved with it.
    """
    flat = xarray.Dataset()
    for label in sorted(dataset.data_vars):
        data = dataset[label]
        keys = [data[c].values for c in ("acq_index", "repetition") if c in data.coords]
        values = data.values.ravel()[np.lexsort(keys)] if keys else data.values.ravel()
        flat[label] = xarray.DataArray(values)
    return flat
