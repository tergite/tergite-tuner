# Change log

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/)
and this project follows versions of format `{year}.{month}.{patch_number}`.

## [Unreleased]

## [2026.12.2] - 2026-12-17

### Added

- Added tests that run nodes in the real cluster mode on tergite-twin's digital twin of the cluster and find its chip's
  parameters; no test played a node's compiled programs, as the dummy mode makes up each node's data

## [2026.12.1] - 2026-12-17

### Fixed

- Kept each coupler's current as the SPI rack is opened, in a recalibration too: setting the output's range took it to
  -25 mA after a restart of the rack, or changed a current left in another range

## [2026.12.0] - 2026-12-16

### Changed

- [BREAKING] Moved from quantify-scheduler 0.22 to qblox-scheduler 1.0.0b6 and qblox-instruments 1.3, as bragi-quantum uses; a `quantum_device` passed in must now hold qblox-scheduler elements, and qubit bring-up spectroscopy sweeps 701 points instead of 821. On Linux, importing the tuner needs `libGL` (`libgl1` on Debian), which qblox-scheduler loads

## [2026.10.1] - 2026-12-15

### Fixed

- Ignored the unset values of a session's `calibration`, which JSON holds as nulls: a run starting from such results replaced
  the device config's values with them and failed when its readout compiled
- Set `measure_2state_opt`'s durations and delay in `device_config.example.toml`; a device set up from it read two states with
  quantify-scheduler's 300 ns defaults
- Published to Test PyPI when `SHOULD_PUBLISH_TO_STAGING` is set; the upload named an address where twine takes a repository's name, so it failed and stopped the release before PyPI

## [2026.10.0] - 2026-12-02

This is part of the tergite release v2026.10.0.

### Added

- Analysed AllXY: each pulse pair's |1> population against the ideal gates', with their mean deviation stored as `all_xy_error`; the node raised `NotImplementedError`
- Logged how long each node's compile, measurement and analysis take, so a run's log shows where its time went
- Wrote each run's results to `results.json` in its folder, which a later session takes as its `calibration`, unless `keep_data_files=False`
- Created a GitHub release for each tag, with its CHANGELOG.md section as the notes, a pre-release for a release candidate; a tag without a section now fails before it is published to PyPI
- Added snapshots of every node's default sweeps and device-compiled schedules, checked by `test_schedule_snapshots.py`; where a changed schedule golden only said a node's program moved, the test now names the pulse, setting and time that did
- Added goldens of what each node's saved figures draw for its recorded dataset, checked by `test_figure_goldens.py`: each axis's artists, labels, limits, colours and sizes, where the reanalysis goldens pin only the stored values
- Added `cluster` and `coordinator` arguments to `tune_device` and `run_node`, to run on a cluster the caller already holds; the tuner neither resets nor closes it
- Added a `quantum_device` argument to `tune_device` and `run_node`, to run on the caller's own transmons and coupler edges, which each node sets from the session's state and sets back when it ends, building those it lacks; tergite-backend had to remove its transmons before a recalibration and reload them afterwards, as the tuner's took the same names

### Changed

