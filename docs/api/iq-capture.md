<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — IQ capture reference
-->

# IQ capture

`scpn_qc_hal.iq_capture` reads one bounded, revision-bound single-shot IQ capture: acquisition metadata and a shot file that names that metadata by digest. Raw waveforms are integrated with the declared weights over the declared window; integrated captures carry the filter output.

```text
scpn-qc-hal iq-capture read METADATA CAPTURE
```

The readback has profile `iq-capture-readback.v1`: the digests of the exact input bytes, the epoch, channel, evidence class and representation, and the block and shot counts. Its structure is the JSON Schema `scpn_qc_hal.iq_capture_readback.v1`, hosted in `schemas/` and packaged with the module. The normalised shots stay in process, as the value `load_capture` returns. The [guide](../iq-capture.md) defines both input profiles.

**Limits.** The reader validates files. It contacts no device, authenticates no acquisition and says nothing about how a capture was taken.

::: scpn_qc_hal.iq_capture
