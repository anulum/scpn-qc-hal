<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — command reference
-->

# The scpn-qc-hal command

The package installs one command, named after the project. Each implemented capability with a command is one subcommand group with one action:

```text
scpn-qc-hal iq-capture read METADATA CAPTURE
scpn-qc-hal --help
```

Everything after the action goes unchanged to that capability, which prints one JSON document and chooses the exit code: 0 when the readback is written and 2 when the input or the arguments are inadmissible. A missing or unknown group, or another action, is an invalid invocation and exits 4 with a JSON report. The capability also runs as a module: `python -m scpn_qc_hal.iq_capture METADATA CAPTURE`. See the [IQ capture reference](iq-capture.md) and the [guide](../iq-capture.md).

::: scpn_qc_hal.command