- Removed `NodeEnum.PROCESS_TOMOGRAPHY_SSRO`, whose node could not run and was left out of the node map, with the unused reset chevron node
- Read the TOML config files with Python's `tomllib`; a malformed one raises `tomllib.TOMLDecodeError` where it raised `toml.TomlDecodeError`, and `toml`, `h5py` and `requests` are no longer direct dependencies
- Moved the transmon, coupler edge, extended gates and device helpers from `tergite_tuner.utils.types.extended_*` and `tergite_tuner.lib.utils.device` to `tergite_tuner.backend`
- Waited for a schedule's estimated duration plus `cluster_timeout` before raising, instead of a fixed hour, and dropped the progress bar, which only slept for the estimate
- Replaced `tergite_tuner.tuner.HardwareManager` and the nodes' `lab_instr_coordinator` and `spi_manager` with `tergite_tuner.backend.Hardware`, which a node reaches as `node.hardware`
- Gave the dummy cluster the modules in the cluster config's `hardware_description`; it had 15 QCM-RF and 2 QRM-RF modules whatever the config said
- [BREAKING] Defined each node as a `NodeSpec` in `tergite_tuner.lib.nodes.DEFAULT_NODE_SPECS`, replacing the node classes, `BaseNode`, `QubitNode`, `CouplerNode`, the analysis base classes and `DEFAULT_NODE_CLS_MAP`; custom nodes go in the session's `node_specs`, which replaces `node_cls_map`
- Skipped the pause between T1 and T2 repetitions on a dummy cluster
- [BREAKING] Requires Python 3.13 or later, as tergite-backend does, instead of 3.12; pip refused the package on 3.13 before
- [BREAKING] Loaded every config file with `tergite_tuner.config.types.load_config(model, path)`, replacing `from_toml` and `from_json`; `NodeConfig` and `SpiConfig` are read through `.root`, as they no longer index like dicts
- [BREAKING] Wrote each run's node folders, or a recalibration's files, into a folder of the run's own in `data_dir`, which `keep_data_files=False` deletes; it deleted all of `data_dir`, and `reanalyse` deleted the dataset it re-analysed, so `reanalyse` no longer takes `keep_data_files`
- [BREAKING] Read the session with pydantic-settings, so an environment variable now wins over the `.env` file, as in Docker, and `SessionContext(...)` reads the environment too; `pydantic-settings` replaces `python-dotenv` as a dependency
- [BREAKING] Kept the device's values and calibration statuses in the session, which starts from the device config with an earlier run's results, passed as `calibration`, over it; every run wrote the device config over Redis, so only values the config lacked carried over. `redis_url`, `RedisStore` and the `redis` dependency are gone
- Marked a node `not_calibrated` on an element its analysis failed on, where it kept the element's earlier status
- Defaulted `SessionContext.ignored_nodes` and `node_dag_edges` to `None`, which the run reads as the default graph's
- Required pydantic 2.11.3 and pydantic-settings 2.9.1 or later, below 3, instead of their 2.11 and 2.9 series; an application that installs the tuner could not use a newer pydantic-settings
- Named the result models in `tergite_tuner.export` for what they hold: `QubitResults` and `CouplerResults` are public, replacing the private `_QubitInRedis` and `_CouplerInRedis`, and the JSON they read and write is unchanged
- Gave the public functions and classes Google-style docstrings, saying what each does for the caller, its arguments, what it returns and what it raises; those in the modules `feature/qblox-scheduler` rewrites come once it is merged
- Changed the code formatter from black to `ruff format`, the tool that already lints the code; contributors run `ruff format` where they ran black, which is no longer a dev dependency
- Changed the README to a short quick start that tunes a qubit on a dummy cluster, with configuration, the entry points and the open work each in a page under `docs/`, and the testing and code conventions moved from DESIGN.md to CONTRIBUTING.md
- [BREAKING] Changed every node's analysis to a function that returns its fits and what its plot draws, removing `ElementAnalysis`, `CouplerAnalysis`, `get_class_analyser`, `get_coupler_analyser`, `plot_class_analysis` and `save_coupler_figures`; a coupler node's figures are drawn from its fits by `get_coupler_figure_saver` as they are saved, so a run with `save_plot` off no longer draws them
- [BREAKING] Changed the tuner to close the cluster and SPI rack it opens when a run ends, and to raise `InstrumentNameTakenError` when the cluster's name is taken, instead of closing every cluster in the process, tergite-backend's included

### Fixed

