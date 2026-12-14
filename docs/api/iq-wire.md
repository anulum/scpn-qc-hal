<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — IQ wire vocabulary reference
-->

# IQ wire vocabulary

`scpn_qc_hal.iq_wire` is the byte-level vocabulary the IQ exchange profiles share: a bounded read of a regular file, the digest of original bytes, a closed versioned JSON document, and the scalar readers for identifiers, integers, finite numbers and coordinate pairs. Readers in this package and in packages that analyse IQ records use it so that they refuse the same malformed inputs for the same reasons.

Each function raises `ValueError` with a stated reason; none normalises a malformed value. Every input is limited to 4 MiB.

::: scpn_qc_hal.iq_wire
