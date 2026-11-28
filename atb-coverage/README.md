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

The four finding states follow the PCI DSS ROC model. Requirement definitions and their
allocated procedure counts come from controls.json. Levels are ASVS style: L1 baseline,
L2 standard, L3 depth.

## What ran

58 test modules across 30 components. Ten are published wheels, installed at
the version PyPI serves and imported from site-packages: algovoi-rfc9421-verifier
0.4.4, its algovoi-rfc9421-ecdsa 0.1.0 add-on, jwcrypto 1.5.7 (the JOSE provider the AP2
SDK depends on), algovoi-substrate 0.5.1,
algovoi-agent-guard 0.1.0, algovoi-receipt-verifier 0.1.1 (AC2 and x402),
algovoi-audit-verifier 0.1.2, algovoi-substrate-pqc 0.1.2,
algovoi-passport-sdk 0.1.1, algovoi-passport-client 0.1.4 and algovoi-atb 0.1.6.
A collection gate in the suite fails if any of them imports from a source
checkout instead of its installed distribution, or if an installed version
differs from the published one, so the map cannot describe code nobody can
install. Two components are unpublished and are labelled as such rather than
given a version they do not have: the AP2 SDK is a local checkout, and
algovoi-mesh is not on PyPI and is not installed. The module count and the
instance count per module are in the parameter_instances block of
coverage_report.json; this directory does not ship a module to component
mapping, so the component list is the set under test rather than a per module
attribution. The live agent-trust-bench site is exercised by its own live lane
in the suite.

## What it is not

Not a conformance claim, not a certification, and not proof that untested behaviour is
secure. This is not PCI DSS, it is not PCI SSC endorsed, and it does not grant PCI
compliance; the structure is modelled on PCI DSS and ASVS because that framing makes
coverage legible, nothing more. A pass proves the tested behaviour holds, while the Not
Tested set may still violate the standard. The coverage report states that limit rather
than hiding it.

## What is here

- coverage_report.py, the tool that computes the four states and writes the reports.
  It exits non zero if the states fail to partition the target.
- controls.json and manifest.json, the tool's inputs, included so the map is
  reproducible rather than a bare assertion. The manifest's per suite planned counts
  are the named roadmap, never tests. The authoritative instance counts are the
  instances block of executable_test_results.json and the behaviour counts are the
  independent_behaviours block of coverage_report.json; the tool exits non zero if the
  results file and test_results.xml disagree, so the two cannot drift apart silently.
  coverage_report.json also carries a disclaimer field, so the negation travels with
  the machine-readable artefact and not only the prose.
- test_results.xml and executable_test_results.json, the run evidence the counts come
  from.
- coverage_report.md and coverage_report.json, the generated map.

The internal design prose (the control standard narrative and design notes) is
deliberately not included here.

## Reproduce

    py -3.12 coverage_report.py

It reads the files beside it and rewrites coverage_report.md and coverage_report.json.
A change in test_results.xml moves the behaviour states and the Not Tested count
together, and the four states always sum to the target.

The tool's own tests run from this directory:

    py -3.12 -m pytest tool_tests -q

They cover the classifier and the JUnit parser, and they are kept out of the estate
suite so they never inflate the behaviour count.

## Where this map stops

The suite covers 24 components across 55 modules. A scan of all 74 installed AlgoVoi distributions finds the rest, and it is published as gap_scan.json rather than left implicit. The method maps each distribution to its importable module and records whether any module in this suite imports that root.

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
