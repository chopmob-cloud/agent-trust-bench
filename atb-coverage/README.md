# ATB coverage map

This directory publishes the honest ATB coverage map and the tool that computes it
from real test evidence.

## What it shows

460 independent behaviours In Place, 4 Not In Place, 0 Not Applicable, and 536 Not
Tested against a 1000 target. Independence is counted per distinct test function:
test_results.xml holds 464 distinct functions and 653 parameter instances from a real
pytest run (633 instance passes, 0 failures, 0 errors, 9 skips, 11 strict xfail, exit 0).
Instances are evidence volume and are never added to the behaviour count, so a function
run over 102 vectors is one behaviour, not 102.

The results file records pytest_green true, since there are no failures and no errors,
and all_green false, because 11 strict xfail instances are held findings rather than
clean passes. Neither flag is a substitute for the held findings table below.

The 4 Not In Place behaviours are held findings, recorded as strict xfail so a fix turns
them into XPASS and forces the marker's removal rather than passing silently:

| Module | Function | Held finding |
|---|---|---|
| test_abuse_resistance | test_build_signing_base_rejects_crlf_in_header | CRLF accepted inside a signature header value, a signing base line injection risk |
| test_ap2_constraints | test_period_start_implemented_for_frequency | biweekly and quarterly period start return 0.0, boundary not implemented |
| test_ap2_payment_constraints | test_budget_over_max_violates | budget does not flag a single charge over max when the context total is below max |
| test_caip_edge_vectors | test_caip_edge_validator_matches_spec | 7 of 102 spec valid CAIP control vectors are rejected, divergence to triage |

One further function, test_signing_base, is In Place with partial coverage: 9 of its 18
instances are skipped because those vectors omit the signing parameters the build
requires. The reason is kept in the XML.

The four finding states follow the PCI DSS ROC model. Requirement definitions and their
allocated procedure counts come from controls.json. Levels are ASVS style: L1 baseline,
L2 standard, L3 depth.

## What ran

31 test modules across 12 components: algovoi_rfc9421_verifier 0.4.4, algovoi_substrate
0.5.1, algovoi-agent-guard 0.1.0, algovoi-receipt-verifier 0.1.1 (AC2 and x402),
algovoi_substrate_pqc, algovoi-audit-verifier, algovoi-mesh, the AP2 SDK (SD JWT, JWT
helper, constraints, models), algovoi-passport-client, algovoi-passport-sdk, the
algovoi-atb result models and the live agent-trust-bench site. Component versions are as
reported by the producing environment: no lockfile ships here, so they are not
independently pinned. The module count and the instance count per module are in the
parameter_instances block of coverage_report.json; this directory does not ship a module
to component mapping, so the component list is the set under test rather than a per
module attribution.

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