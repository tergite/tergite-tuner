# This code is part of Tergite
#
# (C) Copyright Chalmers Next Labs AB 2026
#
# This code is licensed under the Apache License, Version 2.0. You may
# obtain a copy of this license in the LICENSE.txt file in the root directory
# of this source tree or at http://www.apache.org/licenses/LICENSE-2.0.
#
# Any modifications or derivative works of this code must retain this
# copyright notice, and modified files need to carry a notice indicating
# that they have been altered from the originals.
"""Instruments a caller of the tuner would hold open."""

from contextlib import contextmanager

from qblox_instruments import Cluster, SpiRack
from qblox_instruments.types import ClusterType

from tergite_tuner.backend import (
    ExtendedCompositeSquareEdge,
    ExtendedTransmon,
    QuantumDevice,
)

DAC_CODES = 2**18
# the lowest current of each range of an S4g's output and how far it reaches, in amperes, by the
# range's code
_DAC_RANGES = {0: (0.0, 50e-3), 2: (-50e-3, 100e-3), 4: (-25e-3, 50e-3)}


class SimulatedDacs:
    """The DAC chips of an SPI rack's S4g modules, under the driver's own code.

    Every output starts with the same range and code. `currents` holds each current that an
    output was at, in order.
    """

    def __init__(self, span: int, code: int) -> None:
        self._start = (span, code)
        self._held: dict[tuple, tuple[int, int]] = {}
        self._written_spans: dict[tuple, int] = {}
        self.currents = [_get_current(span, code)]

    def make_rack(self, name: str, _port: str, **_kwargs) -> SpiRack:
        """Makes a rack on these chips, with the arguments of the driver's `SpiRack`."""
        rack = SpiRack(name, "simulated", is_dummy=True)
        rack.spi_rack.write_data = self._write
        rack.spi_rack.read_data = self._read
        return rack

    def _write(self, module, chip, _mode, _speed, data) -> None:
        output, command = (module, chip, data[0] & 0xF), data[0] >> 4
        span, code = self._held.get(output, self._start)
        if command in (0b0010, 0b0110):
            self._written_spans[output] = data[2]
        elif command == 0b0111:
            code = data[1] << 10 | data[2] << 2 | data[3] >> 6
        if command in (0b0110, 0b0111):
            span = self._written_spans.pop(output, span)
            self._held[output] = (span, code)
            self.currents.append(_get_current(span, code))

    def _read(self, module, chip, _mode, _speed, data) -> list[int]:
        """Answers with what the output holds, not a range that was only written"""
        span, code = self._held.get((module, chip, data[0] & 0xF), self._start)
        if data[0] >> 4 == 0b1100:
            return [0, 0, span, 0]
        return [0, code >> 10, code >> 2 & 0xFF, (code & 0b11) << 6]


@contextmanager
def open_dummy_cluster(session):
    """A dummy cluster under the session's cluster name, opened as a caller would; closed on exit."""
    name = get_cluster_name(session)
    modules = session.cluster_config.hardware_description[name].modules
    cluster = Cluster(
        name,
        dummy_cfg={
            str(slot): ClusterType[f"CLUSTER_{module.instrument_type}"]
            for slot, module in modules.items()
        },
    )
    try:
        yield cluster
    finally:
        cluster.close()


def get_cluster_name(session):
    """The name of the session's first cluster."""
    return next(iter(session.cluster_config.hardware_description))


@contextmanager
def open_host_device(qubits, couplers, transmon_type=ExtendedTransmon):
    """A quantum device of the qubits and couplers, built as a caller would."""
    device = QuantumDevice("host")
    for qubit in qubits:
        device.add_element(transmon_type(qubit))
    for coupler in couplers:
        device.add_edge(ExtendedCompositeSquareEdge(*coupler.split("_")))
    yield device


def _get_current(span: int, code: int) -> float:
    lowest, reach = _DAC_RANGES[span]
    return lowest + code * reach / DAC_CODES