- Rounded CZ chevron's working durations down to 4 ns from whole nanoseconds; floating-point division turned an exact 100 ns into 99, and so 96
- Logged each run to the console at `STDOUT_LOG_LEVEL` and to `tergite_tuner.log` in its folder at `FILE_LOG_LEVEL`; both settings were ignored and the tuner set up no logging, and importing it made `ExtendedLogger` the class of every logger made after
- Failed the T2 and CZ RB fits on data they cannot fit, where they raised `ZeroDivisionError`: a T2 repetition with no oscillation, a CZ RB standard decay fitted to zero
- Stored qubit spectroscopy vs current's results and status under its own name; they went under `coupler_anticrossing`, so the node was never in spec
- Prepared |2> in resonator spectroscopy with the calibrated ef motzoi, as the readout optimizations do; its ef π pulse had none
- Set qubit 01 spectroscopy's pulse to 3 µs and amplitude 0.03 in `node_config.example.toml`; its five 6 µs amplitudes overflowed the sequencer's waveform memory
- Ran purity benchmarking, whose schedule raised `TypeError`; its sweep also gave its 128, 256 and 512 lengths up as calibration points, so they were never measured
- Applied the session options of `run_node`, `tune_device`, `reanalyse` and `generate_calib_seed_file` to a session passed in, setting them over its values; they were ignored, so tergite-backend's one-qubit-at-a-time recalibration ran every qubit
- Raised `ClusterUnreachableError` when the cluster refuses the connection, instead of exiting the calling program
- Kept the caller's matplotlib backend; every node switched it, to TkAgg when `save_plot` was set, which fails on a headless machine
- Restored quantify-scheduler's grid-time tolerance after each compile; every compile raised it for the rest of the calling program
- Gave every node a dummy dataset; dummy mode raised `AttributeError` on punchout, NRabi12, T1, T2, T2 echo, AllXY, purity benchmarking and two spectroscopies
- Read only the session's own fields from the environment; `SessionContext.from_env` copied every environment variable, secrets included, into the session
- Applied a qubit's own section of the node config (`[node.q01]`) over its `all` section; only `all` reached the qubits before
- Drove each qubit with its own pulse duration in Rabi oscillations and three-state readout amplitude optimization; every qubit took the last qubit's
- Used `long_square_pulse` for spectroscopy pulses longer than 6.5 µs in amplitude spectroscopy; such pulses raised `UnboundLocalError`
- Matched `read_result`'s session fields exactly; it returned fields whose name merely appeared inside a touched one (RB's `fidelity` for `purity_fidelity`) and dropped flat fields' `_error` values
- Raised the instruments' errors while running a schedule, which a background thread swallowed, so a measurement that failed to start went on to analyse whatever acquisitions the instrument held
- Stored the fitted `Ql_1` in resonator spectroscopy 1, where a frequency was stored, and failed the analysis when the resonator fit raises instead of crashing with `AttributeError`
- Failed punchout when no resonator fit succeeds, where it stored `None` as a successful amplitude, and plotted its fitted frequencies against amplitude instead of the swapped axes
- Reset and excited only each coupler's own qubits in CZ parametrization; with several couplers, every coupler's loop drove all of their qubits
- Interleaved the CZ only in two-qubit RB's interleaved mode, where the order of `interleave_modes` decided it, and raised `ValueError` for more than one coupler instead of silently benchmarking only the first
- Shifted no phase for a CZ's uncalibrated (NaN) phase correction; the check for it never matched, so the CZ shifted the qubit's clock by NaN
- Fixed a node run on some of a session's qubits building the couplers of the others into its device, which then failed to compile: tergite-backend's Ramsey 12, one qubit at a time, failed on any device with couplers
- Fixed qubit spectroscopy of several amplitudes failing to compile at its 6 us pulses, whose soft square waveforms of four amplitudes overflow a sequencer's memory: it plays long square pulses beyond 4 us
- Fixed `uv sync` and `pip install` picking Python 3.14, on which the pinned pydantic-core does not build; the package now requires Python 3.13
- Fixed a measurement that raised mid-sweep leaving its external settings as its last point set them: coupler spectroscopy left a coupler at a swept current, up to 3.1 mA, until the next run
- Fixed coupler spectroscopy in a recalibration, the default, setting every coupler's current to 0 A as it ended, though it had set none: the couplers stayed off their parking currents for the rest of the run
- Fixed a run with `keep_data_files=False`, as tergite-backend's recalibration runs each node, keeping its folder, log and datasets in `data_dir` when it raised; it deletes them however it ends
- Fixed CZ chevron keeping a working point whose sine fit stopped unconverged at lmfit's 10,000 evaluations: where it stopped differed from run to run, so the recorded q13_q14 chevron's last point came out as 284 ns, near 0 ns or not at all; such fits are now rejected

## [2026.10.0-rc.13] - 2026-11-16

### Added

- Added a `quantum_device` argument to `tune_device` and `run_node`, to run on the caller's own transmons and coupler edges, which each node sets from the session's state and sets back when it ends, building those it lacks; tergite-backend had to remove its transmons before a recalibration and reload them afterwards, as the tuner's took the same names

## [2026.10.0-rc.12] - 2026-11-16

### Added

- Added `cluster` and `coordinator` arguments to `tune_device` and `run_node`, to run on a cluster the caller already holds; the tuner neither resets nor closes it

### Changed

- [BREAKING] Changed the tuner to close the cluster and SPI rack it opens when a run ends, and to raise `InstrumentNameTakenError` when the cluster's name is taken, instead of closing every cluster in the process, tergite-backend's included

## [2026.10.0-rc.11] - 2026-11-11

### Added

- Added goldens of what each node's saved figures draw for its recorded dataset, checked by `test_figure_goldens.py`: each axis's artists, labels, limits, colours and sizes, where the reanalysis goldens pin only the stored values

### Changed

- [BREAKING] Changed every node's analysis to a function that returns its fits and what its plot draws, removing `ElementAnalysis`, `CouplerAnalysis`, `get_class_analyser`, `get_coupler_analyser`, `plot_class_analysis` and `save_coupler_figures`; a coupler node's figures are drawn from its fits by `get_coupler_figure_saver` as they are saved, so a run with `save_plot` off no longer draws them

### Fixed

