"""Tests for coverage_report.py itself.

These sit outside tests/ deliberately: they verify the counting tool, not the
payment estate, so they must not inflate the ATB behaviour count.
Run: py -3.12 -m pytest tool_tests -q
"""
from __future__ import annotations

import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("coverage_report", ROOT / "coverage_report.py")
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)


# --- classify -------------------------------------------------------------

@pytest.mark.parametrize("kinds,state,note", [
    (["pass"], "In Place", ""),
    (["pass", "pass"], "In Place", ""),
    (["pass", "skip"], "In Place", "partial coverage"),
    (["xfail"], "Not In Place", "held finding (strict xfail)"),
    (["pass", "xfail"], "Not In Place", "held finding (strict xfail)"),
    (["fail"], "Not In Place", "failed or errored"),
    (["error"], "Not In Place", "failed or errored"),
    (["fail", "xfail"], "Not In Place", "failed or errored"),
    (["skip"], "Not Applicable", "every instance skipped"),
])
def test_classify(kinds, state, note):
    assert cr.classify(kinds) == (state, note)


def test_classify_fails_closed_on_unknown_kind():
    assert cr.classify(["weird"]) == (
        "Not In Place", "unhandled instance kinds: ['weird']")


# --- parse_junit ----------------------------------------------------------

JUNIT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" tests="4" skipped="2">
  <testcase classname="tests.test_mod" name="test_ok"/>
  <testcase classname="tests.test_mod" name="test_bad"><failure message="boom"/></testcase>
  <testcase classname="tests.test_mod" name="test_skip"><skipped type="pytest.skip" message="not today"/></testcase>
  <testcase classname="tests.sub.test_nested" name="test_held[x]"><skipped type="pytest.xfail" message="held"/></testcase>
