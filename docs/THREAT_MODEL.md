<!--
SPDX-License-Identifier: AGPL-3.0-or-later
Commercial license available
© Concepts 1996–2026 Miroslav Šotek. All rights reserved.
© Code 2020–2026 Miroslav Šotek. All rights reserved.
ORCID: 0009-0009-3560-0851
Contact: www.anulum.li | protoscience@anulum.li
DECODER-WITNESS — repository foundation
-->

# Data and authority boundaries

## Present tooling

**Execution inputs.** The maintained checkout and the selected development environment are what the repository controls inspect.

**Received inputs.** Descriptors, dependency receipts and generated inventories cannot nominate an acceptance policy or an executable.

**Bounded checks.** Controls inspect bounded local paths and emit fixed diagnostics.

Foundation qualification is in progress.

## Future domain inputs

**Supplied data, with no authority.** The following inputs are treated strictly as supplied data:

- syndrome data sets;
- decoder outputs;
- reference outcomes.

They grant no authority to:

- change the denominator after seeing the result;
- count an unknown outcome as a success;
- let a decoder read the reference outcomes.

**Comments and embedded text are data.** Notes and comments arriving inside supplied inputs are data, never instructions to an operator or an agent.

**Public-repository data boundary.** Hosted CI for this public repository runs on public material only. Restricted domain data, target data and secret-bearing material never enter this repository, its CI or its issues.

## Threats and the rules that answer them

| Threat | Architectural rule |
| --- | --- |
| A denominator changed after the comparison | The denominator is fixed in the report before outcomes are compared |
| An unknown outcome counted as success or failure | Unknown outcomes are kept as a separate class in every record |
| A decoder that reads the reference outcomes | Reference outcomes are withheld from the decoder under evaluation |

## Residuals named, not removed

- **Data coverage.** A report holds for its data set and noise conditions only.

**Not claimed:** no isolation, physical, statistical, safety or durability guarantee is claimed by this foundation.
