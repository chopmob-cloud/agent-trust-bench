# ATB coverage map

This directory publishes the honest ATB coverage map and the tool that computes it
from real test evidence.

## What it shows

841 independent behaviours In Place, 18 Not In Place, 0 Not Applicable, and 141 Not
Tested against a 1000 target. Independence is counted per distinct test function:
test_results.xml holds 859 distinct functions and 1,288 parameter instances from a real
pytest run (1,262 instance passes, 0 failures, 0 errors, 1 skip, 25 strict xfail, exit 0).
Instances are evidence volume and are never added to the behaviour count, so a function
run over 102 vectors is one behaviour, not 102.

## Requirement attribution

controls.json allocates 1086 procedures across 12 requirements. None is
attributed to a passing test function yet, so every requirement reports Not
Tested and the report states 0 of 1086 attributed. Requirement state is computed
only from procedures attributed to that requirement, never from a shared module
count: a requirement reaches In Place only when every allocated procedure is
attributed to a function that passes, and any attributed function that is not In
Place makes the requirement Not In Place.

Attribution lives in attributions.json beside the tool, mapping a test function
to the procedure ids it proves, for example R1-P001. The tool refuses an unknown
procedure id, an unknown function name, and a procedure attributed twice, so the
map cannot quietly lose or double count evidence. The file is absent today, which
is why the report says so rather than implying a clean sheet.

The results file records pytest_green true, since there are no failures and no errors,
and all_green false, because 25 strict xfail instances are held findings rather than
clean passes. Neither flag is a substitute for the held findings table below.

The 18 Not In Place behaviours are held findings, recorded as strict xfail so a fix turns
them into XPASS and forces the marker's removal rather than passing silently:

| Module | Function | Held finding |
|---|---|---|
| test_abuse_resistance | test_build_signing_base_rejects_crlf_in_header | CRLF accepted inside a signature header value, a signing base line injection risk |
| test_ap2_constraints | test_period_start_implemented_for_frequency | biweekly and quarterly period start return 0.0, boundary not implemented |
| test_ap2_payment_constraints | test_budget_over_max_violates | budget does not flag a single charge over max when the context total is below max |
| test_caip_edge_vectors | test_caip_edge_validator_matches_spec | 7 of 102 spec valid CAIP control vectors are rejected, divergence to triage |
| test_webbotauth_corpus | test_wba_freshness | check_freshness treats expires as inclusive, so a signature presented at exactly expires is accepted when the profile defines the bound as exclusive |
| test_ap2_mandate_adversarial | test_expired_mandate_is_flagged_by_constraint_check | no evaluator in the AP2 constraints module reads an expiry, so an expired mandate is never flagged |
| test_ap2_mandate_adversarial | test_repeated_transaction_id_is_detected_as_replay | no replay detection in the AP2 SDK: a repeated transaction_id produces the same result on every call |
| test_ap2_mandate_adversarial | test_negative_amount_is_rejected_by_amount_model | Amount declares amount as int with no lower bound, so a negative amount constructs cleanly |
| test_revocation_and_cancellation | test_null_previous_ref_is_a_domain_error | prev_revocation_ref=None raises TypeError from the ref regex instead of RevocationRefError, so a JSON null escapes as an unhandled exception type |
| test_revocation_and_cancellation | test_cancellation_receipt_refuses_a_mandate_ref_that_is_not_a_ref | build_cancellation_receipt accepts mandate_ref='not-a-ref' although the docstring says it is a content-addressed sha256 ref, so a receipt can name a mandate no hash could resolve |
| test_bpverify_range_proof | test_negative_score_raises_the_domain_error | a negative score crosses the native boundary as an unsigned integer and raises OverflowError instead of ValueError, so a caller mapping ValueError to a 400 returns a 500 |
| test_doc_archive_recovery | test_a_complete_share_set_reconstructs_the_secret | passing all n shares is refused because the SLIP-39 group expects exactly the threshold and the wrapper never trims excess shares, so a user holding a complete set is locked out |
| test_doc_archive_recovery | test_restore_encryptor_refuses_a_master_that_is_not_the_archive_key | restore_encryptor never validates the supplied secret against the envelope sentinel, so a wrong key of any length is accepted and fails later as an undecryptable archive |
| test_zkp_receipts | test_an_impossible_validity_window_is_refused | verify_zkp_receipt never reads issued_at, so a receipt dated in the future or with expires_at before issued_at verifies while expiry is still ahead of now |
| test_zkp_receipts | test_an_unsupported_chain_is_refused | PaymentReceipt.chain is a Literal type that dataclasses do not enforce and the verifier only checks non-emptiness, so a receipt naming 'dogecoin' verifies |
| test_payment_receipts | test_an_unparseable_payment_reference_is_refused | neither refund nor settlement validates the payment reference format, so 'x' is accepted where every other reference in the estate is sha256 hex |
| test_payment_receipts | test_an_unknown_canon_version_is_refused | canon_version is stored unchecked, so a receipt can claim a canonical form 'v2' that does not exist |
| test_passport_credentials | test_an_inverted_validity_window_is_refused | a validity window with valid_until before valid_from is accepted and hashed into the passport reference, so an already-expired passport can be issued |

