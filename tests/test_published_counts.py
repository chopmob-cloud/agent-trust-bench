"""Fail if a published ATB figure disagrees with the bench that serves it.

Three surfaces carried three different numbers (187, 178, 166, 138) for one fact.
This asserts that the numbers a reader is shown match what the bench actually
serves, read from the live discovery documents, so a stale figure fails the build
instead of surviving in prose.

Four independent checks:

1. README profile counts are real numbers (served total, swept, static, steps).
2. README threat-category count equals the count the live bench declares. The
   client taxonomy carries its own, different, label count; that one is not the
   figure the site publishes and must not stand in for it.
3. profile-status.md quotes the same coverage figures as coverage_report.json,
   the artefact it is generated from.
4. The PR template and the README contributing rules do not hardcode a profile count.
"""
import json, pathlib, re, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BENCH = "https://agent-trust-bench.algovoi.co.uk"
README = ROOT / "README.md"
STATUS_MD = ROOT / "profile-status.md"
COVERAGE = ROOT / "atb-coverage" / "coverage_report.json"
PR_TEMPLATE = ROOT / ".github" / "PULL_REQUEST_TEMPLATE" / "new_profile.md"


def _get(path):
    req = urllib.request.Request(f"{BENCH}{path}",
                                 headers={"User-Agent": "atb-counts-test",
                                          "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))


def truth():
    d = _get("/discovery/resources")
    if d["totalCount"] != len(d["items"]):
        sys.exit(f"ABORT: totalCount {d['totalCount']} != {len(d['items'])} items")
    return d["totalCount"], d["counts"], d["items"]


def declared_categories():
    """The category count the live bench declares, cross-checked against its own list."""
    d = _get("/.well-known/x402.json")
    declared = d["_counts"]["threat_categories"]
    listed = len(d["threat_categories"])
    if declared != listed:
        sys.exit(f"ABORT: bench declares {declared} categories but lists {listed}")
    return declared


def swept_total():
    """How many profiles the shipped client actually sweeps."""
    import ast
    tree = ast.parse((ROOT / "bench_runner.py").read_text(encoding="utf-8"))
    node = None
    for x in tree.body:
        if isinstance(x, ast.AnnAssign) and getattr(x.target, "id", None) == "PROFILE_TAXONOMY":
            node = x
    if node is None:
        sys.exit("ABORT: PROFILE_TAXONOMY not found")
    ns = {}
    exec(compile(ast.fix_missing_locations(ast.Module(body=[node], type_ignores=[])),
                 "<t>", "exec"),
         {"__builtins__": {"range": range, "dict": dict, "str": str, "int": int}}, ns)
    return ns["PROFILE_TAXONOMY"]


def readme_profile_counts(text):
    found = set()
    for m in re.finditer(r"\b(\d{2,3})\b\s*(?:adversarial\s+)?(?:x402\s+)?(?:payment\s+)?profiles", text, re.I):
        found.add(int(m.group(1)))
    return found


def readme_category_counts(text):
    return {int(m.group(1)) for m in
            re.finditer(r"\b(\d{1,3})\b\s*(?:threat\s+)?categories", text, re.I)}


def main():
    total, counts, items = truth()
    tax = swept_total()
    categories = declared_categories()
    text = README.read_text(encoding="utf-8")

    # 1. Every profile count the README publishes must be one of the real numbers.
    allowed = {total, len(tax), counts.get("static_profiles"),
               counts.get("escalate_steps"), counts.get("drain_steps"),
               counts.get("price_probe")}
    allowed.discard(None)
    stale = sorted(p for p in readme_profile_counts(text) if p not in allowed)
    assert not stale, (
        f"README publishes stale profile count(s) {stale}. Live truth: {total} served "
        f"({counts}), {len(tax)} swept. Allowed figures: {sorted(allowed)}. Re-run "
        f"scripts/reconcile_profiles.py and update the prose.")

    # The headline must state the served total somewhere, not only the static subset.
    assert str(total) in text, (
        f"README never mentions the live total ({total}). It must state what the bench "
        "serves, not only the static-profile subset.")

    # 2. The category count must be the one the live bench declares, not the
    # client taxonomy's own label count.
    wrong = sorted(c for c in readme_category_counts(text) if c != categories)
    assert not wrong, (
        f"README publishes {wrong} threat categories; the live bench declares "
        f"{categories} (/.well-known/x402.json). The client taxonomy has "
        f"{len({v['cat'] for v in tax.values()})} labels, which is a different measure.")

    # When the README tables document fewer profiles than the bench serves, the
    # section must say so and point at the complete list.
    names = {i["metadata"]["profile"] for i in items
             if isinstance(i.get("metadata"), dict) and i["metadata"].get("profile")}
    documented = {m for m in re.findall(r"`/([a-z0-9][a-z0-9\-]*)`", text)} & names
    if len(documented) < len(names):
        start = text.index("## Threat profiles")
        section = text[start:text.index("\n## ", start + 5)]
        assert "/discovery/resources" in section, (
            f"README tables document {len(documented)} of {len(names)} served profiles "
            "but the Threat profiles section does not point at /discovery/resources.")


def test_readme_counts_match_live_bench():
    main()


def test_profile_status_quotes_the_coverage_report():
    """profile-status.md is generated; its coverage block must match its source."""
    beh = json.loads(COVERAGE.read_text(encoding="utf-8"))
    states = beh["independent_behaviours"]["states"]
    expected = {
        "Distinct test functions": beh["independent_behaviours"]["distinct_functions"],
        "Behaviours in place": states["In Place"],
        "Not in place": states["Not In Place"],
        "Not yet tested": states["Not Tested"],
        "Target": beh["target"],
    }
    page = STATUS_MD.read_text(encoding="utf-8")
    for label, want in expected.items():
        m = re.search(rf"\|\s*{re.escape(label)}\s*\|\s*([\d,]+)\s*\|", page)
        assert m, f"profile-status.md has no '{label}' row"
        got = int(m.group(1).replace(",", ""))
        assert got == want, (f"profile-status.md says {label} = {got}; "
                             f"coverage_report.json says {want}. Re-run scripts/reconcile_profiles.py.")


def test_contribution_text_hardcodes_no_profile_count():
    """The PR template and the README contributing rules must not carry a count."""
    for path in (PR_TEMPLATE, README):
        text = path.read_text(encoding="utf-8")
        hits = re.findall(r"\b\d{2,3}\s+existing\s+profiles", text, re.I)
        assert not hits, (f"{path.name} hardcodes a profile count {hits}; point at "
                          "/discovery/resources instead so it cannot go stale.")


if __name__ == "__main__":
    main()
    test_profile_status_quotes_the_coverage_report()
    test_contribution_text_hardcodes_no_profile_count()
    print("published counts match the live bench")
