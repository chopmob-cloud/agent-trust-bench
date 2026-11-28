"""Reconcile the published coverage statement with its own evidence, over HTTP.

Fetches the live coverage JSON and compares it, field by field, with the repo
artefact, the README figures, the four-state arithmetic and every held row.

    py -3.12 verify_live.py            # fetches the live site
    py -3.12 verify_live.py --offline  # compares repo files only

Exit 0 only when every check passes. A stale deployment fails here, which a
repo-only check cannot see.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
LIVE_URL = "https://agent-trust-bench.algovoi.co.uk/coverage.json"
LIVE_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; atb-coverage-verifier/1.0)"}


def fetch_live(timeout: float = 20.0) -> dict:
    request = urllib.request.Request(LIVE_URL, headers=LIVE_HEADERS)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def verify(live: dict) -> list[str]:
    repo = json.loads((HERE / "coverage_report.json").read_text(encoding="utf-8"))
    results = json.loads((HERE / "executable_test_results.json").read_text(encoding="utf-8"))
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    failures: list[str] = []

    def same(label, live_value, repo_value, needles=()):
        ok = live_value == repo_value
        print(f"{label:22} live={live_value!s:26} repo={repo_value!s:26} {'MATCH' if ok else 'MISMATCH'}")
        if not ok:
            failures.append(f"{label}: live {live_value} != repo {repo_value}")
        for needle in needles:
            if needle not in readme:
                failures.append(f"README does not contain {needle!r}")

    ls, rs = live["independent_behaviours"]["states"], repo["independent_behaviours"]["states"]
    same("states", ls, rs, (str(rs["In Place"]), str(rs["Not In Place"]), str(rs["Not Tested"])))
    same("distinct functions", live["independent_behaviours"]["distinct_functions"],
         repo["independent_behaviours"]["distinct_functions"],
         (str(repo["independent_behaviours"]["distinct_functions"]),))
    same("target", live["target"], repo["target"], (str(repo["target"]),))
    same("named procedures", live["allocated_named_procedures"], repo["allocated_named_procedures"],
         (str(repo["allocated_named_procedures"]),))

    lp, rp = live["parameter_instances"], repo["parameter_instances"]
    same("instances total", lp.get("total"), rp.get("total"), (f"{rp['total']:,}",))
    same("instances passed", lp.get("passed"), rp.get("passed"), (f"{rp['passed']:,}",))
    same("instances xfail", lp.get("xfail"), rp.get("xfail"), (str(rp["xfail"]),))

    live_components, repo_components = live.get("components") or [], repo.get("components") or []
    same("components", len(live_components), len(repo_components), (str(len(repo_components)),))
    if live_components and repo_components and sorted(live_components) != sorted(repo_components):
        failures.append("component lists differ element-wise")

    total = sum(rs[k] for k in ("In Place", "Not In Place", "Not Applicable", "Not Tested"))
    tested = rs["In Place"] + rs["Not In Place"]
    functions = repo["independent_behaviours"]["distinct_functions"]
    print(f"\nstates sum {total} (target {live['target']}); tested {tested}; functions {functions}")
    if total != live["target"]:
        failures.append(f"states sum {total} != target {live['target']}")
    if tested != functions:
        failures.append(f"tested states {tested} != functions {functions}")
    if rp["passed"] + rp["skipped"] + rp["xfail"] != rp["total"]:
        failures.append("instance totals do not add up")

    held_rows = re.findall(r"^\| (test_\w+) \| (test_\w+) \|", readme, re.M)
    print(f"held rows {len(held_rows)}; Not In Place {rs['Not In Place']}")
    if len(held_rows) != rs["Not In Place"]:
        failures.append(f"held rows {len(held_rows)} != Not In Place {rs['Not In Place']}")
    return failures


def main() -> int:
    if "--offline" in sys.argv:
        live = json.loads((HERE / "coverage_report.json").read_text(encoding="utf-8"))
        print("offline: comparing the repo artefact with itself and the README\n")
    else:
        live = fetch_live()
        print(f"live: {LIVE_URL}\n")
    failures = verify(live)
    print("\nRESULT:", "PASS" if not failures else "FAIL")
    for failure in failures:
        print("  -", failure)
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())