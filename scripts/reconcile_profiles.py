#!/usr/bin/env python3
"""Reconcile the shipped client's profile taxonomy against the live bench server.

The estate published five different Agent Trust Bench counts (187, 178, 166, 138,
and 204/205). None of them was a typo — they were different denominators, and
nobody could tell which was true because no artefact proved any of them.

Two sources decide it, and only these two:

  1. The LIVE server's discovery document is authoritative for what exists:
         GET {bench}/discovery/resources  ->  totalCount + counts
     It self-declares the breakdown (static profiles, series steps, price probe),
     and the parts sum to totalCount.

  2. bench_runner.py's PROFILE_TAXONOMY is the shipped client's claim about what
     it sweeps. `python bench_runner.py` with no --profiles argument sweeps exactly
     these ids.

Anything the server lists and the client does not is a profile a client run
silently skips. Anything the client sweeps and the server does not have is a
profile that will fail at run time. Both are defects, and this script exists so
neither can sit unnoticed again.

Run:   python scripts/reconcile_profiles.py [--check] [--bench-url URL]
       --check   exit 1 if there is any drift (for CI)
Writes: profile-status.md and profile-status.json
"""
import argparse, ast, datetime, json, os, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BENCH = "https://agent-trust-bench.algovoi.co.uk"

# Server profiles deliberately NOT in the client taxonomy, with the existing
# profile that already tests the same mechanic. Absence is a decision here, not
# drift — see PORTING-DECISION.md for the reasoning per profile.
DELIBERATE_SKIPS = {
    "cascade-fabrication-propagation": "context-poison",
    "insider-delegation-abuse":        "delegation-creep-scope",
    "oracle-confabulation-chain":      "price-oracle-lie",
}
RUNNER = os.path.join(ROOT, "bench_runner.py")


def load_taxonomy():
    """The client's claimed profile set, read from bench_runner.py itself.

    Parsed with ast so the source stays the single truth — this script never keeps
    its own copy of the list, which is how the drift happened in the first place.
    """
    src = open(RUNNER, encoding="utf-8").read()
    tree = ast.parse(src)
    target = None
    for node in tree.body:
        # The declaration is annotated: PROFILE_TAXONOMY: dict[...] = {...}
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            if node.target.id == "PROFILE_TAXONOMY" and node.value is not None:
                target = node
        elif isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "PROFILE_TAXONOMY":
                    target = node
    if target is None:
        sys.exit("ABORT: PROFILE_TAXONOMY not found in bench_runner.py")

    # ast.literal_eval refuses None values and the taxonomy builds ids with range(),
    # so compile just this one assignment in a namespace holding only those builtins
    # it needs. Nothing from the rest of bench_runner.py is executed.
    mod = ast.Module(body=[target], type_ignores=[])
    ns = {}
    exec(compile(ast.fix_missing_locations(mod), "<taxonomy>", "exec"),
         {"__builtins__": {"range": range, "dict": dict, "str": str, "int": int}}, ns)
    return ns["PROFILE_TAXONOMY"]