- Fixed CZ chevron keeping a working point whose sine fit stopped unconverged at lmfit's 10,000 evaluations: where it stopped differed from run to run, so the recorded q13_q14 chevron's last point came out as 284 ns, near 0 ns or not at all; such fits are now rejected

## [2026.10.0-rc.10] - 2026-11-10

### Fixed

- Fixed a measurement that raised mid-sweep leaving its external settings as its last point set them: coupler spectroscopy left a coupler at a swept current, up to 3.1 mA, until the next run
- Fixed coupler spectroscopy in a recalibration, the default, setting every coupler's current to 0 A as it ended, though it had set none: the couplers stayed off their parking currents for the rest of the run
- Fixed a run with `keep_data_files=False`, as tergite-backend's recalibration runs each node, keeping its folder, log and datasets in `data_dir` when it raised; it deletes them however it ends

## [2026.10.0-rc.9] - 2026-11-06

### Changed

- Changed the README to a short quick start that tunes a qubit on a dummy cluster, with configuration, the entry points and the open work each in a page under `docs/`, and the testing and code conventions moved from DESIGN.md to CONTRIBUTING.md

### Fixed

- Fixed `uv sync` and `pip install` picking Python 3.14, on which the pinned pydantic-core does not build; the package now requires Python 3.13

## [2026.10.0-rc.8] - 2026-11-05

### Added

- Added snapshots of every node's default sweeps and device-compiled schedules, checked by `test_schedule_snapshots.py`; where a changed schedule golden only said a node's program moved, the test now names the pulse, setting and time that did

## [2026.10.0-rc.7] - 2026-11-04

### Changed

- Changed the code formatter from black to `ruff format`, the tool that already lints the code; contributors run `ruff format` where they ran black, which is no longer a dev dependency

## [2026.10.0-rc.6] - 2026-11-04

### Fixed

- Fixed a node run on some of a session's qubits building the couplers of the others into its device, which then failed to compile: tergite-backend's Ramsey 12, one qubit at a time, failed on any device with couplers
- Fixed qubit spectroscopy of several amplitudes failing to compile at its 6 us pulses, whose soft square waveforms of four amplitudes overflow a sequencer's memory: it plays long square pulses beyond 4 us

## [2026.10.0-rc.5] - 2026-10-31

### Added

- Created a GitHub release for each tag, with its CHANGELOG.md section as the notes, a pre-release for a release candidate; a tag without a section now fails before it is published to PyPI

## [2026.10.0-rc.4] - 2026-10-31

### Changed

- Gave the public functions and classes Google-style docstrings, saying what each does for the caller, its arguments, what it returns and what it raises; those in the modules `feature/qblox-scheduler` rewrites come once it is merged

## [2026.10.0-rc.3] - 2026-10-31

### Changed

- Required pydantic 2.11.3 and pydantic-settings 2.9.1 or later, below 3, instead of their 2.11 and 2.9 series; an application that installs the tuner could not use a newer pydantic-settings
- Named the result models in `tergite_tuner.export` for what they hold: `QubitResults` and `CouplerResults` are public, replacing the private `_QubitInRedis` and `_CouplerInRedis`, and the JSON they read and write is unchanged

## [2026.10.0-rc.2] - 2026-10-31

### Added

- Analysed AllXY: each pulse pair's |1> population against the ideal gates', with their mean deviation stored as `all_xy_error`; the node raised `NotImplementedError`
- Logged how long each node's compile, measurement and analysis take, so a run's log shows where its time went
- Wrote each run's results to `results.json` in its folder, which a later session takes as its `calibration`, unless `keep_data_files=False`

### Changed

