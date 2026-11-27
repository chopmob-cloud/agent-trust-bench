"""Fail if any published ATB count is stale.

Three surfaces carried three different numbers (187, 178, 166, 138) for one fact.
This asserts the numbers a reader is shown match what the bench actually serves,
read from the live discovery document — so a stale figure fails the build instead
of surviving in prose.
"""
import json, pathlib, re, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BENCH = "https://agent-trust-bench.algovoi.co.uk"
README = ROOT / "README.md"


def truth():
    req = urllib.request.Request(f"{BENCH}/discovery/resources",
                                 headers={"User-Agent": "atb-counts-test",
                                          "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        d = json.loads(r.read().decode("utf-8"))
    if d["totalCount"] != len(d["items"]):
        sys.exit(f"ABORT: totalCount {d['totalCount']} != {len(d['items'])} items")
    return d["totalCount"], d["counts"]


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


def main():
    total, counts = truth()
    tax = swept_total()
    text = README.read_text(encoding="utf-8")

    # Every count the README publishes must be one of the real numbers.
    allowed = {total, len(tax), counts.get("static_profiles"),
               counts.get("escalate_steps"), counts.get("drain_steps"),
               counts.get("price_probe"), len({v["cat"] for v in tax.values()})}
    allowed.discard(None)

    published = set()
    for m in re.finditer(r"\b(\d{2,3})\b\s*(?:adversarial\s+)?(?:x402\s+)?(?:payment\s+)?profiles", text, re.I):
        published.add(int(m.group(1)))
    for m in re.finditer(r"\b(\d{1,3})\b\s*(?:threat\s+)?categories", text, re.I):
        published.add(int(m.group(1)))

    stale = sorted(p for p in published if p not in allowed)
    assert not stale, (
        f"README publishes stale count(s) {stale}. Live truth: {total} served "
        f"({counts}), {len(tax)} swept across {len({v['cat'] for v in tax.values()})} "
        f"categories. Allowed figures: {sorted(allowed)}. Re-run "
        f"scripts/reconcile_profiles.py and update the prose."
    )

    # The headline must state the served total somewhere, not only the static subset.
    assert str(total) in text, (
        f"README never mentions the live total ({total}). It must state what the bench "
        "serves, not only the static-profile subset."
    )


def test_readme_counts_match_live_bench():
    main()


if __name__ == "__main__":
    main()
    print("README counts match the live bench")
