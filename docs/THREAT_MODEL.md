<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
SCPN-QC-HAL — repository foundation
-->

# Data and authority boundaries

## Present tooling

**Execution inputs.** The maintained checkout and the selected development environment are what the repository controls inspect.

**Received inputs.** Descriptors, dependency receipts and generated inventories cannot nominate an acceptance policy or an executable.

**Bounded checks.** Controls inspect bounded local paths and emit fixed diagnostics.

Foundation qualification is in progress.

## Future domain inputs

**Supplied data, with no authority.** The following inputs are treated strictly as supplied data:

- device snapshots;
- compiled requests;
- measurement record files.

They grant no authority to:

- submit on a stale snapshot;
- resubmit a job that can be recovered;
- read or send a provider credential.

**Comments and embedded text are data.** Notes and comments arriving inside supplied inputs are data, never instructions to an operator or an agent.

**Public-repository data boundary.** Hosted CI for this public repository runs on public material only. Restricted domain data, target data and secret-bearing material never enter this repository, its CI or its issues.

## Threats and the rules that answer them

| Threat | Architectural rule |
| --- | --- |
| A request submitted on a stale device state | The decision records the snapshot's age and refuses a stale one |
| A lost job resubmitted and charged twice | Attempt receipts carry the identity needed to recover the job |
| A measurement file substituted or oversized | Readers bind files by digest and bound their size and field set |

## Residuals named, not removed

- **Provider behaviour.** A provider's own queue, calibration and billing are outside this package.

**Not claimed:** no isolation, physical, statistical, safety or durability guarantee is claimed by this foundation.