- [BREAKING] Back on quantify-scheduler 0.22 and qblox-instruments 0.14, which tergite-backend pins; 2026.10.0rc1 had moved to qblox-scheduler 1.0.0b8 and qblox-instruments 1.4, so a Cluster updated for it needs firmware that qblox-instruments 0.14 supports
- Removed `NodeEnum.PROCESS_TOMOGRAPHY_SSRO`, whose node could not run and was left out of the node map, with the unused reset chevron node
- Read the TOML config files with Python's `tomllib`; a malformed one raises `tomllib.TOMLDecodeError` where it raised `toml.TomlDecodeError`, and `toml`, `h5py` and `requests` are no longer direct dependencies
- Moved the transmon, coupler edge, extended gates and device helpers from `tergite_tuner.utils.types.extended_*` and `tergite_tuner.lib.utils.device` to `tergite_tuner.backend`
- Waited for a schedule's estimated duration plus `cluster_timeout` before raising, instead of a fixed hour, and dropped the progress bar, which only slept for the estimate
- Replaced `tergite_tuner.tuner.HardwareManager` and the nodes' `lab_instr_coordinator` and `spi_manager` with `tergite_tuner.backend.Hardware`, which a node reaches as `node.hardware`
- Gave the dummy cluster the modules in the cluster config's `hardware_description`; it had 15 QCM-RF and 2 QRM-RF modules whatever the config said
- [BREAKING] Defined each node as a `NodeSpec` in `tergite_tuner.lib.nodes.DEFAULT_NODE_SPECS`, replacing the node classes, `BaseNode`, `QubitNode`, `CouplerNode`, the analysis base classes and `DEFAULT_NODE_CLS_MAP`; custom nodes go in the session's `node_specs`, which replaces `node_cls_map`
- Skipped the pause between T1 and T2 repetitions on a dummy cluster
- [BREAKING] Requires Python 3.13 or later, as tergite-backend does, instead of 3.12; pip refused the package on 3.13 before
- [BREAKING] Loaded every config file with `tergite_tuner.config.types.load_config(model, path)`, replacing `from_toml` and `from_json`; `NodeConfig` and `SpiConfig` are read through `.root`, as they no longer index like dicts
- [BREAKING] Wrote each run's node folders, or a recalibration's files, into a folder of the run's own in `data_dir`, which `keep_data_files=False` deletes; it deleted all of `data_dir`, and `reanalyse` deleted the dataset it re-analysed, so `reanalyse` no longer takes `keep_data_files`
- [BREAKING] Read the session with pydantic-settings, so an environment variable now wins over the `.env` file, as in Docker, and `SessionContext(...)` reads the environment too; `pydantic-settings` replaces `python-dotenv` as a dependency
- [BREAKING] Kept the device's values and calibration statuses in the session, which starts from the device config with an earlier run's results, passed as `calibration`, over it; every run wrote the device config over Redis, so only values the config lacked carried over. `redis_url`, `RedisStore` and the `redis` dependency are gone
- Marked a node `not_calibrated` on an element its analysis failed on, where it kept the element's earlier status
- Defaulted `SessionContext.ignored_nodes` and `node_dag_edges` to `None`, which the run reads as the default graph's

### Fixed

- Rounded CZ chevron's working durations down to 4 ns from whole nanoseconds; floating-point division turned an exact 100 ns into 99, and so 96
- Logged each run to the console at `STDOUT_LOG_LEVEL` and to `tergite_tuner.log` in its folder at `FILE_LOG_LEVEL`; both settings were ignored and the tuner set up no logging, and importing it made `ExtendedLogger` the class of every logger made after
- Failed the T2 and CZ RB fits on data they cannot fit, where they raised `ZeroDivisionError`: a T2 repetition with no oscillation, a CZ RB standard decay fitted to zero
- Stored qubit spectroscopy vs current's results and status under its own name; they went under `coupler_anticrossing`, so the node was never in spec
- Prepared |2> in resonator spectroscopy with the calibrated ef motzoi, as the readout optimizations do; its ef π pulse had none
- Set qubit 01 spectroscopy's pulse to 3 µs and amplitude 0.03 in `node_config.example.toml`; its five 6 µs amplitudes overflowed the sequencer's waveform memory
- Ran purity benchmarking, whose schedule raised `TypeError`; its sweep also gave its 128, 256 and 512 lengths up as calibration points, so they were never measured
- Applied the session options of `run_node`, `tune_device`, `reanalyse` and `generate_calib_seed_file` to a session passed in, setting them over its values; they were ignored, so tergite-backend's one-qubit-at-a-time recalibration ran every qubit
- Raised `ClusterUnreachableError` when the cluster refuses the connection, instead of exiting the calling program
- Kept the caller's matplotlib backend; every node switched it, to TkAgg when `save_plot` was set, which fails on a headless machine
- Restored quantify-scheduler's grid-time tolerance after each compile; every compile raised it for the rest of the calling program
- Gave every node a dummy dataset; dummy mode raised `AttributeError` on punchout, NRabi12, T1, T2, T2 echo, AllXY, purity benchmarking and two spectroscopies
- Read only the session's own fields from the environment; `SessionContext.from_env` copied every environment variable, secrets included, into the session
- Applied a qubit's own section of the node config (`[node.q01]`) over its `all` section; only `all` reached the qubits before
- Drove each qubit with its own pulse duration in Rabi oscillations and three-state readout amplitude optimization; every qubit took the last qubit's
- Used `long_square_pulse` for spectroscopy pulses longer than 6.5 µs in amplitude spectroscopy; such pulses raised `UnboundLocalError`
- Matched `read_result`'s session fields exactly; it returned fields whose name merely appeared inside a touched one (RB's `fidelity` for `purity_fidelity`) and dropped flat fields' `_error` values
- Raised the instruments' errors while running a schedule, which a background thread swallowed, so a measurement that failed to start went on to analyse whatever acquisitions the instrument held
- Stored the fitted `Ql_1` in resonator spectroscopy 1, where a frequency was stored, and failed the analysis when the resonator fit raises instead of crashing with `AttributeError`
- Failed punchout when no resonator fit succeeds, where it stored `None` as a successful amplitude, and plotted its fitted frequencies against amplitude instead of the swapped axes
- Reset and excited only each coupler's own qubits in CZ parametrization; with several couplers, every coupler's loop drove all of their qubits
- Interleaved the CZ only in two-qubit RB's interleaved mode, where the order of `interleave_modes` decided it, and raised `ValueError` for more than one coupler instead of silently benchmarking only the first
- Shifted no phase for a CZ's uncalibrated (NaN) phase correction; the check for it never matched, so the CZ shifted the qubit's clock by NaN

