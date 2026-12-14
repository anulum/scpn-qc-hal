<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

<p align="center">
  <img src="docs/assets/scpn_qc_hal_header.png" width="1280" alt="SCPN QC HAL — a hardware abstraction layer checks a device profile before opening an execution route">
</p>

# SCPN QC HAL

[![Repository correctness](https://github.com/anulum/scpn-qc-hal/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/anulum/scpn-qc-hal/actions/workflows/ci.yml)
[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/anulum)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-anulum-ffdd00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/anulum)
[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](https://www.gnu.org/licenses/agpl-3.0)

SCPN QC HAL is being built as the hardware abstraction layer of the SCPN quantum computing repositories: provider-neutral device discovery, capability and freshness checks, execution control, job recovery and measurement retrieval. It covers:

- device snapshots with their capabilities and the time they were observed;
- a no-submit decision for a compiled request against a fresh snapshot;
- recoverable attempt receipts on a separately approved execution route;
- bounded readers of measurement records, such as single-shot IQ captures.

SCPN QC HAL is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

**What this checkout holds:** repository validation tooling, documentation and two implemented capabilities: an offline single-shot IQ capture reader and its wire vocabulary. Full foundation qualification is in progress.

There is no submit or recover command, no registered record format, and no device access, submission or job recovery.

**What does not exist yet:**

- a provider adapter or its CI;
- a device snapshot or capability record;
- a submission or recovery route;
- a registered record schema;
- any source moved from SCPN Quantum Control.

## Boundary

**What this project owns:**

| Record | Scope |
|---|---|
| IQ capture readback | Identity and cardinalities of one validated single-shot IQ capture |
| Device snapshot | A device's reported state at one observed time |
| Capability record | What a device supports under one snapshot |
| Submission decision | Whether a compiled request may be submitted, and why |
| Attempt receipt | One execution attempt with what is needed to recover it |

**Static imports:** only SCPN QC Core, SCPN QC Contracts and SCPN QC Compiler, for primitives, records and compiled requests. A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.

**Records read without importing their code:**

| Source | Records consumed |
|---|---|
| SCPN Quantum Control releases | existing hardware execution and measurement retrieval at a pinned release, by digest, for parity checks |

**Downstream:** analysis and benchmark packages read its measurement records; execution users read its decisions and receipts.

**Explicit non-claims and operating boundaries:**

- A stale snapshot, an unmatched capability or a request without an approved route is refused.
- A reader of measurement records validates files; it does not contact a device.
- No credential is read, stored or sent by this package.
- Source moves here from SCPN Quantum Control only through a reviewed, history-preserving extraction with a written rollback plan.

## Current tooling

Repository controls inspect:

- metadata and source attribution;
- workflows and dependency alignment;
- native documentation and repository inventory;
- preflight orchestration.

Metadata declares computational-prototype maturity with two implemented capabilities and an empty claim inventory.

## Implemented capabilities

`scpn_qc_hal.iq_capture` reads one bounded single-shot IQ capture, raw or integrated, and the command `scpn-qc-hal iq-capture read METADATA CAPTURE` prints a readback with the digests of the exact input bytes and the block and shot counts. `scpn_qc_hal.iq_wire` is the byte-level vocabulary that IQ readers share. Both validate files only: no device is contacted. See the [IQ capture reference](docs/api/iq-capture.md), the [guide](docs/iq-capture.md) and [Validation](VALIDATION.md#iq-capture).

- Use the exact environment in [Contributing](CONTRIBUTING.md).
- Full CI and preflight belong in CI or in an explicitly admitted pre-push environment.
- See [Validation](VALIDATION.md) for the maintained validation scope.

## Intended evidence

Every submission decision will name the device snapshot it used and its age, and every attempt receipt will carry what a later process needs to recover the job without resubmitting it.

Of the planned record schemas, only the IQ capture readback schema is qualified here, through its reader and tests. None is registered.

## Documentation and support

Read [Architecture](ARCHITECTURE.md), [support](SUPPORT.md), [security reporting](SECURITY.md) and [citation metadata](CITATION.cff).

**Not claimed:**

- a hosted service, released package or DOI;
- a public CI status;
- a device connection, a submission, a recovered job or a retrieved measurement.

## Licence

Source is licensed under [AGPL-3.0-or-later](LICENSE). A commercial licence is available through the contact in [NOTICE](NOTICE.md).

<p align="center">
  <a href="https://www.anulum.li">
    <img src="docs/assets/protoscience_logo.png" height="44" alt="PROTOSCIENCE">
  </a>
  <br><br>
  <a href="https://www.anulum.li">
    <img src="docs/assets/brand/anulum_aaa_transparent.png" height="70" alt="ANULUM">
  </a>
  &nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://www.anulum.li">
    <img src="docs/assets/fortis_studio_logo.jpg" height="70" alt="Fortis Studio">
  </a>
  <br>
  <em>Developed by <a href="https://www.anulum.li">ANULUM</a> / Fortis Studio under PROTOSCIENCE</em>
</p>

## Text and data mining reservation

The rightsholder, Miroslav Šotek (ANULUM), expressly reserves the use of the
works in this repository for text and data mining, including the collection of
this content for, and its use in, training, fine-tuning or evaluating machine
learning and artificial intelligence models, in accordance with Article 4(3) of
Directive (EU) 2019/790 and the national provisions transposing it.

No permission for such use has been granted beyond what the licence in
`LICENSE` grants. This reservation does not change that licence: uses the
licence permits remain permitted on its terms, including its attribution and
share-alike conditions.

Reservation made on 2026-12-02. Requests for permission: contact the
rightsholder through the contact listed in this repository.
