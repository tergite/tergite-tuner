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

"""Schema for the ``cluster_config.json`` file."""

from functools import cache
from typing import Any

from pydantic import model_validator

from tergite_tuner.backend import QbloxHardwareCompilationConfig
from tergite_tuner.utils.logging import logger

CONFIG_TYPE = QbloxHardwareCompilationConfig.__name__


class ClusterConfig(QbloxHardwareCompilationConfig):
    """The qblox cluster's hardware compilation config, validated by qblox-scheduler."""

    @model_validator(mode="before")
    @classmethod
    def replace_quantify_config_type(cls, data: Any) -> Any:
        """Accepts quantify-scheduler's ``config_type``, the class's import path."""
        if isinstance(data, dict):
            config_type = str(data.get("config_type", ""))
            if config_type.endswith(f".{CONFIG_TYPE}"):
                _log_deprecated_config_type(config_type)
                data = {**data, "config_type": CONFIG_TYPE}
        return data


@cache
def _log_deprecated_config_type(config_type: str) -> None:
    """Logs, once per name, that ``config_type`` is deprecated."""
    logger.warning(
        f"cluster_config 'config_type' {config_type!r} is deprecated;"
        f" use {CONFIG_TYPE!r}"
    )
