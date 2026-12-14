<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

# Validation

This checkout's repository foundation is under qualification. Another repository's tests or coverage do not qualify it.

**Not qualified here:**

- any registered record schema;
- any device access, submission or recovery;
- parity with SCPN Quantum Control.

## Maintained scope

The Python repository controls and their dedicated tests are enrolled in:

- Ruff linting and formatting;
- strict mypy;
- native NumPy-style documentation;
- statement and branch coverage.

**Coverage target:** full meaningful coverage of every maintained source file.

**Test surface:** each repository control exposes a public entry point tested on both success and refusal paths.

## IQ capture

`scpn_qc_hal.iq_capture`, run as `scpn-qc-hal iq-capture read`, reads one bounded single-shot IQ capture.

**What its tests establish** (`tests/test_iq_capture.py`, `tests/test_command.py`):

- raw waveforms are integrated with the declared weights over the declared window, and an integrated capture carrying the filter output gives the same shots;
- the capture must name the exact metadata bytes; another unit, axis order, convention, evidence class or representation is refused;
- the limits are exact at their bounds: 4,096 samples per waveform, 256 blocks and 16,384 shots;
- repeated block or shot identifiers, mixed calibration, a reversed or empty window, zero weights and out-of-range labels are each refused for their stated reason;
- every readback satisfies the schema `scpn_qc_hal.iq_capture_readback.v1`, whose packaged copy is byte-identical to the repository's, and a changed readback does not.

**Limits.** The tests use synthetic captures. No device is contacted and no acquisition is authenticated.

## IQ wire vocabulary

`scpn_qc_hal.iq_wire` is the byte-level vocabulary the IQ profiles share.

**What its tests establish** (`tests/test_iq_wire.py`):

- a regular file of exactly 4 MiB is read and one byte more is refused; a directory and a named pipe are refused;
- a document is one closed, versioned JSON object with unique keys within the size limit;
- identifiers, integers at their inclusive bounds, finite numbers and coordinate pairs are read exactly, and booleans, text, huge and non-finite values are refused.

**Installed artefact.** The preflight builds the wheel offline from the hash-locked environment, installs it in a fresh environment outside the checkout and runs the command from the installed package. It also checks that two builds from separate exports are byte-identical, and that removing or weakening any decision guard of the package makes a test fail.

## Local and CI entry points

- **Environment:** the selected interpreter and hash-locked dependencies in [Contributing](CONTRIBUTING.md).
- **Named make targets:** inspect their declared local scopes only.
- **Full runs:** full `make ci` and `make preflight` belong in CI or in an admitted pre-push environment.
- **Partial preflight:** records omitted checks as not run and never clears whole-repository acceptance.
- **Public CI:** runs on public material only.

## Evidence limits

- **Readers.** A validated capture file says nothing about how or whether it was acquired on hardware.
- **Workflows.** A static workflow policy check is not hosted execution.

**The maintained repository controls do not establish:**

- domain correctness;
- a release or DOI;
- hosted acceptance.
