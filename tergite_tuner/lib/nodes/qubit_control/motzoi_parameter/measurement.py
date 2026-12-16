# This code is part of Tergite
#
# (C) Copyright Eleftherios Moschandreou 2024, 2026
# (C) Copyright Liangyu Chen 2024
# (C) Copyright Abdullah Al Amin 2026
#
# This code is licensed under the Apache License, Version 2.0. You may
# obtain a copy of this license in the LICENSE.txt file in the root directory
# of this source tree or at http://www.apache.org/licenses/LICENSE-2.0.
#
# Any modifications or derivative works of this code must retain this
# copyright notice, and modified files need to carry a notice indicating
# that they have been altered from the originals.

"""
Module containing a schedule class for DRAG pulse motzoi parameter calibration.
"""

import numpy as np

from tergite_tuner.backend import (
    ClockResource,
    DRAGPulse,
    ExtendedTransmon,
    Schedule,
    convert_motzoi_to_beta,
)
from tergite_tuner.lib.base.measurement import BaseMeasurement
from tergite_tuner.lib.utils.schedules import (
    add_12_clocks,
    get_drive_clock,
    get_measure_operation,
    get_multiplexed_schedule,
    prepare_state,
)


class MotzoiParameterMeasurement(BaseMeasurement):
    def __init__(self, transmons: dict[str, ExtendedTransmon]):
        super().__init__(transmons)
        self.transmons = transmons

    def schedule_function(
        self,
        mw_motzois: dict[str, np.ndarray],
        X_repetitions: int | dict[str, np.ndarray],
        repetitions: int = 1024,
        qubit_state: int = 0,
    ) -> Schedule:
        """Applies a DRAG pulse and its inverse X_repetitions times at each of the mw_motzois, then measures.

        The repetitions amplify the phase error that the right motzoi cancels.
        """
        measure_function = get_measure_operation(qubit_state)
        phases = (0, 180, 90, 270) if qubit_state == 0 else (0, 180)

        def add_point(
            schedule: Schedule, qubit: str, point: dict, acq_index: int
        ) -> None:
            transmon = self.transmons[qubit]
            if qubit_state == 0:
                amplitude = transmon.rxy.amp180
            else:
                amplitude = transmon.r12.ef_amp180
            prepare_state(schedule, transmon, qubit_state)
            for _ in range(point["X_repetitions"]):
                # each pulse is followed by its inverse, 180 degrees on
                for phase in phases:
                    schedule.add(
                        DRAGPulse(
                            duration=transmon.rxy.duration,
                            amplitude=amplitude,
                            beta=convert_motzoi_to_beta(
                                point["mw_motzois"], transmon.rxy.duration
                            ),
                            port=transmon.ports.microwave,
                            clock=get_drive_clock(qubit, qubit_state),
                            phase=phase,
                        ),
                    )
            schedule.add(
                measure_function(qubit, coords={"acq_index": acq_index}),
            )

        schedule = get_multiplexed_schedule(
            f"motzoi_{qubit_state}{qubit_state + 1}_parameter",
            self.transmons,
            {"mw_motzois": mw_motzois, "X_repetitions": X_repetitions},
            add_point,
            repetitions,
            qubit_reset_ref_pt_new="end",
            root_reset_duration=4e-9,
        )
        for qubit, transmon in self.transmons.items():
            frequency_01 = transmon.clock_freqs.f01
            schedule.add_resource(ClockResource(name=f"{qubit}.01", freq=frequency_01))
        if qubit_state == 1:
            add_12_clocks(schedule, self.transmons)
        return schedule
