# ATB coverage report (four finding states)

Generated from the live pytest run in test_results.xml. Executable tests: 228 (passed 228, failed 0, errors 0, skipped 0).

Target: 1000 executable procedures. Named roadmap (not tests): 1086 procedures.

## Finding states (PCI DSS model, partitions the target)

| State | Count | Meaning |
|---|---:|---|
| In Place | 228 | executable test ran and passed |
| Not In Place | 0 | executable test ran and failed |
| Not Applicable | 0 | test skipped, out of scope |
| Not Tested | 772 | named but no executable case yet |

## Per requirement

Mapped counts are the passing executable tests that feed a requirement at module granularity. They are shared across requirements and are not summed to a total. Requirement level state stays Not Tested until each allocated procedure is individually attributed to a passing test; the In Place count above is at procedure granularity, not requirement granularity.

| Req | Lvl | Objective | Title | Allocated | Exec mapped | State |
|---|---|---|---|---:|---:|---|
| R1 | L1 | O1 | Canonicalisation and signing substrate integrity | 160 | 142 | Not Tested |
| R2 | L2 | O1 | Key hygiene and cryptographic strength | 40 | 0 | Not Tested |
| R3 | L2 | O2 | Protect stored payment data | 72 | 0 | Not Tested |
| R4 | L2 | O2 | Strong cryptography in transmission | 40 | 110 | Not Tested |
| R5 | L1 | O3 | Protocol conformance and replay resistance | 318 | 155 | Not Tested |
| R6 | L3 | O3 | Secure agent software and supply chain | 98 | 0 | Not Tested |
| R7 | L2 | O4 | Least privilege and mandate scope | 97 | 45 | Not Tested |
| R8 | L1 | O4 | Identify and authenticate agents and humans | 51 | 45 | Not Tested |
| R9 | L2 | O5 | Audit logging and tamper evidence | 40 | 159 | Not Tested |
| R10 | L3 | O5 | Adversarial testing and incident response | 97 | 45 | Not Tested |
| R11 | L3 | O6 | Regulatory alignment | 32 | 0 | Not Tested |
| R12 | L3 | O6 | Governance, attestation and assurance reporting | 41 | 0 | Not Tested |

## Levels (cumulative, ASVS model)

| Level | Requirements | Allocated | Meaning |
|---|---:|---:|---|
| L1 | 3 | 529 | Baseline. If absent the payment path is insecure. |
| L2 | 5 | 289 | Standard. Strong protection expected of any production agent payer. |
| L3 | 4 | 268 | Depth. Defence in depth, supply chain, regulatory and governance evidence. |

## Falsification statement

A passing test proves the tested behaviour holds. It does not prove conformance, because the Not Tested set above may still violate the standard. This is falsification testing: a failure proves non conformance with certainty, a pass does not prove conformance.