</testsuite></testsuites>
"""


def _parsed(tmp_path):
    p = tmp_path / "results.xml"
    p.write_text(JUNIT, encoding="utf-8")
    return cr.parse_junit(p)


def test_parse_counts_instances(tmp_path):
    j = _parsed(tmp_path)
    assert j["total"] == 4
    assert j["instances"] == {"pass": 1, "fail": 1, "skip": 1, "xfail": 1}


def test_parse_groups_by_function(tmp_path):
    j = _parsed(tmp_path)
    assert set(j["families"]) == {
        ("test_mod", "test_ok"), ("test_mod", "test_bad"),
        ("test_mod", "test_skip"), ("test_nested", "test_held"),
    }


def test_parse_strips_param_suffix(tmp_path):
    j = _parsed(tmp_path)
    assert ("test_nested", "test_held") in j["families"]


def test_message_falls_back_to_text(tmp_path):
    j = _parsed(tmp_path)
    (_, _), pairs = next((k, v) for k, v in j["families"].items() if k[1] == "test_bad")
    assert pairs[0][1] == "boom"


# --- findings and partition -----------------------------------------------

def test_collect_findings_keeps_xfail_when_function_also_failed():
    families = {("m", "t"): [("fail", "boom"), ("xfail", "held")]}
    held, partial = cr.collect_findings(families)
    assert held[0]["state"] == "Not In Place"
    assert held[0]["reasons"] == ["held"]
    assert partial == []


def test_collect_findings_flags_partial():
    families = {("m", "t"): [("pass", ""), ("skip", "why")]}
    held, partial = cr.collect_findings(families)
    assert partial == ["m.t"]
    assert held == []


def test_partition_is_a_true_complement():
    states = {("m", "a"): "In Place", ("m", "b"): "Not In Place",
              ("m", "c"): "Not Applicable"}
    assert cr.partition(states, 10) == {
        "In Place": 1, "Not In Place": 1, "Not Applicable": 1, "Not Tested": 7}


def test_partition_overflow_exits():
    with pytest.raises(SystemExit):
        cr.partition({("m", "a"): "In Place"}, 0)


def test_stacked_param_suffix_stripped(tmp_path):
    p = tmp_path / "stacked.xml"
    p.write_text(
        '<testsuites><testsuite><testcase classname="tests.test_mod" '
        'name="test_x[a][b]"/></testsuite></testsuites>', encoding="utf-8")
    j = cr.parse_junit(p)
    assert ("test_mod", "test_x") in j["families"]


def test_module_without_prefix_falls_back(tmp_path):
    p = tmp_path / "plain.xml"
    p.write_text(
        '<testsuites><testsuite><testcase classname="pkg.mod" '
        'name="test_y"/></testsuite></testsuites>', encoding="utf-8")
    j = cr.parse_junit(p)
    assert ("mod", "test_y") in j["families"]


# --- results drift check --------------------------------------------------

def _junit(passed, skipped):
    return {"total": passed + skipped,
            "instances": {"pass": passed, "fail": 0, "error": 0,
                          "skip": skipped, "xfail": 0}}


def test_results_consistency_accepts_matching_file():
    res = {"instances": {"collected": 4, "passed": 3, "failed": 0,
                         "errors": 0, "skipped": 1, "xfail": 0}}
    assert cr.check_results_consistency(_junit(3, 1), res) == []


def test_results_consistency_names_the_drift():
    res = {"instances": {"collected": 4, "passed": 2, "failed": 0,
                         "errors": 0, "skipped": 1, "xfail": 0}}
    assert cr.check_results_consistency(_junit(3, 1), res) == ["passed: results=2 xml=3"]


# --- manifest summary check ----------------------------------------------

def test_manifest_summary_detects_stale_block():
    man = {"independent_behaviours": {"distinct_functions": 444,
                                      "states": {"In Place": 440}}}
    rep = {"independent_behaviours": {"distinct_functions": 464,
                                      "states": {"In Place": 460,
                                                 "Not In Place": 4}}}
    diffs = cr.check_manifest_summary(man, rep)
    assert any("distinct_functions" in d for d in diffs)
    assert any("In Place" in d for d in diffs)


def test_manifest_summary_ignores_absent_block():
    rep = {"independent_behaviours": {"distinct_functions": 1, "states": {}}}
    assert cr.check_manifest_summary({}, rep) == []


def test_manifest_summary_accepts_matching_block():
    man = {"independent_behaviours": {"distinct_functions": 2,
                                      "states": {"In Place": 2}}}
    rep = {"independent_behaviours": {"distinct_functions": 2,
                                      "states": {"In Place": 2}}}
    assert cr.check_manifest_summary(man, rep) == []


def test_manifest_summary_detects_stale_instance_block():
    man = {"executable_tests": {"instances": {"collected": 653, "passed": 633}}}
    rep = {"independent_behaviours": {"distinct_functions": 1, "states": {}},
           "parameter_instances": {"total": 684, "passed": 643}}
    diffs = cr.check_manifest_summary(man, rep)
    assert "executable_tests.instances.collected: manifest=653 computed=684" in diffs
    assert "executable_tests.instances.passed: manifest=633 computed=643" in diffs


def test_manifest_summary_ignores_absent_instance_block():
    rep = {"independent_behaviours": {"distinct_functions": 1, "states": {}},
           "parameter_instances": {}}
    assert cr.check_manifest_summary({}, rep) == []

# --- attribution ----------------------------------------------------------

def test_procedure_id_space_covers_every_allocated_procedure():
    controls = {"requirements": [{"id": "R1", "testing_procedures": 3},
                                 {"id": "R2", "testing_procedures": 2}]}
    assert cr.procedure_id_space(controls) == {
        "R1-P001", "R1-P002", "R1-P003", "R2-P001", "R2-P002"}


def test_attribution_rejects_unknown_procedure():
    errs = cr.attribution_errors({"m.f": ["R1-P999"]}, {"R1-P001"}, {"m.f"})
    assert any("unknown procedure" in e for e in errs)


def test_attribution_rejects_unknown_function():
    errs = cr.attribution_errors({"nope": ["R1-P001"]}, {"R1-P001"}, {"m.f"})
    assert any("not a test function" in e for e in errs)


def test_attribution_rejects_double_attribution():
    errs = cr.attribution_errors({"m.f": ["R1-P001"], "m.g": ["R1-P001"]},
                                 {"R1-P001"}, {"m.f", "m.g"})
    assert any("more than once" in e for e in errs)


def test_requirement_state_needs_full_attribution():
    assert cr.requirement_state(2, {"R1-P001"}, {"R1-P001"}) == "Not Tested"


def test_requirement_state_uses_the_weakest_evidence():
    assert cr.requirement_state(2, {"R1-P001", "R1-P002"},
                                {"R1-P001", "R1-P002"}) == "In Place"
    assert cr.requirement_state(2, {"R1-P001", "R1-P002"},
                                {"R1-P001"}) == "Not In Place"


# --- authored procedure text ----------------------------------------------

def test_unauthored_procedures_flags_missing_text():
    assert cr.unauthored_procedures({"m.f": ["R1-P001"]}, {}) == ["R1-P001"]


def test_unauthored_procedures_accepts_authored():
    assert cr.unauthored_procedures({"m.f": ["R1-P001"]},
                                    {"R1-P001": "verify the signing base"}) == []


def test_unauthored_procedures_ignores_empty_attribution():
    assert cr.unauthored_procedures({}, {}) == []

def test_check_components_accepts_a_populated_list():
    assert cr.check_components({"components": ["algovoi-a 0.1.0"]}) == []


@pytest.mark.parametrize("results", [{}, {"components": []}, {"components": "algovoi-a"}])
def test_check_components_fails_closed_without_a_list(results):
    errors = cr.check_components(results)
    assert errors and "no components list" in errors[0]
