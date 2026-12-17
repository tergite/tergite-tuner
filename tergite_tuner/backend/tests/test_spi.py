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
"""Tests of the SPI rack that biases the couplers."""

from contextlib import contextmanager

import pytest
from qcodes.instrument import Instrument

from tergite_tuner.backend import spi
from tergite_tuner.backend.spi import SpiDAC
from tergite_tuner.tests.utils.hardware import DAC_CODES, SimulatedDacs
from tergite_tuner.utils.types.enums import MeasurementMode, SPIMode

COUPLER = "q11_q12"
UNIPOLAR, WIDE, NARROW = 0, 2, 4
# of an output in the range from -25 to 25 mA, in amperes
STEP = 50e-3 / DAC_CODES


@pytest.fixture
def real_session(session_context):
    return session_context.model_copy(
        update={
            "cluster_mode": MeasurementMode.real,
            "spi_mode": SPIMode.real,
            "spi_serial_port": "/dev/null",
        }
    )


@pytest.mark.parametrize(
    "span, code",
    [
        # as a rack is after a restart
        (UNIPOLAR, 0),
        (UNIPOLAR, DAC_CODES // 50),
        (WIDE, DAC_CODES // 2),
        (WIDE, DAC_CODES * 51 // 100),
        (NARROW, DAC_CODES * 48 // 100),
    ],
)
def test_opening_the_rack_keeps_a_couplers_current(
    real_session, monkeypatch, span, code
):
    dacs = SimulatedDacs(span, code)

    with _opened(dacs, real_session, monkeypatch) as rack:
        dac = rack.dacs_dictionary[COUPLER]

        assert dac.span() == "range_min_bi"
        assert dac.current() == pytest.approx(dacs.currents[0], abs=STEP)
    assert dacs.currents == pytest.approx(
        [dacs.currents[0]] * len(dacs.currents), abs=STEP
    )


def test_opening_the_rack_refuses_a_current_outside_the_range(
    real_session, monkeypatch
):
    dacs = SimulatedDacs(WIDE, DAC_CODES * 9 // 10)

    with (
        pytest.raises(ValueError, match="outside the range"),
        _opened(dacs, real_session, monkeypatch),
    ):
        pass

    assert len(dacs.currents) == 1


@contextmanager
def _opened(dacs, session, monkeypatch):
    """The tuner's rack on the simulated DACs, closed on exit as any other instrument is."""
    monkeypatch.setattr(spi, "SpiRack", dacs.make_rack)
    try:
        yield SpiDAC([COUPLER], session)
    finally:
        Instrument.close_all()
