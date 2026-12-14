<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

# Architecture

## Current executable surface

The checkout contains:

- repository validation tooling;
- dedicated tests;
- workflow definitions;
- native documentation.

Two domain components of SCPN QC HAL are implemented: the single-shot IQ capture reader `scpn_qc_hal.iq_capture` and its wire vocabulary `scpn_qc_hal.iq_wire`. The metadata lists them as the capabilities and the IQ capture readback schema as the only qualified record format; the claim inventory is empty.

## Intended data flow

1. **Observe.** A device snapshot is taken and its capabilities are recorded with the observation time.
2. **Decide.** A compiled request is checked against a fresh snapshot; the default decision is not to submit.
3. **Attempt.** On the separately approved route an attempt is recorded so that it can be recovered.
4. **Retrieve.** Measurement records are read through bounded readers and identified by digest.

## Ownership

**This project owns** the planned SCPN QC HAL records and their boundary rules.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| circuit compilation | SCPN QC Compiler |
| analysis of measured data | SCPN QC Analysis |
| independent result packaging | QPU Result Pack |

## Interpretation

- **No submit by default.** A decision to submit needs a fresh snapshot and an approved route.
- **Readers are offline.** Reading a capture file is not hardware access.

Read [the documentation architecture](docs/ARCHITECTURE.md) for the planned records, domain rules and schema identifiers.
