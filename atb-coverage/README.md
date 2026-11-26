# ATB coverage map

This directory publishes the honest ATB coverage map and the tool that computes it
from real test evidence.

## What it shows

228 executable tests In Place, 0 Not In Place, 0 Not Applicable, and 772 Not Tested
against a 1000 target. The figure comes from test_results.xml, the JUnit output of a
real pytest run: 228 passed, exit 0. The four finding states follow the PCI DSS ROC
model. Requirement definitions and their allocated procedure counts come from
controls.json. Levels are ASVS style: L1 baseline, L2 standard, L3 depth.

## What it is not

Not a conformance claim, not a certification, and not proof that untested behaviour is
secure. This is falsification framing: a pass proves the tested behaviour holds, while
the Not Tested set may still violate the standard. The coverage report states that
limit rather than hiding it.

## What is here

- coverage_report.py, the tool that computes the four states and writes the reports.
- controls.json and manifest.json, the tool's inputs, included so the map is
  reproducible rather than a bare assertion.
- test_results.xml and executable_test_results.json, the run evidence the counts come
  from.
- coverage_report.md and coverage_report.json, the generated map.

The internal design prose (the control standard narrative and design notes) is
deliberately not included here.

## Reproduce

    py -3.12 coverage_report.py

It reads the files beside it and rewrites coverage_report.md and coverage_report.json.
A change in test_results.xml moves the In Place count and the Not Tested count together,
and the four states always sum to the target.