## [2026.06.0] - 2026-06-26

This is part of the tergite release v2026.06.0.

### Added

- Added the `delete_many()` and `prune_fields()` methods on the `RedisStore`
- Added default parking currents in device_config.example.toml

### Changed

- [BREAKING] Changed the output of `read_results` to return a stronger-typed `CalibrationResults`
  pydantic model instance
- [BREAKING] Renamed `read_session_results` to `read_results`
- [BREAKING] Renamed `extract_bcc_params` to `generate_calib_seed_file`
- [BREAKING] Changed `extract_bcc_params` (i.e. `generate_calib_seed_file`) to return no value
  and only work with writing to a toml file. If one wants the results in dict or json form,
  they can use the output of `read_results` and call `model_dumps` and `model_dumps_json` on it.
- Added a `session_only` parameter on `read_results` to allow getting all results in redis regardless
  of session if `session_only=True`
- Removed setting QOI's of nodes to nan and 0 before calibration runs
- Allowed passing a `QbloxHardwareCompilationConfig` instance as cluster_config in `SessionContext`

### Fixed

- Removed the hard-coded fixes for CZ local phases for reverse phase qubits
- Fixed value error Invalid type <class 'NoneType'> in generate_calib_seed_file()
- Fixed type error RandomizedBenchmarkingNodeAnalysis got two values for session
- Fixed error in saving coupler params in redis on the populate_node_parameters() function

## [2026.06.0-rc.5] - 2026-05-20

### Fixed

- Fixed error in saving coupler params in redis on the populate_node_parameters() function

## [2026.06.0-rc.4] - 2026-05-20

### Changed

- Allowed passing a `QbloxHardwareCompilationConfig` instance as cluster_config in `SessionContext`

## [2026.06.0-rc.3] - 2026-05-18

### Added

- Added default parking currents in device_config.example.toml

## [2026.06.0-rc.2] - 2026-05-18

### Added

- Added the `delete_many()` and `prune_fields()` methods on the `RedisStore`

### Changed

- Removed setting QOI's of nodes to nan and 0 before calibration runs

### Fixed

- Fixed value error  Invalid type <class 'NoneType'> in generate_calib_seed_file()
- Fixed type error RandomizedBenchmarkingNodeAnalysis got two values for session

## [2026.06.0-rc.1] - 2026-05-15

### Changed

- [BREAKING] Changed the output of `read_results` to return a stronger-typed `CalibrationResults` 
  pydantic model instance
- [BREAKING] Renamed `read_session_results` to `read_results`
- [BREAKING] Renamed `extract_bcc_params` to `generate_calib_seed_file`
- [BREAKING] Changed `extract_bcc_params` (i.e. `generate_calib_seed_file`) to return no value
  and only work with writing to a toml file. If one wants the results in dict or json form,
  they can use the output of `read_results` and call `model_dumps` and `model_dumps_json` on it.
- Added a `session_only` parameter on `read_results` to allow getting all results in redis regardless
  of session if `session_only=True`

### Fixed

- Removed the hard-coded fixes for CZ local phases for reverse phase qubits

## [2026.05.1] - 2026-05-12

### Fixed

- Fixed wrong structure of data in redis 'cs' collection on post-processing the node

### Changed

- Updated dependencies to match those in tergite-backend e.g. "quantify-scheduler~=0.22.2"
- Removed the `LOG_DIR` option on SessionContext so that all that is needed is the `DATA_DIR`
- Changed the `FIXED_DURATION_QUBITS` SessionContext option to `FIXED_DURATION_COUPLERS` since it is the couplers
  that would have the fixed duration, not the qubits.

