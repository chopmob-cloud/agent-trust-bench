# ATB coverage report (four finding states)

Generated from the live pytest run in test_results.xml. Independent behaviours: 481 distinct test functions. Parameter instances: 778 (passed 751, failed 0, errors 0, skipped 9, xfail 18).

Independence is counted per distinct test function. A function run over many vectors is one behaviour with many instances, so instances are evidence volume and are never added to the behaviour count.

Target: 1000 executable procedures. Named roadmap (not tests): 1086 procedures.

## Finding states (PCI DSS model, partitions the target)

| State | Behaviours | Meaning |
|---|---:|---|
| In Place | 476 | distinct function passed on every non skipped instance |
| Not In Place | 5 | distinct function failed, errored, or carries a held finding as a strict xfail |
| Not Applicable | 0 | every instance of the function was skipped, reason kept |
| Not Tested | 519 | named but no executable function yet |

## Held findings (Not In Place, not scope exclusions)

| Module | Function | Instances | xfail | Reason |
|---|---|---:|---:|---|
| test_abuse_resistance | test_build_signing_base_rejects_crlf_in_header | 1 | 1 | build_signing_base does not reject CR/LF in header values; signing-base line injection risk |
| test_ap2_constraints | test_period_start_implemented_for_frequency | 2 | 2 | calculate_period_start returns 0.0 for this frequency; period boundary not implemented |
| test_ap2_payment_constraints | test_budget_over_max_violates | 1 | 1 | budget evaluator does not flag a single charge over max when context total is below max |
| test_caip_edge_vectors | test_caip_edge_validator_matches_spec | 102 | 7 | substrate rejects spec valid control vector; divergence to triage |
| test_rfc9421_negative_corpus | test_rsa_verification | 7 | 7 | algovoi_rfc9421_verifier has no RSA provider: verify_signature's algorithm allowlist unconditionally raises VerifyError('v0.1.0 supports ed25519 only; got ...') for any rsa-* algorithm before the signature or key is ever inspected, so accept/reject accuracy for RSA-PSS cannot be demonstrated against this package's own API. No algovoi RSA add-on package exists anywhere in this estate. |

## Partial coverage

- test_rfc9421_negative_vectors.test_signing_base: some instances skipped, the rest passed.

## Per requirement

Mapped counts are distinct In Place functions in the modules that feed a requirement, shared across requirements and never summed to a total. Requirement level state stays Not Tested until each allocated procedure is individually attributed to a passing function.

| Req | Lvl | Objective | Title | Allocated | Exec mapped | State |
|---|---|---|---|---:|---:|---|
| R1 | L1 | O1 | Canonicalisation and signing substrate integrity | 160 | 214 | Not Tested |
| R2 | L2 | O1 | Key hygiene and cryptographic strength | 40 | 20 | Not Tested |
| R3 | L2 | O2 | Protect stored payment data | 72 | 10 | Not Tested |
| R4 | L2 | O2 | Strong cryptography in transmission | 40 | 150 | Not Tested |
| R5 | L1 | O3 | Protocol conformance and replay resistance | 318 | 215 | Not Tested |
| R6 | L3 | O3 | Secure agent software and supply chain | 98 | 9 | Not Tested |
| R7 | L2 | O4 | Least privilege and mandate scope | 97 | 109 | Not Tested |
| R8 | L1 | O4 | Identify and authenticate agents and humans | 51 | 89 | Not Tested |
| R9 | L2 | O5 | Audit logging and tamper evidence | 40 | 215 | Not Tested |
| R10 | L3 | O5 | Adversarial testing and incident response | 97 | 71 | Not Tested |
| R11 | L3 | O6 | Regulatory alignment | 32 | 0 | Not Tested |
| R12 | L3 | O6 | Governance, attestation and assurance reporting | 41 | 9 | Not Tested |

## Levels (cumulative, ASVS model)

| Level | Requirements | Allocated | Meaning |
|---|---:|---:|---|
| L1 | 3 | 529 | Baseline. If absent the payment path is insecure. |
| L2 | 5 | 289 | Standard. Strong protection expected of any production agent payer. |
| L3 | 4 | 268 | Depth. Defence in depth, supply chain, regulatory and governance evidence. |

## Falsification statement

A passing test proves the tested behaviour holds. It does not prove conformance, because the Not Tested set above may still violate the standard. This is falsification testing: a failure proves non conformance with certainty, a pass does not prove conformance.

