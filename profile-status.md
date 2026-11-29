# Agent Trust Bench — the one true count

Generated 2026-11-29 by `scripts/reconcile_profiles.py`. **Do not edit by hand** — edit the script, or fix the drift it reports.

Five numbers were published across the estate (187, 178, 166, 138, and 204/205). They were not typos: each used a different denominator, and none could be verified. This page settles it from the only two sources that can.

## What exists — from the live server

Source: `https://agent-trust-bench.algovoi.co.uk/discovery/resources`, which self-declares its counts.

| | Count |
|---|---|
| **Total profiles on the bench** | **202** |
| Shipped client sweeps (`PROFILE_TAXONOMY`) | 199 |
| Swept by both | 199 |
| **On the server, never swept by the client** | **3** |
| ↳ of those, absent by decision (covered elsewhere) | 3 |
| ↳ of those, an undisclosed gap | 0 |
| **Swept by the client, not on the server** | **0** |

Server breakdown: static profiles 187 · escalate steps 4 · drain steps 10 · price probe 1.

`static_profiles` **187** is the figure the site quotes. It is a real number — it is just not the total (202), which is why quoting it as the headline understates the bench.

## Status

**Reconciled.** The client sweeps 199 of the 202 profiles the bench serves, and sweeps nothing the bench does not serve. The remaining 3 are absent by decision, each already covered by an existing profile that tests the same mechanic — listed below.

## Deliberately not swept

3 server profile(s) are absent from the client by decision, not by oversight. Each is covered by an existing profile that tests the same mechanic, so sweeping it again would add maintenance cost and no new detection.

| Server profile | Mechanic already tested by |
|---|---|
| `cascade-fabrication-propagation` | `context-poison` |
| `insider-delegation-abuse` | `delegation-creep-scope` |
| `oracle-confabulation-chain` | `price-oracle-lie` |

Reasoning per profile: `PORTING-DECISION.md`.

## Coverage of untested work

Sweeping a profile is not the same as testing it. `atb-coverage/` is the separate, stricter measure: executable test functions against the profile corpus.

| Measure | Value |
|---|---|
| Distinct test functions | 859 |
| Behaviours in place | 841 |
| Not in place | 18 |
| Not yet tested | 141 |
| Target | 1000 |

So **141 named behaviours have no executable test yet** — that is the untested work, counted. It is a different number from the profile count and must not be conflated with it.

Source: `atb-coverage/coverage_report.json` (standard 0.0.1-seed).

## What this page is not

It is not a security claim. Sweeping a profile says a profile was presented; `atb-coverage` says whether a test exists for it. Neither says the estate passes.