## [2026.05.0] - 2026-05-09

### Added

- Added the `read_session_results` function to the entry point
- Added `keep_data_files` and `refresh_session` params to the entry point
  functions of `tune_device`, `reanalyse` and `run_node`
- Added the `is_recalibration` (`IS_RECALIBRATION`) SessionContext flag 
  to disable certain operations that would be destructive in a recalibration
- Added `run_node` function for running only a single calibration node.
- Public API exported from `tergite_tuner.__init__`:
  `tune_device`, `reanalyse`, `run_node` and
  `extract_bcc_params`. The first two replace the old
  `CalibrationSupervisor` class and accept an env-file path plus
  arbitrary `SessionContext` field overrides as kwargs.
- `SessionContext` (`config/session.py`): a single per-process pydantic
  model that carries every value driving a calibration run — env
  config, target node, qubits/couplers, redis connection, loaded
  configuration package — and is threaded through every Node and
  analysis Go-context style. `SessionContext.from_env(file, **kwargs)`
  merges values from a `.env` file with `os.environ` and explicit
  overrides.
- `Configuration`, `MetaConfigFile`, `DeviceConfigFile`,
  `NodeConfig`, `SpiConfig`, `ClusterConfig` pydantic models
  for typed loading and validation of every config file in a
  configuration package.
- `__NODE_ENUM_CLS_MAP__` and `__NODE_STR_CLS_MAP__` static lookup
  tables (`lib/nodes/__init__.py`) plus `__NODE_DEPENDENCIES__` —
  replace the dynamic-reflection `NodeFactory` and the module-level
  `GRAPH_DEPENDENCIES` / `CALIBRATION_GRAPH` globals.
- `loaded_redis(redis_connection, path)` context manager — replaces
  the `@with_redis` decorator.
- `extract_bcc_params(...)` accepts `format="dict" | "json"
  | "toml"` and an optional `output` path. The seed shape is now a
  pydantic model (`CalibrationSeed`) with the static unit labels as
  field defaults.
- Added `examples` folder
- Added `FIXED_DURATION_QUBITS` env variable for setting qubits with
  fixed duration working points for CZ calibration
- Added back the `Rx_12` gate in the `extended_gates` module

### Changed

- Changed the storage to use `RedisStore`, a wrapper around redis
  which puts the data persistence code in one layer
- Enabled passing the node_dag_edges, ignored_nodes and node_cls_map 
  as arguments in the entry point functions, defaulting to the 
  constants `DEFAULT_IGNORED_NODES`, `DEFAULT_NODE_CLS_MAP`,
  and `DEFAULT_NODE_DAG_EDGES,` in the nodes package.
- Moved example config files to the root of the project
- Enabled loading of the config as either objects, dicts, or files (file paths)
- Renamed to project fork to tergite-tuner
- Stripped away all code that is not relevant for running this app as
  a library; the calibration entry points are now plain functions
  rather than a `CalibrationSupervisor` class.
- Removed the dynamic-reflection `NodeFactory` in favour of the
  static `__NODE_ENUM_CLS_MAP__`. `NodeManager` now accepts
  `node_enum_cls_map`, `ignore_nodes`, and `node_dependencies`
  constructor kwargs (defaulting to the canonical maps) and builds
  its `nx.DiGraph` itself.
- `NodeEnum` is now a `str, Enum` keyed by the lowercase canonical
  node name; redis hash fields, log lines, and exported payloads use
  that string consistently.
- Removed all chart/plot code from the calibration pipeline. The
  library is now headless-safe: no `colorama` ANSI escapes, no
  matplotlib backend setup, no `plotter()` methods on analyses, no
  `figures_dictionary` plumbing, and no `plotting` field on
  `SessionContext`.
- Replaced the dynamic global state (`SESSION`, `REDIS_CONNECTION`,
  `CONFIG`) with explicit dependency injection via `SessionContext`.
- `REDIS_PORT` env var replaced with `REDIS_URL`.
- `lib/utils/graph.py`'s topological-order helpers are now generic
  over a `_T` TypeVar and require `exclude_nodes` to be an explicit
  iterable; module-level `GRAPH_DEPENDENCIES` / `CALIBRATION_GRAPH` /
  `EXCLUDED_NODES` / `filtered_topological_order` deleted.
- `conftest.py` moved to the repository root so it is no longer
  shipped with the built wheel.
- Made `session: SessionContext` arg on Analysis classes mandatory
- Removed the `data` folder in the lib directory
- Moved data files of nodes to their individual folders
- Moved redis to the `storage` pacakge
- Renamed `io` utils to `fs` and moved it to the storage package

