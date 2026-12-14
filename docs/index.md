<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

# SCPN QC HAL

SCPN QC HAL is being built as the hardware abstraction layer of the SCPN quantum computing repositories, with explicit device snapshots, submission decisions and recoverable attempts. Its current executable surface is repository validation tooling and an offline reader of single-shot IQ captures, run as `scpn-qc-hal iq-capture read`. It has no submit or recover command, no registered record format and no device access.

A stale snapshot, an unmatched capability or a request without an approved route is refused.

SCPN QC HAL is part of the **SCPN Quantum Computing Systems** group (SCPN-QUANTUM-COMPUTING-SYSTEMS). The [group and project map](https://github.com/anulum/scpn-quantum-control/blob/main/docs/ecosystem.md) shows the group's repositories, their dependencies and where this repository sits.

Read [Architecture](ARCHITECTURE.md), [validation tooling](validation-tooling.md), [data boundaries](THREAT_MODEL.md) and the [repository boundary decision](adr/0001-repository-boundary.md).
