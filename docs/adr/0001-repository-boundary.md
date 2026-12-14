<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

# Decision: keep provider-neutral hardware access in SCPN QC HAL

## Context

Hardware access mixed into analysis or compilation code makes it hard to see what was sent to a device and whether a job can be recovered. A dedicated layer with explicit snapshots, decisions and receipts keeps submission a visible, recoverable step.

## Decision

**What SCPN QC HAL owns:**

- iQ capture readback;
- device snapshot;
- capability record;
- submission decision;
- attempt receipt.

**What it imports:** only SCPN QC Core, SCPN QC Contracts and SCPN QC Compiler, for primitives, records and compiled requests.

**Owned elsewhere:**

| Responsibility | Owner |
|---|---|
| circuit compilation | SCPN QC Compiler |
| analysis of measured data | SCPN QC Analysis |
| independent result packaging | QPU Result Pack |

## Consequences

**What can be qualified now:** repository governance and validation tooling, before domain code exists.

**What it cannot qualify:** unimplemented schemas, checks or records.

**Architectural consequences:**

- Every submission decision names its snapshot.
- Analysis and benchmarks read measurement records and never submit.
- A dependency between the group's repositories is a pinned local release (a wheel and its digest), never a sibling path or an editable install, and it points one way only.
