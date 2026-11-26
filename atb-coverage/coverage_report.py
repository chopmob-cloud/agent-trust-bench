"""Coverage report: applies PCI DSS finding states to the real executable tests.

Reads:
  test_results.xml   the actual pytest JUnit evidence (authoritative)
  controls.json      the 6 objective / 12 requirement control standard
  manifest.json      target and suite metadata

Emits:
  coverage_report.md   human readable, per requirement, four finding states
  coverage_report.json machine readable

Honesty rules baked in:
  - The only In Place procedures are executable tests that actually ran and
    passed in test_results.xml. Nothing named but unbuilt is ever In Place.
  - The module to requirement map is coarse (module level) and is declared
    with the test-name evidence that justifies it. Mapped counts overlap
    because one module feeds several requirements, so they are labelled
    shared and are never summed to a total.
  - The four finding states partition the 1000 target: In Place (passed),
    Not In Place (failed/errored), Not Applicable (skipped), Not Tested
    (target minus passed). The named roadmap (1086 procedures) is reported
    separately and is never counted as tests.
  - Falsification framing: green proves the tested behaviours hold; it does
    not prove conformance. The Not Tested set is stated, not hidden.
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import Counter

# test_results.xml is produced locally by pytest (--junitxml), not fetched from
# any remote, so it is trusted input. Prefer defusedxml when present to harden
# against XXE and billion laughs regardless, and fall back to stdlib only for
# this trusted local artefact.
try:  # pragma: no cover - depends on environment
    from defusedxml import ElementTree as ET  # type: ignore
except Exception:  # pragma: no cover
    import xml.etree.ElementTree as ET  # noqa: S405 - trusted local JUnit only

HERE = pathlib.Path(__file__).parent

# Coarse module to requirement map, justified by the test names read from
# test_results.xml on 2026-11-26:
#   test_substrate  -> JCS canonicalisation, hashing, action/settlement binding
#                      (R1) and audit hash chain / tamper evidence (R9)
#   test_rfc9421    -> signing base + covered components (R1), content digest
#                      crypto (R4), nonce/freshness replay resistance (R5)
#   test_agent_guard-> settlement binding + replay (R5), caps/scope/payee (R7),
#                      countersign keys (R8), ledger append/tamper (R9),
#                      tamper and replay attacks (R10)
#   test_ac2_x402   -> JWS receipt alg allowlist + JCS payload (R4/R5),
#                      receipt attribution (R9)
MODULE_REQUIREMENTS = {
    "test_substrate": ["R1", "R9"],
    "test_rfc9421_verifier": ["R1", "R4", "R5"],
    "test_agent_guard": ["R5", "R7", "R8", "R9", "R10"],
    "test_ac2_x402_receipt": ["R4", "R5", "R9"],
}

# ASVS style levels, assigned by risk reduction if absent (a proposal, stated
# as such). L1 = breaks payment if missing, L2 = strong protection, L3 = depth.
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


def parse_junit(path: pathlib.Path):
    root = ET.parse(path).getroot()
    per_module = Counter()
    passed_m = Counter()
    failed = 0
    errors = 0
    skipped = 0
    total = 0
    for tc in root.iter("testcase"):
        cn = tc.get("classname", "")
        parts = cn.split(".")
        mod = parts[1] if len(parts) > 1 else cn
        total += 1
        per_module[mod] += 1
        bad = any(c.tag in ("failure", "error") for c in tc)
        skip = any(c.tag == "skipped" for c in tc)
        if bad:
            if any(c.tag == "failure" for c in tc):
                failed += 1
            else:
                errors += 1
        elif skip:
            skipped += 1
        else:
            passed_m[mod] += 1
    return {
        "total": total, "passed": total - failed - errors - skipped,
        "failed": failed, "errors": errors, "skipped": skipped,
        "per_module": dict(per_module), "passed_by_module": dict(passed_m),
    }


def main() -> int:
    controls = json.loads((HERE / "controls.json").read_text(encoding="utf-8"))
    manifest = json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))
    junit = parse_junit(HERE / "test_results.xml")

    target = int(manifest.get("target", 1000))
    allocated = sum(r["testing_procedures"] for r in controls["requirements"])

    in_place = junit["passed"]
    not_in_place = junit["failed"] + junit["errors"]
    not_applicable = junit["skipped"]
    not_tested = target - in_place - not_in_place - not_applicable
    if not_tested < 0:
        sys.exit(
            f"executable tests ({in_place + not_in_place + not_applicable}) "
            f"exceed the target ({target}); raise the target in manifest.json"
        )
    four_states = {
        "In Place": in_place,
        "Not In Place": not_in_place,
        "Not Applicable": not_applicable,
        "Not Tested": not_tested,
    }
    assert sum(four_states.values()) == target, "four states must partition the target"

    # Mapped executable tests per requirement (shared, not partitioned).
    mapped = Counter()
    for mod, reqs in MODULE_REQUIREMENTS.items():
        n = junit["passed_by_module"].get(mod, 0)
        for r in reqs:
            mapped[r] += n

    rows = []
    for r in controls["requirements"]:
        rid = r["id"]
        alloc = r["testing_procedures"]
        got = mapped.get(rid, 0)
        # Requirement level state stays Not Tested until every allocated
        # procedure is individually attributed to a passing executable case.
        # Module level mapping is coarse and its counts overlap (one test
        # module feeds several requirements), so it can show where tests exist
        # but cannot prove a requirement is fully met. Claiming In Place from a
        # shared, overlapping count would be double counting. The real In Place
        # count is at procedure granularity (the four_states block above).
        state = "Not Tested"
        rows.append({
            "id": rid, "level": REQ_LEVEL.get(rid, "L2"),
            "objective": r["objective"], "title": r["title"],
            "allocated": alloc, "executable_mapped": got, "state": state,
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
        "target": target,
        "allocated_named_procedures": allocated,
        "executable_tests": junit["total"],
        "four_states": four_states,
        "levels": LEVEL_MEANING,
        "requirements": rows,
        "level_rollup": level_roll,
    }
    (HERE / "coverage_report.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")

    # Human readable markdown.
    L = []
    L.append("# ATB coverage report (four finding states)")
    L.append("")
    L.append(f"Generated from the live pytest run in test_results.xml. "
             f"Executable tests: {junit['total']} "
             f"(passed {junit['passed']}, failed {junit['failed']}, "
             f"errors {junit['errors']}, skipped {junit['skipped']}).")
    L.append("")
    L.append(f"Target: {target} executable procedures. "
             f"Named roadmap (not tests): {allocated} procedures.")
    L.append("")
    L.append("## Finding states (PCI DSS model, partitions the target)")
    L.append("")
    L.append("| State | Count | Meaning |")
    L.append("|---|---:|---|")
    L.append(f"| In Place | {in_place} | executable test ran and passed |")
    L.append(f"| Not In Place | {not_in_place} | executable test ran and failed |")
    L.append(f"| Not Applicable | {not_applicable} | test skipped, out of scope |")
    L.append(f"| Not Tested | {not_tested} | named but no executable case yet |")
    L.append("")
    L.append("## Per requirement")
    L.append("")
    L.append("Mapped counts are the passing executable tests that feed a "
             "requirement at module granularity. They are shared across "
             "requirements and are not summed to a total. Requirement level "
             "state stays Not Tested until each allocated procedure is "
             "individually attributed to a passing test; the In Place count "
             "above is at procedure granularity, not requirement granularity.")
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

    # Console summary.
    print(f"executable tests: {junit['total']}  passed: {junit['passed']}  "
          f"failed: {junit['failed']}  errors: {junit['errors']}  "
          f"skipped: {junit['skipped']}")
    print(f"target: {target}   named roadmap: {allocated}")
    print("four states:", four_states)
    print(f"{'req':<4}{'lvl':<5}{'alloc':>7}{'mapped':>8}  state")
    for row in rows:
        print(f"{row['id']:<4}{row['level']:<5}{row['allocated']:>7}"
              f"{row['executable_mapped']:>8}  {row['state']}")
    print("wrote coverage_report.md and coverage_report.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())