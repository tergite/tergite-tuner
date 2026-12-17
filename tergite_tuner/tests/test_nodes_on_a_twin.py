# This code is part of Tergite
#
# (C) Copyright Chalmers Next Labs 2026
#
# This code is licensed under the Apache License, Version 2.0. You may
# obtain a copy of this license in the LICENSE.txt file in the root directory
# of this source tree or at http://www.apache.org/licenses/LICENSE-2.0.
#
# Any modifications or derivative works of this code must retain this
# copyright notice, and modified files need to carry a notice indicating
# that they have been altered from the originals.

"""Runs nodes on a digital twin of the cluster, where they are to find its chip's parameters.

The nodes run as on hardware, in the real cluster mode: the twin plays their compiled
programs, where the dummy mode makes up each node's data.
"""

import numpy as np
import pytest

from tergite_tuner import run_node
from tergite_tuner.backend.hardware import Hardware
from tergite_tuner.tests.utils.runs import DUMMY_SPI_CONFIG, DUMMY_STATE_FILE
from tergite_tuner.tests.utils.state import loaded_state
from tergite_tuner.tests.utils.twins import CHIP, CLUSTER, get_pi_amplitude, get_twin
from tergite_tuner.utils.types.enums import MeasurementMode
from tergite_tuner.utils.types.node_enum import NodeEnum

QUBITS = ("q00", "q01")
RXY_DURATION = 44e-9
# each qubit's parameters on the chip, at the fields of the state that hold them
TRUTH = {
    qubit: {
        "clock_freqs:readout": CHIP.resonators[qubit].frequency,
        "clock_freqs:f01": CHIP.transmons[qubit].frequency,
        "rxy:amp180": get_pi_amplitude(qubit, RXY_DURATION),
        "t1_time": CHIP.transmons[qubit].t1 * 1e6,
        "t2_echo_time": CHIP.transmons[qubit].t2 * 1e6,
    }
    for qubit in QUBITS
}
# a fifth of the node's own points, each of whose long pulses takes the twin a while
SPECTROSCOPY_SWEEPS = {
    "spec_pulse_amplitudes": dict.fromkeys(QUBITS, np.array([1e-3, 2e-3])),
    "spec_frequencies": {
        qubit: TRUTH[qubit]["clock_freqs:f01"] + np.linspace(-2e6, 1e6, 36)
        for qubit in QUBITS
    },
}


@pytest.mark.slow
@pytest.mark.parametrize(
    "node, field, start_error, tolerance",
    [
        (NodeEnum.RESONATOR_SPECTROSCOPY, "clock_freqs:readout", 1e6, 5e4),
        (NodeEnum.QUBIT_01_SPECTROSCOPY, "clock_freqs:f01", 1e6, 1e5),
        (NodeEnum.RABI_OSCILLATIONS, "rxy:amp180", 0.1, 0.01),
        (NodeEnum.RAMSEY_CORRECTION, "clock_freqs:f01", 3e5, 1e4),
        (NodeEnum.T1, "t1_time", 30, 5),
        (NodeEnum.T2_ECHO, "t2_echo_time", 30, 5),
    ],
    ids=lambda value: value.value if isinstance(value, NodeEnum) else "",
)
def test_a_node_finds_the_chips_parameter(
    session_context, tmp_path, monkeypatch, node, field, start_error, tolerance
):
    monkeypatch.setattr(Hardware, "wait", lambda *_: None)
    session = session_context.model_copy(
        update={
            "cluster_mode": MeasurementMode.real,
            "data_dir": tmp_path,
            "ignore_spec": True,
            "is_recalibration": True,
            "spi_config": DUMMY_SPI_CONFIG,
            "user_samplespace": {
                NodeEnum.QUBIT_01_SPECTROSCOPY.value: SPECTROSCOPY_SWEEPS
            },
        }
    )
    with loaded_state(session, DUMMY_STATE_FILE) as state, get_twin() as twin:
        state.load(
            {"transmons": {q: _get_start(q, field, start_error) for q in QUBITS}}
        )
        run_node(
            node,
            session=session,
            refresh_session=False,
            cluster=twin.components[CLUSTER],
        )
        found = {qubit: state.read("transmons", qubit, field) for qubit in QUBITS}

    assert found == {
        qubit: pytest.approx(TRUTH[qubit][field], abs=tolerance) for qubit in QUBITS
    }


def _get_start(qubit: str, field: str, error: float) -> dict[str, float]:
    """The chip's parameters of ``qubit``, ``field`` off by ``error``."""
    start = TRUTH[qubit] | {"rxy:duration": RXY_DURATION, "rxy:motzoi": 0.0}
    return start | {field: start[field] + error}
