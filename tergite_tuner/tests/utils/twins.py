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

"""A digital twin of the fixture device: a chip of known parameters behind its cluster."""

import numpy as np
from qblox_scheduler.waveforms import drag
from tergite_twin import TergiteTwin
from tergite_twin.chip import TwinChip
from tergite_twin.instruments import TwinCluster
from tergite_twin.wiring import Wiring

CLUSTER = "clusterA"
# near the fixture device config's VNA frequencies, as a chip is near what was seen of it
CHIP = TwinChip(
    transmons={
        "q00": {
            "frequency": 3.8492e9,
            "anharmonicity": -0.2551e9,
            "rabi_frequency": 60e6,
            "t1": 60e-6,
            "t2": 50e-6,
        },
        "q01": {
            "frequency": 3.3829e9,
            "anharmonicity": -0.2081e9,
            "rabi_frequency": 55e6,
            "t1": 50e-6,
            "t2": 40e-6,
        },
    },
    resonators={
        "q00": {
            "frequency": 6.4818e9,
            "dispersive_shift": -0.5e6,
            "bare_frequency": 6.4798e9,
            "critical_amplitude": 0.4,
            "internal_quality": 60000,
            "coupling_quality": 20000,
        },
        "q01": {
            "frequency": 6.2605e9,
            "dispersive_shift": -0.45e6,
            "bare_frequency": 6.2585e9,
            "critical_amplitude": 0.4,
            "internal_quality": 60000,
            "coupling_quality": 20000,
        },
    },
)


def get_twin(seed: int = 3) -> TergiteTwin:
    """The twin of the fixture device's cluster and ``CHIP``, wired as cluster_config.json has it.

    Args:
        seed: draws the shots' levels and noise, so that runs repeat.

    Returns:
        The twin, to start before its cluster is used.
    """
    modules = {2: "QCM_RF", 3: "QCM_RF", 16: "QRM_RF"}
    # each cable's gain undoes the attenuation device_config.toml sets on its output
    wiring = Wiring(
        drives={
            "q00": {"component": CLUSTER, "slot": 2, "index": 0, "gain": 4},
            "q01": {"component": CLUSTER, "slot": 2, "index": 1, "gain": 8},
        },
        feedlines=[
            {
                "transmons": ["q00", "q01"],
                "source": {"component": CLUSTER, "slot": 16, "index": 0, "gain": 18},
                "sink": {"component": CLUSTER, "slot": 16, "index": 0},
                "noise": 0.0005,
            }
        ],
    )
    return TergiteTwin({CLUSTER: TwinCluster(CHIP, modules)}, wiring, seed=seed)


def get_pi_amplitude(qubit: str, duration: float) -> float:
    """The amplitude of the DRAG pulse that turns ``qubit`` of ``CHIP`` by pi.

    Args:
        qubit: the qubit.
        duration: the pulse's duration, in seconds.

    Returns:
        The amplitude.
    """
    times = np.arange(round(duration / 1e-9)) * 1e-9
    envelope = drag(times, amplitude=1.0, beta=0.0, duration=duration, nr_sigma=4)
    area = envelope.real.sum() * 1e-9
    return 1 / (2 * CHIP.transmons[qubit].rabi_frequency * area)
