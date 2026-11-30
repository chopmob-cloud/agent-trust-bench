"""Coverage report: applies assessment finding states to the real executable tests.

Reads:
  test_results.xml   the actual pytest JUnit evidence (authoritative)
  controls.json      the 6 objective / 12 requirement control standard
  manifest.json      target and suite metadata

Emits:
  coverage_report.md   human readable, per requirement, four finding states
  coverage_report.json machine readable

Counting rules, and why:
  - Independence is a distinct test function (module plus function name). One
    parametrised function run over many vectors is ONE behaviour with many
    instances, so 102 instances of one assertion are not 102 independent
    checks. Instances are reported beside the behaviour count as evidence
    volume and are never added to it.
  - In Place means the distinct function passed on every non skipped instance.
    A function with some skipped instances is In Place and flagged partial.
  - Not In Place means the function failed, errored, or carries a held finding
    recorded as a strict xfail. A defect is never filed as Not Applicable.
  - Not Applicable means every instance of the function was skipped, with the
    reason kept in test_results.xml.
  - Not Tested is the true complement of the three states against the target,
    never a max(0, ...) that hides an overflow.
  - The four states must partition the target; the tool exits non zero if they
    do not, rather than printing a number that cannot be true.
  - Falsification framing: green proves the tested behaviours hold; it does not
    prove conformance.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

# test_results.xml is produced locally by pytest (--junitxml), not fetched from
# any remote, so it is trusted input. defusedxml is preferred when present to
# harden against XXE and billion laughs anyway; the stdlib fallback is used only
# for this trusted local artefact, which is why the noqa is scoped to it.
try:  # pragma: no cover - depends on environment
    from defusedxml import ElementTree as ET  # type: ignore
except Exception:  # pragma: no cover
    import xml.etree.ElementTree as ET  # noqa: S405 - trusted local JUnit only

HERE = pathlib.Path(__file__).parent

# Coarse module to requirement map, justified by the test names read from
# test_results.xml. Counts are distinct In Place functions per module, shared
# across the requirements a module feeds, and never summed to a total.
MODULE_REQUIREMENTS = {
    # Canonicalisation, binding, hashing, receipt preimages.
    "test_substrate": ["R1", "R9"],
    "test_substrate_jcs_extra": ["R1"],
    "test_substrate_binding_helpers": ["R1", "R5"],
    "test_substrate_chain_composite_caip": ["R1", "R5", "R9"],
    "test_substrate_receipt_preimage_namespaces": ["R1", "R9"],
    "test_substrate_pqc": ["R2", "R4"],
    "test_jcs_edge_vectors": ["R1"],
    "test_caip_edge_vectors": ["R1", "R5"],
    # HTTP message signatures, digest and replay.
    "test_rfc9421_verifier": ["R1", "R4", "R5"],
    "test_rfc9421_negative_vectors": ["R1", "R4", "R5", "R10"],
    # Agent guard: settlement binding, caps, countersign, ledger, attacks.
    "test_agent_guard": ["R5", "R7", "R8", "R9", "R10"],
    "test_agent_guard_boundary": ["R7", "R9"],
    "test_abuse_resistance": ["R1", "R10"],
    # AC2 and x402 receipts.
    "test_ac2_x402_receipt": ["R4", "R5", "R9"],
    # Audit bundle verification and aggregate checks.
    "test_audit_verifier_bundle": ["R9", "R10"],
    "test_audit_aggregate": ["R9"],
    # Mesh: intent, negotiation, licences, signed artefact tamper.
    "test_mesh_intent_negotiation": ["R5", "R7"],
    "test_mesh_licence": ["R6", "R12"],
    "test_mesh_signed_tamper": ["R1", "R9", "R10"],
    # AP2 mandate models, JWT and disclosure.
    "test_ap2_models": ["R7"],
    "test_ap2_jwt_helper": ["R4", "R5", "R8"],
    "test_ap2_sdjwt_helpers": ["R3", "R5"],
    "test_ap2_constraints": ["R7"],
    "test_ap2_payment_constraints": ["R7"],
    "test_ap2_payment_evaluators": ["R7", "R8"],
    "test_ap2_checkout_constraints": ["R7"],
    # Agent passport: identity, headers, policy and guard.
    "test_passport_client": ["R4", "R8"],
    "test_passport_guard": ["R7", "R8"],
    "test_passport_holder": ["R8"],
}

# Fallback ASVS style levels, used only when controls.json carries no level.
REQ_LEVEL = {
    "R1": "L1", "R5": "L1", "R8": "L1",
    "R2": "L2", "R3": "L2", "R4": "L2", "R7": "L2", "R9": "L2",
    "R6": "L3", "R10": "L3", "R11": "L3", "R12": "L3",
}
LEVEL_MEANING = {
    "L1": "Baseline. If absent the payment path is insecure.",
    "L2": "Standard. Strong protection expected of any production agent payer.",
    "L3": "Depth. Defence in depth, supply chain, regulatory and governance evidence.",
}


def _message(node) -> str:
    # pytest writes the reason to the message attribute and repeats it in the
    # element text; prefer the attribute, fall back to text so a held finding is
    # never blank. Markdown rendering escapes pipes; the JSON keeps it whole.
    text = (node.get("message") or "").strip()
    if not text:
        text = (node.text or "").strip()
    return text.replace("\n", " ")


def parse_junit(path: pathlib.Path):
    root = ET.parse(path).getroot()
    families = defaultdict(list)  # (module, function) -> [(kind, message)]
    per_module = Counter()
    instances = Counter()
    for tc in root.iter("testcase"):
        cn = tc.get("classname", "")
        parts = cn.split(".")
        # classname is "<package>.<module>" or "<package>.<module>.<Class>".
        # The module is the LAST segment beginning "test_", so nesting cannot
        # pick an outer package; if none matches, the final segment is used.
        mods = [p for p in parts if p.startswith("test_")]
        # Prefer a segment that is a known requirement-bearing module, so a class
        # named test_something cannot shadow the module. Fall back to the last
        # test_ segment, then to the final segment.
        mod = next((p for p in reversed(mods) if p in MODULE_REQUIREMENTS),
                   mods[-1] if mods else (parts[-1] if parts else cn))
        # pytest appends one or more "[param]" groups to a parametrised id. Strip
        # only trailing bracket groups, so an unclosed or interior bracket is
        # left exactly as pytest reported it.
        raw_name = tc.get("name") or ""
        func = re.sub(r"(\[[^\]]*\])+$", "", raw_name)
        per_module[mod] += 1

        fail, err, skip = tc.find("failure"), tc.find("error"), tc.find("skipped")
        if fail is not None:
            kind, msg = "fail", _message(fail)
        elif err is not None:
            kind, msg = "error", _message(err)
        elif skip is not None:
            if skip.get("type") == "pytest.xfail":
                kind, msg = "xfail", _message(skip)
            else:
                kind, msg = "skip", _message(skip)
        else:
            kind, msg = "pass", ""
        instances[kind] += 1
        families[(mod, func)].append((kind, msg))
    return {
        "instances": dict(instances),
        "total": sum(instances.values()),
        "per_module": dict(per_module),
        "families": dict(families),
    }


def classify(kinds) -> tuple[str, str]:
    """Return (state, note) for one distinct test function."""
    seen = set(kinds)
    if "fail" in seen or "error" in seen:
        return "Not In Place", "failed or errored"
    if "xfail" in seen:
        return "Not In Place", "held finding (strict xfail)"
    if seen == {"skip"}:
        return "Not Applicable", "every instance skipped"
    if "pass" in seen:
        return "In Place", "partial coverage" if "skip" in seen else ""
    # Fail closed: an outcome this tool does not recognise is not evidence of
    # passing, so it is reported as Not In Place with the kinds named.
    return "Not In Place", f"unhandled instance kinds: {sorted(seen)}"


def collect_findings(families):
    """Return (held, partial) for a families mapping.

    A held finding is any function carrying a strict xfail, whatever its primary
    state, so a function that also failed does not lose its xfail reasons.
    """
    held, partial = [], []
    for (mod, func), pairs in sorted(families.items()):
        state, note = classify([k for k, _ in pairs])
        if state == "In Place" and note == "partial coverage":
            partial.append(f"{mod}.{func}")
        xfail_msgs = [m for k, m in pairs if k == "xfail"]
        if xfail_msgs:
            held.append({
                "module": mod, "function": func, "state": state,
                "instances": len(pairs),
                "xfail_instances": len(xfail_msgs),
                "reasons": sorted({m for m in xfail_msgs if m}) or ["held finding"],
            })
    return held, partial


def partition(behaviour_states, target):
    """Four finding states, with Not Tested as the true complement.

    Raises SystemExit when the behaviours overflow the target, rather than
    printing a number that cannot be true.
    """
    counts = Counter(behaviour_states.values())
    in_place = counts.get("In Place", 0)
    not_in_place = counts.get("Not In Place", 0)
    not_applicable = counts.get("Not Applicable", 0)
    not_tested = target - in_place - not_in_place - not_applicable
    if not_tested < 0:
        raise SystemExit(
            f"distinct behaviours ({in_place + not_in_place + not_applicable}) "
            f"exceed the target ({target}); raise the target in manifest.json")
    return {
        "In Place": in_place,
        "Not In Place": not_in_place,
        "Not Applicable": not_applicable,
        "Not Tested": not_tested,
    }


def check_results_consistency(junit, results: dict) -> list[str]:
    """Return a list of disagreements between the XML and the shipped results.

    executable_test_results.json is quoted by the README as authoritative, so a
    silent divergence between it and test_results.xml would publish two truths.
    Comparing here makes that a hard failure instead of a drift risk.
    """
    inst = results.get("instances") or {}
    expected = {
        "collected": junit["total"],
        "passed": junit["instances"].get("pass", 0),
        "failed": junit["instances"].get("fail", 0),
        "errors": junit["instances"].get("error", 0),
        "skipped": junit["instances"].get("skip", 0),
        "xfail": junit["instances"].get("xfail", 0),
    }
    diffs = []
    for key, want in expected.items():
        got = inst.get(key)
        if got != want:
            diffs.append(f"{key}: results={got} xml={want}")
    return diffs


def check_components(results: dict) -> list[str]:
    """The published JSON must name the components it was produced against.

    The README quotes a component count, so a map that omits the list while the
    prose counts it cannot be checked against its own evidence. This fails
    closed rather than publishing a report whose provenance is only a sentence.
    """
    components = results.get("components")
    if not isinstance(components, list) or not components:
        return ["executable_test_results.json carries no components list"]
    return []


def check_manifest_summary(manifest: dict, report: dict) -> list[str]:
    """Return differences between a manifest summary block and the computed map.

    manifest.json is an input, but older copies carried a summary of the map
    that no longer matched it. Where the block exists it must agree with the
    computed figures, or a reader of the manifest sees a second truth.
    """
    diffs: list[str] = []
    block = manifest.get("independent_behaviours")
    ib = report.get("independent_behaviours") or {}
    if isinstance(block, dict):
        for state, value in (ib.get("states") or {}).items():
            got = (block.get("states") or {}).get(state)
            if got != value:
                diffs.append(f"states.{state}: manifest={got} computed={value}")
        got = block.get("distinct_functions")
        if got != ib.get("distinct_functions"):
            diffs.append(
                f"distinct_functions: manifest={got} computed={ib.get('distinct_functions')}")
    # The manifest also carries a nested executable_tests block. A stale copy
    # there is just as misleading as a stale state count, so it is checked too.
    et = (manifest.get("executable_tests") or {}).get("instances") or {}
    pi = report.get("parameter_instances") or {}
    for key, report_key in (("collected", "total"), ("passed", "passed"),
                            ("failed", "failed"), ("errors", "errors"),
                            ("skipped", "skipped"), ("xfail", "xfail")):
        if key in et and et[key] != pi.get(report_key):
            diffs.append(
                f"executable_tests.instances.{key}: manifest={et[key]} "
                f"computed={pi.get(report_key)}")
    return diffs


def procedure_id_space(controls: dict) -> set[str]:
    """Every allocated procedure, as R<n>-P<nnn>.

    controls.json gives a count per requirement rather than a procedure list, so
    the id space is generated from that count. Attribution is what turns a count
    into evidence, and it cannot be invented here.
    """
    ids: set[str] = set()
    for r in controls["requirements"]:
        for i in range(1, int(r["testing_procedures"]) + 1):
            ids.add(f"{r['id']}-P{i:03d}")
    return ids


def attribution_errors(attrib: dict, valid_ids: set[str],
                       functions: set[str]) -> list[str]:
    """Refuse attribution that points at nothing, or at the same thing twice."""
    errors: list[str] = []
    seen: set[str] = set()
    for fn, pids in attrib.items():
        if fn not in functions:
            errors.append(f"{fn}: not a test function in this run")
        for pid in pids:
            if pid not in valid_ids:
                errors.append(f"{fn}: unknown procedure {pid}")
            elif pid in seen:
                errors.append(f"{pid}: attributed more than once")
            seen.add(pid)
    return errors


def requirement_state(allocated: int, attributed: set[str],
                      passing: set[str]) -> str:
    """A requirement is only as strong as its weakest piece of evidence."""
    if allocated <= 0:
        return "Not Applicable"
    if len(attributed) < allocated:
        return "Not Tested"
    return "In Place" if attributed <= passing else "Not In Place"


def unauthored_procedures(attrib: dict, procedures: dict) -> list[str]:
    """Attribution may only point at procedures whose text has been written.

    controls.json allocates procedures as counts, so an id space can be
    generated, but attributing a test function to R1-P017 means nothing until
    somebody has written down what R1-P017 requires. Until then the honest
    position is zero attributed, not a number that looks like progress.
    """
    if not attrib:
        return []
    if not procedures:
        return sorted({pid for pids in attrib.values() for pid in pids})
    return sorted({pid for pids in attrib.values() for pid in pids
                   if pid not in procedures})


def main() -> int:
    controls = json.loads((HERE / "controls.json").read_text(encoding="utf-8"))
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    junit = parse_junit(HERE / "test_results.xml")

    results_path = HERE / "executable_test_results.json"
    if not results_path.exists():
        sys.exit("executable_test_results.json is missing; refusing to publish a "
                 "map without the evidence file beside the XML")
    results = json.loads(results_path.read_text(encoding="utf-8"))
    drift = check_results_consistency(junit, results) + check_components(results)
    if drift:
        sys.exit("executable_test_results.json disagrees with test_results.xml: "
                 + "; ".join(drift))
    consistency = "results match the XML"

    target = int(manifest.get("target", 1000))
    allocated = sum(r["testing_procedures"] for r in controls["requirements"])

    behaviours = {(m, f): classify([k for k, _ in ps])[0]
                  for (m, f), ps in junit["families"].items()}
    held, partial = collect_findings(junit["families"])
    four_states = partition(behaviours, target)
    in_place = four_states["In Place"]
    not_in_place = four_states["Not In Place"]
    not_applicable = four_states["Not Applicable"]
    not_tested = four_states["Not Tested"]
    # Not Tested is defined as the complement, so the four states partition the
    # target by construction; only the overflow above can break it.

    # Attribution: which test function proves which allocated procedure. The
    # file is optional, but an empty or absent file is reported as zero
    # attributed rather than treated as a clean sheet.
    attrib_path = HERE / "attributions.json"
    attrib = (json.loads(attrib_path.read_text(encoding="utf-8"))
              if attrib_path.exists() else {})
    functions = {".".join((m, f)) for (m, f) in behaviours}
    valid_ids = procedure_id_space(controls)
    errors = attribution_errors(attrib, valid_ids, functions)
    if errors:
        sys.exit("attributions.json is not usable: " + "; ".join(errors))
    procedures_path = HERE / "procedures.json"
    procedures = (json.loads(procedures_path.read_text(encoding="utf-8"))
                  if procedures_path.exists() else {})
    unauthored = unauthored_procedures(attrib, procedures)
    if unauthored:
        sys.exit("attribution names procedures with no authored requirement text: "
                 + ", ".join(unauthored[:10])
                 + (f" and {len(unauthored) - 10} more" if len(unauthored) > 10 else "")
                 + "; write procedures.json before attributing them")
    passing_functions = {".".join(k) for k, v in behaviours.items()
                         if v == "In Place"}
    per_req_attr = {r["id"]: set() for r in controls["requirements"]}
    per_req_pass = {r["id"]: set() for r in controls["requirements"]}
    for fn, pids in attrib.items():
        rid_of = lambda pid: pid.split("-")[0]
        for pid in pids:
            per_req_attr.setdefault(rid_of(pid), set()).add(pid)
            if fn in passing_functions:
                per_req_pass.setdefault(rid_of(pid), set()).add(pid)
    attributed_ids = set().union(*attrib.values()) if attrib else set()
    passing_ids = set()
    for fn, pids in attrib.items():
        if fn in passing_functions:
            passing_ids.update(pids)

    # Distinct In Place functions per module, shared across requirements.
    in_place_by_module = Counter()
    for (mod, _func), state in behaviours.items():
        if state == "In Place":
            in_place_by_module[mod] += 1
    mapped = Counter()
    for mod, reqs in MODULE_REQUIREMENTS.items():
        for r in reqs:
            mapped[r] += in_place_by_module.get(mod, 0)

    rows = []
    # controls.json carries no level field today, so REQ_LEVEL is applied
    # uniformly. Refuse to mix sources if a future standard carries levels for
    # only some requirements.
    with_level = sum(1 for r in controls["requirements"] if r.get("level"))
    if with_level not in (0, len(controls["requirements"])):
        sys.exit("controls.json carries levels for some requirements but not all; "
                 "fix the standard before reporting")
    for r in controls["requirements"]:
        rid = r["id"]
        rows.append({
            "id": rid,
            "level": r.get("level") or REQ_LEVEL.get(rid, "L2"),
            "objective": r["objective"],
            "title": r["title"],
            "allocated": r["testing_procedures"],
            "executable_mapped": mapped.get(rid, 0),
            "attributed_procedures": len(per_req_attr.get(rid, set())),
            # Requirement state is computed only from procedures attributed to
            # this requirement, never from a shared module count.
            "state": requirement_state(r["testing_procedures"],
                                       per_req_attr.get(rid, set()),
                                       per_req_pass.get(rid, set())),
        })

    level_roll = {}
    for row in rows:
        lv = row["level"]
        level_roll.setdefault(lv, {"requirements": 0, "allocated": 0})
        level_roll[lv]["requirements"] += 1
        level_roll[lv]["allocated"] += row["allocated"]

    report = {
        "standard": controls["standard"],
        "version": controls["version"],
        "generated_from": ["test_results.xml", "controls.json", "manifest.json"],
        "counting_rule": (
            "Independence is a distinct test function (module plus function "
            "name). Parameter instances are evidence volume and are never "
            "added to the independence count. A strict xfail is a held finding "
            "and is Not In Place, never Not Applicable."),
        "disclaimer": (
            "Coverage statement only. Not a conformance claim, not a "
            "certification, not an assessment under any payment card standard, not endorsed by any standards body, and it does not "
            "grant compliance with any such standard."),
        "components_provenance": (
            "Versions are those pip reported inside the clean container the "
            "evidence was produced in. A published wheel was installed from "
            "PyPI at the version it served; a source build was built from the "
            "source tree because PyPI does not serve it. No lockfile ships in "
            "this directory."),
        "components": results["components"],
        "evidence_consistency": consistency,
        "attribution": {
            "allocated_procedures": allocated,
            "attributed_procedures": len(attributed_ids),
            "attributed_to_passing_functions": len(passing_ids),
            "unattributed_procedures": allocated - len(attributed_ids),
            "authored_procedures": len(procedures),
            "source": "attributions.json" if attrib_path.exists() else "absent",
        },
        "target": target,
        "allocated_named_procedures": allocated,
        "independent_behaviours": {
            "distinct_functions": len(behaviours),
            "states": four_states,
            "partial_coverage": partial,
            "held_findings": held,
        },
        "parameter_instances": {
            "total": junit["total"],
            "passed": junit["instances"].get("pass", 0),
            "failed": junit["instances"].get("fail", 0),
            "errors": junit["instances"].get("error", 0),
            "skipped": junit["instances"].get("skip", 0),
            "xfail": junit["instances"].get("xfail", 0),
            "per_module": junit["per_module"],
        },
        "levels": LEVEL_MEANING,
        "requirements": rows,
        "level_rollup": level_roll,
    }
    mdiff = check_manifest_summary(manifest, report)
    if mdiff:
        sys.exit("manifest.json summary disagrees with the computed map: "
                 + "; ".join(mdiff))
    (HERE / "coverage_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")

    inst = report["parameter_instances"]
    L = []
    L.append("# ATB coverage report (four finding states)")
    L.append("")
    L.append(f"Generated from the live pytest run in test_results.xml. "
             f"Independent behaviours: {len(behaviours)} distinct test functions. "
             f"Parameter instances: {inst['total']} "
             f"(passed {inst['passed']}, failed {inst['failed']}, "
             f"errors {inst['errors']}, skipped {inst['skipped']}, "
             f"xfail {inst['xfail']}).")
    L.append("")
    L.append("Independence is counted per distinct test function. A function run "
             "over many vectors is one behaviour with many instances, so "
             "instances are evidence volume and are never added to the "
             "behaviour count.")
    L.append("")
    L.append(f"Target: {target} executable procedures. "
             f"Named roadmap (not tests): {allocated} procedures.")
    L.append("")
    L.append("## Finding states (assessment model, partitions the target)")
    L.append("")
    L.append("| State | Behaviours | Meaning |")
    L.append("|---|---:|---|")
    L.append(f"| In Place | {in_place} | distinct function passed on every "
             f"non skipped instance |")
    L.append(f"| Not In Place | {not_in_place} | distinct function failed, "
             f"errored, or carries a held finding as a strict xfail |")
    L.append(f"| Not Applicable | {not_applicable} | every instance of the "
             f"function was skipped, reason kept |")
    L.append(f"| Not Tested | {not_tested} | named but no executable function yet |")
    L.append("")
    if held:
        L.append("## Held findings (Not In Place, not scope exclusions)")
        L.append("")
        L.append("| Module | Function | Instances | xfail | Reason |")
        L.append("|---|---|---:|---:|---|")
        for h in held:
            reason = "; ".join(h["reasons"]).replace("|", "\\|")
            L.append(f"| {h['module']} | {h['function']} | {h['instances']} | "
                     f"{h['xfail_instances']} | {reason} |")
        L.append("")
    if partial:
        L.append("## Partial coverage")
        L.append("")
        for p in partial:
            L.append(f"- {p}: some instances skipped, the rest passed.")
        L.append("")
    L.append("## Per requirement")
    L.append("")
    L.append("Mapped counts are distinct In Place functions in the modules that "
             "feed a requirement, shared across requirements and never summed "
             "to a total. Requirement level state stays Not Tested until each "
             "allocated procedure is individually attributed to a passing "
             "function.")
    L.append("")
    L.append("| Req | Lvl | Objective | Title | Allocated | Exec mapped | State |")
    L.append("|---|---|---|---|---:|---:|---|")
    for row in rows:
        L.append(f"| {row['id']} | {row['level']} | {row['objective']} | "
                 f"{row['title']} | {row['allocated']} | "
                 f"{row['executable_mapped']} | {row['state']} |")
    L.append("")
    L.append("## Levels (cumulative, ASVS model)")
    L.append("")
    L.append("| Level | Requirements | Allocated | Meaning |")
    L.append("|---|---:|---:|---|")
    for lv in ("L1", "L2", "L3"):
        d = level_roll.get(lv, {"requirements": 0, "allocated": 0})
        L.append(f"| {lv} | {d['requirements']} | {d['allocated']} | "
                 f"{LEVEL_MEANING[lv]} |")
    L.append("")
    L.append("## Falsification statement")
    L.append("")
    L.append("A passing test proves the tested behaviour holds. It does not "
             "prove conformance, because the Not Tested set above may still "
             "violate the standard. This is falsification testing: a failure "
             "proves non conformance with certainty, a pass does not prove "
             "conformance.")
    L.append("")
    (HERE / "coverage_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")

    print(f"distinct functions: {len(behaviours)}   "
          f"instances: {inst['total']} (passed {inst['passed']}, "
          f"skipped {inst['skipped']}, xfail {inst['xfail']})")
    print(f"target: {target}   named roadmap: {allocated}")
    print("four states:", four_states)
    print(f"held findings (xfail functions): {len(held)}   partial: {len(partial)}")
    print("wrote coverage_report.md and coverage_report.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())