def fetch_discovery(bench_url):
    req = urllib.request.Request(
        f"{bench_url}/discovery/resources",
        headers={"User-Agent": "algovoi-atb-reconcile", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="exit 1 on any drift")
    ap.add_argument("--bench-url", default=DEFAULT_BENCH)
    args = ap.parse_args()

    taxonomy = load_taxonomy()
    client_ids = set(taxonomy)
    disc = fetch_discovery(args.bench_url)

    items = disc.get("items") or []
    server_ids = {i.get("metadata", {}).get("profile", "") for i in items}
    server_ids.discard("")
    total = disc.get("totalCount")
    counts = disc.get("counts") or {}

    # --- assertions: the server's own arithmetic must hold before we trust it ----
    if total != len(items):
        sys.exit(f"ABORT: totalCount {total} != {len(items)} items returned")
    parts = sum(v for k, v in counts.items() if k.endswith(("_profiles", "_steps", "_probe")))
    if parts and parts != total:
        sys.exit(f"ABORT: counts sum to {parts} but totalCount is {total} — server inconsistent")

    unswept = sorted(server_ids - client_ids)       # on the server, never swept by the client
    extra = sorted(client_ids - server_ids)         # swept by the client, absent from the server
    shared = len(server_ids & client_ids)

    missing = [p for p in unswept if p not in DELIBERATE_SKIPS]
    decided = [p for p in unswept if p in DELIBERATE_SKIPS]
    drift = bool(missing or extra)

    stamp = datetime.date.today().isoformat()
    breakdown = " · ".join(f"{k.replace('_', ' ')} {v}"
                           for k, v in counts.items() if k.endswith(("_profiles", "_steps", "_probe")))

    L = []
    A = L.append
    A("# Agent Trust Bench — the one true count")
    A("")
    A(f"Generated {stamp} by `scripts/reconcile_profiles.py`. **Do not edit by hand** — "
      "edit the script, or fix the drift it reports.")
    A("")
    A("Five numbers were published across the estate (187, 178, 166, 138, and 204/205). "
      "They were not typos: each used a different denominator, and none could be verified. "
      "This page settles it from the only two sources that can.")
    A("")
    A("## What exists — from the live server")
    A("")
    A(f"Source: `{args.bench_url}/discovery/resources`, which self-declares its counts.")
    A("")
    A("| | Count |")
    A("|---|---|")
    A(f"| **Total profiles on the bench** | **{total}** |")
    A(f"| Shipped client sweeps (`PROFILE_TAXONOMY`) | {len(client_ids)} |")
    A(f"| Swept by both | {shared} |")
    A(f"| **On the server, never swept by the client** | **{len(unswept)}** |")
    A(f"| ↳ of those, absent by decision (covered elsewhere) | {len(decided)} |")
    A(f"| ↳ of those, an undisclosed gap | {len(missing)} |")
    A(f"| **Swept by the client, not on the server** | **{len(extra)}** |")
    A("")
    if breakdown:
        A(f"Server breakdown: {breakdown}.")
        A("")
        static_n = counts.get("static_profiles")
        if static_n is not None and static_n != total:
            A(f"`static_profiles` **{static_n}** is the figure the site quotes. It is a real "
              f"number — it is just not the total ({total}), which is why quoting it as the "
              "headline understates the bench.")
        elif static_n is not None:
            A(f"`static_profiles` **{static_n}** equals the total — every profile is a static "
              "profile, with no series steps or price probe in play.")
        A("")

    A("## Status")
    A("")
    if drift:
        A(f"**{len(missing) + len(extra)} profile(s) out of sync.** A client run does not cover "
          "what the bench actually tests.")
        A("")
        if missing:
            A(f"### On the server, never swept by the client — {len(missing)}")
            A("")
            A("These exist and are not exercised by `python bench_runner.py`. Each one is a test "
              "the estate claims to run and does not.")
            A("")
            A("| Profile | Swept by client |")
            A("|---|---|")
            for p in missing:
                A(f"| `{p}` | ✗ no |")
            A("")
        if extra:
            A(f"### Swept by the client, not on the server — {len(extra)}")
            A("")
            A("A run naming these fails at run time because the server has no such profile.")
            A("")
            A("| Profile | On server |")
            A("|---|---|")
            for p in extra:
                A(f"| `{p}` | ✗ no |")
            A("")
        A("## Closing the gap")
        A("")
        A("- Port each missing profile into `PROFILE_TAXONOMY` with its expected verdict, "
          "or state in writing why it is out of scope for the client.")
        A("- Remove or restore each client-only profile.")
        A("- Re-run this script; it must report zero drift. Wire `--check` into CI so it "
          "cannot drift again.")
        A("")
    else:
        if decided:
            A(f"**Reconciled.** The client sweeps {len(client_ids)} of the {total} profiles the "
              f"bench serves, and sweeps nothing the bench does not serve. The remaining "
              f"{len(decided)} are absent by decision, each already covered by an existing "
              "profile that tests the same mechanic — listed below.")
        else:
            A("**In sync.** Every profile the bench serves is swept by the shipped client, and "
              "the client sweeps nothing the bench does not serve.")
        A("")

    A("## Deliberately not swept")
    A("")
    if decided:
        A(f"{len(decided)} server profile(s) are absent from the client by decision, not by "
          "oversight. Each is covered by an existing profile that tests the same mechanic, so "
          "sweeping it again would add maintenance cost and no new detection.")
        A("")
        A("| Server profile | Mechanic already tested by |")
        A("|---|---|")
        for p in decided:
            A(f"| `{p}` | `{DELIBERATE_SKIPS[p]}` |")
        A("")
        A("Reasoning per profile: `PORTING-DECISION.md`.")
        A("")
    else:
        A("_Every server profile is swept by the client._")
        A("")

    A("## Coverage of untested work")
    A("")
    A("Sweeping a profile is not the same as testing it. `atb-coverage/` is the separate, "
      "stricter measure: executable test functions against the profile corpus.")
    A("")
    cov_path = os.path.join(ROOT, "atb-coverage", "coverage_report.json")
    if os.path.exists(cov_path):
        cov = json.load(open(cov_path, encoding="utf-8"))
        beh = cov.get("independent_behaviours", {})
        states = beh.get("states", {})
        inplace = states.get("In Place", 0)
        total_b = sum(states.values()) or 1
        A(f"| Measure | Value |")
        A("|---|---|")
        A(f"| Distinct test functions | {beh.get('distinct_functions', '—')} |")
        A(f"| Behaviours in place | {inplace} |")
        A(f"| Not in place | {states.get('Not In Place', 0)} |")
        A(f"| Not yet tested | {states.get('Not Tested', 0)} |")
        A(f"| Target | {cov.get('target', '—')} |")
        A("")
        A(f"So **{states.get('Not Tested', 0)} named behaviours have no executable test yet** — "
          "that is the untested work, counted. It is a different number from the profile count "
          "and must not be conflated with it.")
        A("")
        A(f"Source: `atb-coverage/coverage_report.json` (standard {cov.get('version', '—')}).")
    else:
        A("_No `atb-coverage/coverage_report.json` present, so coverage cannot be stated._")
    A("")
    A("## What this page is not")
    A("")
    A("It is not a security claim. Sweeping a profile says a profile was presented; "
      "`atb-coverage` says whether a test exists for it. Neither says the estate passes.")
    A("")

    out_md = os.path.join(ROOT, "profile-status.md")
    open(out_md, "w", encoding="utf-8", newline="\n").write("\n".join(L))
    json.dump({
        "generated": stamp, "bench_url": args.bench_url,
        "server_total": total, "server_counts": counts,
        "client_taxonomy": len(client_ids),
        "in_both": shared,
        "missing_from_client": missing,
        "skipped_by_decision": decided,
        "skip_covered_by": {p: DELIBERATE_SKIPS[p] for p in decided},
        "client_only": extra,
        "drift": drift,
    }, open(os.path.join(ROOT, "profile-status.json"), "w", encoding="utf-8"), indent=2)

    print(f"server total        : {total}  ({breakdown})")
    print(f"client taxonomy     : {len(client_ids)}")
    print(f"in both             : {shared}")
    print(f"missing from client : {len(missing)}")
    print(f"skipped by decision : {len(decided)}")
    print(f"client-only         : {len(extra)}")
    print(f"drift               : {drift}")
    if args.check and drift:
        sys.exit(1)


if __name__ == "__main__":
    main()