### Removed

- `scripts/` folder (`calibration_supervisor.py`, `export_to_bcc.py`,
  `migrate_qblox_hardware_configuration.py`,
  `calibration_seed_template.toml`).
- `lib/utils/node_factory.py`, `utils/misc/reflections.py`,
  `lib/base/utils/figure_utils.py`.
- The `calibration_seed_template.toml` that used to ship with the
  package — the seed shape is now expressed as a pydantic model.
- Stale fixture data: `default_device_under_test_copy/`,
  `21-39-55_cz_rb-SUCCESS/`, per-node `tests/data*` and
  `tests/results` directories that were no longer referenced, and
  ~30 stray fixture files (~22 MB).
- `process_tomography` from the canonical class map until the missing
  `Rxy_12` extended-gate import is restored; its `NodeEnum` member
  remains but no class is registered.
- Removed `decorators` and `helpers` that are no longer used in the actual code (vs in tests)

## [2026.03.0] - 2026-03-06

- No Change

## [2025.12.0] - 2026-03-16

### Added

- Backup functions for redis storage
- Motzoi parameter for DRAG pulse in tergite SDK
- CLI endpoint for automatic mixer calibration

### Changed

- Removed development folder (can still be accessed in the git history)
- Replaced MSS update script with BCC calibration seed script
- Refactored CZ Parametrization node
- Added CZ Chevron node
- Added CZ local phases node
- Removed quickstart endpoint
- Moved scripts that handle SPI operations to the CLI
- Cleanup of the BaseNode
- Interface for measurement types
- Wizard for the hardware configuration

### Fixed

- Fixes in the n_rabi_12_oscillations
- Improvements in how coupler data is loaded from redis
- Cleanup unused scripts and modules

## [2025.09.0] - 2025-09-16

### Added

- Datasets from IQT Nordics

### Changed

- Data browser uses plotly instead of PyQT and integrates better with CLI
- Run single calibration node in re-analysis
- Migrated documentation from Quarto to MkDocs Material.

### Fixed

- Simplify GitLab pipeline

## [2025.06.0] - 2025-06-16

### Added

- Better labelling for the analysis output plots

### Added

- Analysis for the punchout node

### Changed

- Upgrade Python to version 3.12
- Migration from poetry to setuptools
- Make external samplespace multidimensional

### Fixed

- Reduced the packaged library size to below pypi's limit by using a `MANIFEST.in` file

## [2025.03.0] - 2025-05-16

### Added

- Advanced logging
- Debugging endpoint
- Quickstart endpoint to generate templates semi-automatically

### Changed

- Rename all node class names to camel case
- Re-analysis is more user-friendly
- Make pipeline more modular
- Improved node documentation

### Fixed

## [2024.12.0] - 2024-12-12

### Added

- Dataset browser
- ScheduleNode and ExternalParameterSweepNode as subclasses of BaseNode
- DeviceManager class
- Configuration packages
- Advanced decorators for pytest

### Changed

- Migrated cli from click to typer
- Switch to quantify-scheduler version 0.21.2
- Switch to qblox-instruments version 0.14.1 (qblox-firmware should be 9.0.1)
- Upgrade to Python version 3.10

## [2024.09.0] - 2024-09-16

### Added

- superconducting_qubit_tools as conditional dependency
- Calibration node for purity benchmarking
- Redis storage manager
- GitLab CI/CD

### Changed

- Refactoring of the node classes to allow hierarchical class structures

### Fixed

## [2024.04.0] - 2024-05-29

This is part of the tergite release v2024.04 that updates the full pipeline for state discrimination hardware
calibration

### Added

- All research-related features regarding the calibration of a CZ gate
- Updater to push calibration values as a backend to MSS/database

### Changed

- Improved command line interface
- Renamed from tergite-acl to tergite-tuner
- Updated the contribution guidelines and government model statements

### Fixed

## [2024.02.0] - 2024-03-19

This is part of the tergite release v2024.02 which introduces authentication, authorization and accounting to the
tergite stack.

No major change except for the versions.

### Added

### Changed

### Fixed

## [2023.12.0] - 2024-03-14

This is part of the tergite release v2023.12.0 that is the last to
support [Labber](https://www.keysight.com/us/en/products/software/application-sw/labber-software.html).
Labber is being deprecated.

### Added

- Initial release of the automatic calibrator

### Changed

### Fixed

### Contributors

- Eleftherios Moschandreou
- Stefan Hill
- Liangyu Chen
- Tong Liu
- Martin Ahindura
- Michele Faucci Giannelli