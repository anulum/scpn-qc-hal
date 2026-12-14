<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — shot-resolved IQ readout
-->

# Single-shot IQ capture

`scpn_qc_hal.iq_capture.load_capture(metadata, capture)` validates two original UTF-8 JSON byte strings. The installed command `scpn-qc-hal iq-capture read METADATA CAPTURE` emits a readback with input hashes and cardinalities; `python -m scpn_qc_hal.iq_capture METADATA CAPTURE` does the same. The normalized shots stay in process. Each file is limited to 4 MiB. The reader requires explicit input files and a closed field vocabulary.

The metadata profile `iq-acquisition.v1` declares channel, calibration, clock epoch, acquisition protocol, permissions reference, evidence class (simulated or measured), unit V, axes I+jQ, positive integer sample rate in Hz, a half-open window in samples and integration weights as [real,imaginary] pairs. It binds the convention `mean_z_conj_w`. The weight count must equal the window width. Each weight is dimensionless. A filter with all weights zero is inadmissible.

The capture profile `iq-shots.v1` binds the exact metadata SHA-256, capture epoch and representation (`raw` or `integrated`). Each block identifies a unique block ID, cooldown, matching calibration and acquisition start in integer ns on the named clock. Each shot has a globally unique ID, prepared bit, instrument decision (0, 1, "abstain" or null when absent) and values. Raw values are an array of complex sample pairs from sample zero. The reader averages z times the conjugate weight over the declared window, preserving I and Q in volts. Integrated values are one [I,Q] pair in the same declared frame. Only raw values permit an independent reintegration. The writer must bind the actual settings used by its instrument and supply a comparable scale. Keep raw data under its original access policy.
