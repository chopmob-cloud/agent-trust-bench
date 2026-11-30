# ATB coverage report (four finding states)

Generated from the live pytest run in test_results.xml. Independent behaviours: 859 distinct test functions. Parameter instances: 1288 (passed 1262, failed 0, errors 0, skipped 1, xfail 25).

Independence is counted per distinct test function. A function run over many vectors is one behaviour with many instances, so instances are evidence volume and are never added to the behaviour count.

Target: 1000 executable procedures. Named roadmap (not tests): 1086 procedures.

## Finding states (assessment model, partitions the target)

| State | Behaviours | Meaning |
|---|---:|---|
| In Place | 841 | distinct function passed on every non skipped instance |
| Not In Place | 18 | distinct function failed, errored, or carries a held finding as a strict xfail |
| Not Applicable | 0 | every instance of the function was skipped, reason kept |
| Not Tested | 141 | named but no executable function yet |

## Held findings (Not In Place, not scope exclusions)

| Module | Function | Instances | xfail | Reason |
|---|---|---:|---:|---|
| test_abuse_resistance | test_build_signing_base_rejects_crlf_in_header | 1 | 1 | build_signing_base does not reject CR/LF in header values; signing-base line injection risk |
| test_ap2_constraints | test_period_start_implemented_for_frequency | 2 | 2 | calculate_period_start returns 0.0 for this frequency; period boundary not implemented |
| test_ap2_mandate_adversarial | test_expired_mandate_is_flagged_by_constraint_check | 1 | 1 | PaymentMandate.exp is a schema field but no evaluator in ap2.sdk.constraints reads it; check_payment_constraints does not flag an already-expired mandate |
| test_ap2_mandate_adversarial | test_negative_amount_is_rejected_by_amount_model | 1 | 1 | ap2.sdk.generated.types.amount.Amount declares `amount: int` with no ge=0 constraint, so a negative amount is accepted |
| test_ap2_mandate_adversarial | test_repeated_transaction_id_is_detected_as_replay | 1 | 1 | no function in ap2.sdk.constraints tracks transaction_id; MandateContext is caller-supplied, so a repeated transaction_id produces the same (empty) result on every call |
| test_ap2_payment_constraints | test_budget_over_max_violates | 1 | 1 | budget evaluator does not flag a single charge over max when context total is below max |
| test_bpverify_range_proof | test_negative_score_raises_the_domain_error | 1 | 1 | a negative score or threshold crosses the native boundary as an unsigned integer and raises OverflowError('can't convert negative int to unsigned') instead of ValueError, so a caller that maps ValueError to a 400 response turns client error into a 500 |
| test_caip_edge_vectors | test_caip_edge_validator_matches_spec | 102 | 7 | substrate rejects spec valid control vector; divergence to triage |
| test_doc_archive_recovery | test_a_complete_share_set_reconstructs_the_secret | 1 | 1 | passing all n shares is refused: SLIP-39 groups expect exactly the threshold, so a user holding the complete share set cannot recover and is locked out by having too many shares rather than too few |
| test_doc_archive_recovery | test_restore_encryptor_refuses_a_master_that_is_not_the_archive_key | 1 | 1 | restore_encryptor checks only that the envelope names an archive key and never validates the supplied secret against the envelope sentinel, so a wrong key of any length is accepted and the failure surfaces later as an undecryptable archive rather than at restore |
| test_passport_credentials | test_an_inverted_validity_window_is_refused | 1 | 1 | a validity window with valid_until before valid_from is accepted and hashed into the passport reference, so an already-expired passport can be issued and nothing in the issuer path objects |
| test_payment_receipts | test_an_unknown_canon_version_is_refused | 1 | 1 | canon_version is stored unchecked, so a receipt can claim a canonical form 'v2' that does not exist and no reader can reproduce it |
| test_payment_receipts | test_an_unparseable_payment_reference_is_refused | 1 | 1 | neither builder validates the payment reference format, so original_payment_ref='x' and settled_payment_ref='x' are accepted even though every other reference in the estate is a sha256 hex string |
| test_revocation_and_cancellation | test_cancellation_receipt_refuses_a_mandate_ref_that_is_not_a_ref | 1 | 1 | the module docstring says mandate_ref is a content-addressed sha256 ref, but build_cancellation_receipt only requires a non-empty string, so 'not-a-ref' is accepted and a receipt can name a mandate that no hash could resolve |
| test_revocation_and_cancellation | test_null_previous_ref_is_a_domain_error | 1 | 1 | prev_revocation_ref=None raises TypeError from the ref regex instead of RevocationRefError, so a caller passing a null from JSON gets an unhandled exception type rather than a domain error |
| test_webbotauth_corpus | test_wba_freshness | 7 | 1 | boundary-semantics mismatch, not a missing feature: check_freshness treats 'expires' as an inclusive bound (now <= expires passes, since it rejects only now > expires + max_skew_seconds); this corpus vector defines expires as exclusive (now == expires is already expired). No max_skew_seconds/enforce_expires knob makes the bound exclusive, so the real check accepts this vector when the corpus expects rejection. |
| test_zkp_receipts | test_an_impossible_validity_window_is_refused | 1 | 1 | verify_zkp_receipt never reads issued_at: a receipt dated in the future, or one whose expires_at precedes its issued_at, verifies as long as expires_at is still ahead of now, so a back-dated or impossible validity window is accepted |
| test_zkp_receipts | test_an_unsupported_chain_is_refused | 1 | 1 | PaymentReceipt.chain is a Literal type that dataclasses do not enforce, and verify_zkp_receipt only checks the field is non-empty, so a receipt naming an unsupported chain such as 'dogecoin' verifies |

## Partial coverage

- test_webbotauth_corpus.test_wba_directory_ssrf: some instances skipped, the rest passed.

## Per requirement

Mapped counts are distinct In Place functions in the modules that feed a requirement, shared across requirements and never summed to a total. Requirement level state stays Not Tested until each allocated procedure is individually attributed to a passing function.

| Req | Lvl | Objective | Title | Allocated | Exec mapped | State |
|---|---|---|---|---:|---:|---|
| R1 | L1 | O1 | Canonicalisation and signing substrate integrity | 160 | 208 | Not Tested |
| R2 | L2 | O1 | Key hygiene and cryptographic strength | 40 | 20 | Not Tested |
| R3 | L2 | O2 | Protect stored payment data | 72 | 10 | Not Tested |
| R4 | L2 | O2 | Strong cryptography in transmission | 40 | 144 | Not Tested |
| R5 | L1 | O3 | Protocol conformance and replay resistance | 318 | 209 | Not Tested |
| R6 | L3 | O3 | Secure agent software and supply chain | 98 | 9 | Not Tested |
| R7 | L2 | O4 | Least privilege and mandate scope | 97 | 109 | Not Tested |
| R8 | L1 | O4 | Identify and authenticate agents and humans | 51 | 89 | Not Tested |
| R9 | L2 | O5 | Audit logging and tamper evidence | 40 | 215 | Not Tested |
| R10 | L3 | O5 | Adversarial testing and incident response | 97 | 65 | Not Tested |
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