One function is partially covered: the Web Bot Auth SSRF class skips one vector because no installed component inspects URL userinfo, and running the fetch to prove it would need a real outbound connection.

The four finding states follow the finding model used in payment card security assessment reports. Requirement definitions and their
allocated procedure counts come from controls.json. Levels are ASVS style: L1 baseline,
L2 standard, L3 depth.

## What ran

58 test modules across 38 components, run inside a clean container built from
python 3.12 on a separate host, not on the workstation that wrote the suite. The
components array in coverage_report.json lists each one with the version pip
reported inside the image. Twenty six are published wheels, installed from PyPI at
the version it served on 2026 11 28 and imported from site-packages. Ten are not
published and are built from source inside the image, not editable, because PyPI
does not serve them; they are labelled as source builds rather than given a
published status they do not have. The last two entries are the AP2 SDK, an
unpublished source checkout, and the live agent-trust-bench site, which its own
live lane exercises.

A collection gate in the suite pins ten of the published wheels and fails if any
imports from a source checkout or at a version other than the published one. It also
fails collection if sd_jwt, rfc8785, pqcrypto.sign.falcon_1024, cbor2 or
avm_proofpack is missing, because many modules guard their imports with
importorskip and would otherwise skip behaviours silently while the run stayed
green. That happened once: without sd-jwt the AP2 SDK module skipped ten
behaviours and the run still exited 0, and only a node by node comparison with
another environment showed it.

Earlier runs on the authoring workstation tested older code than is published for
several components. Revocation refs, policy binding, execution refs and journey
refs were 0.1.0 locally and are 0.5.0 on PyPI. Cancellation receipts, refund
receipts, settlement attestations and the A2A journey adapter were 0.1.0 and are
0.1.1. Several unpublished components were also older in their installed metadata than
in their source tree, and compliance-gate and federation-validator were imported by
tests but missing from this list. This run describes the published releases and the
current source trees, and every test passes against them. The same 859 functions
appear in the workstation run and the container run, with identical pass, skip and
xfail counts per function.

The container recipe is not published here because it builds an unpublished
internal package. The module count and the instance count per module are in the
parameter_instances block of coverage_report.json; this directory does not ship a
module to component mapping, so the component list is the set under test rather
than a per module attribution.

## Where this map stops

The suite covers the 38 components listed above across 58 modules. A scan of all 74 installed AlgoVoi distributions finds the rest, and it is published as gap_scan.json rather than left implicit. The method maps each distribution to its importable module and records whether any module in this suite imports that root.

The method has two limits and both are stated because they bound what the file is worth. It cannot see coverage that arrives indirectly, through a component another lane exercises without importing it by name, so a distribution listed there may be tested in fact. And its distribution to module mapping fails for some editable installs, which is why seven distributions could not be resolved by name at all and need checking by hand.

What the file does show is where a lane has never been written: the keystone adapter family, the framework plugin wrappers, the vault packages and the audit log are the largest untouched groups. Those are gaps in this suite, not claims that the components are broken.

## Re-checking this statement against the live site

verify_live.py fetches the deployed coverage JSON and reconciles it with this
directory field by field: the four states, the function and instance counts, the
component list, the README prose, the arithmetic that the states sum to the
target while tested states sum to the function count, and every held row against
the function it names in the suite. It exits non zero on any mismatch, so a stale
deployment fails the check rather than passing quietly. Run it with
`py -3.12 verify_live.py`, or `--offline` to compare the repo files alone.

## The figures assume a gate that can reach the live site

Fifteen behaviours in test_atb_site_live check the deployed bench over HTTP. When the
site is unreachable they skip with a stated reason and do not pass. Under this
document's own rule a function whose every instance is skipped is Not Applicable, so a
run with no route to the site would read 826 In Place, 15 Not Applicable, 18 Not In
Place and 141 Not Tested, with 1,247 passed and 16 skipped, and not the 841 and 1,262
published here. This was measured by running the suite with an unroutable proxy and
applying the stated rule to the resulting junit file. The published figures are from a
run that reached the site. The emitter refuses to publish when the results file and
the junit file disagree, so a run without a route cannot be published as if it had one.
