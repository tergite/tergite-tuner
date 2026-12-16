# This code is part of Tergite
#
# (C) Copyright Eleftherios Moschandreou 2023, 2026
# (C) Copyright Liangyu Chen 2023, 2024
# (C) Copyright Abdullah Al Amin 2026
#
# This code is licensed under the Apache License, Version 2.0. You may
# obtain a copy of this license in the LICENSE.txt file in the root directory
# of this source tree or at http://www.apache.org/licenses/LICENSE-2.0.
#
# Any modifications or derivative works of this code must retain this
# copyright notice, and modified files need to carry a notice indicating
# that they have been altered from the originals.
from typing import Literal, NamedTuple

from qblox_scheduler.backends.graph_compilation import (
    DeviceCompilationConfig,
    OperationCompilationConfig,
)
from qblox_scheduler.device_under_test.transmon_element import (
    BasicTransmonElement,
    DispersiveMeasurement,
    ReferenceMagnitude,  # noqa: F401  pydantic resolves the submodules' forward references here
    RxyDRAG,
)
from qblox_scheduler.operations import (
    measurement_factories,
    pulse_factories,
    pulse_library,
)
from qblox_scheduler.structure.model import Numbers, Parameter

from tergite_tuner.backend.gates import R12, ExtendedClocksFrequencies, Spec
from tergite_tuner.backend.pulse_factories import convert_motzoi_to_beta


class Readout(NamedTuple):
    """A readout operation: the submodule its parameters are in, and its clock's suffix."""

    parameters: str
    clock: str
    should_threshold: bool
    should_label_feedback: bool


READOUTS = {
    "measure_1": Readout("measure", "ro1", True, False),
    "measure_2": Readout("measure", "ro2", False, False),
    "measure_2state_opt": Readout("measure_2state_opt", "ro_2st_opt", True, True),
    "measure_3state_opt": Readout("measure_3state_opt", "ro_3st_opt", False, True),
}


class ExtendedRxyDRAG(RxyDRAG):
    # quantify-scheduler's D_amp of the DRAG pulse; it replaces the inherited beta
    motzoi: float = Parameter(
        initial_value=0.0,
        vals=Numbers(min_value=-1, max_value=1),
    )


class ExtendedTransmon(BasicTransmonElement):
    element_type: Literal["ExtendedTransmon"] = "ExtendedTransmon"
    rxy: ExtendedRxyDRAG
    measure_1: DispersiveMeasurement
    measure_2: DispersiveMeasurement
    measure_2state_opt: DispersiveMeasurement
    measure_3state_opt: DispersiveMeasurement
    r12: R12
    spec: Spec
    extended_clock_freqs: ExtendedClocksFrequencies

    def generate_device_config(self) -> DeviceCompilationConfig:
        elements = self._generate_config()
        operations = elements[self.name]
        operations["Rxy"].factory_kwargs["beta"] = convert_motzoi_to_beta(
            self.rxy.motzoi, self.rxy.duration
        )
        for name, readout in READOUTS.items():
            operations[name] = self._get_readout_config(readout)
        operations["r12"] = OperationCompilationConfig(
            factory_func=pulse_factories.rxy_drag_pulse,
            factory_kwargs={
                "amp180": self.r12.ef_amp180,
                "beta": convert_motzoi_to_beta(
                    self.r12.ef_motzoi, self.r12.ef_duration
                ),
                "port": self.ports.microwave,
                "clock": f"{self.name}.12",
                "duration": self.r12.ef_duration,
            },
            gate_info_factory_kwargs=["theta", "phi"],
        )
        operations["spec"] = OperationCompilationConfig(
            factory_func=pulse_factories.rxy_drag_pulse,
            factory_kwargs={
                "spec_amp": self.spec.spec_amp,
                "spec_ampl_optimal": self.spec.spec_ampl_optimal,
                "spec_ampl_12_optimal": self.spec.spec_ampl_12_optimal,
                "spec_duration": self.spec.spec_duration,
            },
            gate_info_factory_kwargs=["theta", "phi"],
        )
        return DeviceCompilationConfig.model_validate(
            {"elements": elements, "clocks": self._get_clocks(), "edges": {}}
        )

    def _get_clocks(self) -> dict[str, float]:
        return {
            f"{self.name}.01": self.clock_freqs.f01,
            f"{self.name}.12": self.clock_freqs.f12,
            f"{self.name}.ro": self.clock_freqs.readout,
            f"{self.name}.ro1": self.extended_clock_freqs.readout_1,
            f"{self.name}.ro2": self.extended_clock_freqs.readout_2,
            f"{self.name}.ro_2st_opt": self.extended_clock_freqs.readout_2state_opt,
            f"{self.name}.ro_3st_opt": self.extended_clock_freqs.readout_3state_opt,
        }

    def _get_readout_config(self, readout: Readout) -> OperationCompilationConfig:
        """A dispersive measurement with ``readout``'s parameters, on its own clock."""
        measure = getattr(self, readout.parameters)
        factory_kwargs = {
            "port": self.ports.readout,
            "clock": f"{self.name}.{readout.clock}",
            "pulse_type": measure.pulse_type,
            "pulse_amp": measure.pulse_amp,
            "pulse_duration": measure.pulse_duration,
            "acq_delay": measure.acq_delay,
            "acq_duration": measure.integration_time,
            "acq_channel": measure.acq_channel,
            "acq_protocol_default": "SSBIntegrationComplex",
            "reset_clock_phase": measure.reset_clock_phase,
            "reference_magnitude": pulse_library.ReferenceMagnitude.from_parameter(
                measure.reference_magnitude
            ),
            "acq_weights_a": measure.acq_weights_a,
            "acq_weights_b": measure.acq_weights_b,
            "acq_weights_sampling_rate": measure.acq_weights_sampling_rate,
        }
        if readout.should_threshold:
            factory_kwargs["acq_rotation"] = measure.acq_rotation
            factory_kwargs["acq_threshold"] = measure.acq_threshold
        gate_info = ["acq_channel_override", "coords", "bin_mode", "acq_protocol"]
        if readout.should_label_feedback:
            gate_info.append("feedback_trigger_label")
        return OperationCompilationConfig(
            factory_func=measurement_factories.dispersive_measurement_transmon,
            factory_kwargs=factory_kwargs,
            gate_info_factory_kwargs=gate_info,
        )
