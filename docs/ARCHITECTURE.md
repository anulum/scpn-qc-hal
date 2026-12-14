<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

# Repository architecture

## Current executable tooling

**What it contains:** the repository's metadata, source-provenance, workflow, dependency-alignment, documentation, inventory and preflight controls.

**What each control does:** it inspects its fixed, declared local scope.

**What received metadata cannot do:** select another acceptance policy or grant domain authority.

Foundation qualification is in progress.

## Intended domain boundaries

| Record | Responsibility | Required evidence |
| --- | --- | --- |
| IQ capture readback | Identity and cardinalities of one validated single-shot IQ capture | Hashes of the exact metadata and capture bytes |
| Device snapshot | A device's reported state at one observed time | Provider, device and observation time stated |
| Capability record | What a device supports under one snapshot | Bound to its snapshot by digest |
| Submission decision | Whether a compiled request may be submitted, and why | Fresh snapshot and matched capabilities |
| Attempt receipt | One execution attempt with what is needed to recover it | Job identity and recovery state |

## Isolation

- **No credentials.** Provider credentials stay outside this package and its records.
- **Dependencies.** A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

## Planned record schemas

- `scpn_qc_hal.iq_capture_readback.v1`
- `scpn_qc_hal.device_snapshot.v1`
- `scpn_qc_hal.capability_record.v1`
- `scpn_qc_hal.submission_decision.v1`
- `scpn_qc_hal.attempt_receipt.v1`

These are planned identifiers. None of them is registered or qualified here.

Read [validation tooling](validation-tooling.md) for the executable repository interfaces.
