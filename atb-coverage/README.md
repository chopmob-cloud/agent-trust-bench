# ATB coverage map

This directory publishes the honest ATB coverage map and the tool that computes it
from real test evidence.

## What it shows

471 independent behaviours In Place, 10 Not In Place, 0 Not Applicable, and 519 Not
Tested against a 1000 target. Independence is counted per distinct test function:
test_results.xml holds 481 distinct functions and 778 parameter instances from a real
pytest run (730 instance passes, 0 failures, 0 errors, 10 skips, 38 strict xfail, exit 0).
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
and all_green false, because 38 strict xfail instances are held findings rather than
clean passes. Neither flag is a substitute for the held findings table below.

The 10 Not In Place behaviours are held findings, recorded as strict xfail so a fix turns
them into XPASS and forces the marker's removal rather than passing silently:

| Module | Function | Held finding |
|---|---|---|
| test_abuse_resistance | test_build_signing_base_rejects_crlf_in_header | CRLF accepted inside a signature header value, a signing base line injection risk |
| test_ap2_constraints | test_period_start_implemented_for_frequency | biweekly and quarterly period start return 0.0, boundary not implemented |
| test_ap2_payment_constraints | test_budget_over_max_violates | budget does not flag a single charge over max when the context total is below max |
| test_caip_edge_vectors | test_caip_edge_validator_matches_spec | 7 of 102 spec valid CAIP control vectors are rejected, divergence to triage |
| test_rfc9421_jws_corpus | test_compact_serialisation_parsing | no JWS compact serialisation parser, so segment count, base64url encoding and JSON header validity cannot be exercised through the package |
| test_rfc9421_jws_corpus | test_rs256_verify | no RSA provider, and the algorithm allowlist refuses RS256 unconditionally, so a valid signature cannot be told from an invalid one |
| test_rfc9421_jws_corpus | test_es256_verify | no ECDSA P-256 provider, listed as roadmap in the verifier, ES256 refused unconditionally |
| test_rfc9421_jws_corpus | test_crit_header_handling | no crit parameter handling and no JWS header parser |
| test_rfc9421_jws_corpus | test_kid_selection | no keyset or kid selection API, callers pass one explicit public key |
| test_rfc9421_negative_corpus | test_rsa_verification | no RSA provider anywhere in the estate, so an RSA-PSS signature cannot be told from a forgery |

Two functions are In Place with partial coverage. test_signing_base skips 9 of its 18
instances because those vectors omit the signing parameters the build requires, and
test_alg_confusion_refusal skips 1 of its 4 vectors because that vector is the RS256
accept control, which this verifier cannot exercise. The reasons are kept in the XML.

The four finding states follow the PCI DSS ROC model. Requirement definitions and their
allocated procedure counts come from controls.json. Levels are ASVS style: L1 baseline,
L2 standard, L3 depth.

## What ran

33 test modules across 13 components. Ten are published wheels, installed at
the version PyPI serves and imported from site-packages: algovoi-rfc9421-verifier
0.4.4, its algovoi-rfc9421-ecdsa 0.1.0 add-on, algovoi-substrate 0.5.1,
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