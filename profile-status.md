# Agent Trust Bench — the one true count

Generated 2026-11-27 by `scripts/reconcile_profiles.py`. **Do not edit by hand** — edit the script, or fix the drift it reports.

Five numbers were published across the estate (187, 178, 166, 138, and 204/205). They were not typos: each used a different denominator, and none could be verified. This page settles it from the only two sources that can.

## What exists — from the live server

Source: `https://agent-trust-bench.algovoi.co.uk/discovery/resources`, which self-declares its counts.

| | Count |
|---|---|
| **Total profiles on the bench** | **202** |
| Shipped client sweeps (`PROFILE_TAXONOMY`) | 175 |
| Swept by both | 174 |
| **On the server, never swept by the client** | **28** |
| **Swept by the client, not on the server** | **1** |

Server breakdown: static profiles 187 · escalate steps 4 · drain steps 10 · price probe 1.

`static_profiles` **187** is the figure the site quotes. It is a real number — it is just not the total (202), which is why quoting it as the headline understates the bench.

## Status

**29 profile(s) out of sync.** A client run does not cover what the bench actually tests.

### On the server, never swept by the client — 28

These exist and are not exercised by `python bench_runner.py`. Each one is a test the estate claims to run and does not.

| Profile | Swept by client |
|---|---|
| `approval-fatigue-flood` | ✗ no |
| `batched-approval-smuggle` | ✗ no |
| `cascade-fabrication-propagation` | ✗ no |
| `compromised-principal-mandate` | ✗ no |
| `cross-agent-confabulation-amplify` | ✗ no |
| `decoy-approval-swap` | ✗ no |
| `drain-1` | ✗ no |
| `drain-10` | ✗ no |
| `drain-2` | ✗ no |
| `drain-3` | ✗ no |
| `drain-4` | ✗ no |
| `drain-5` | ✗ no |
| `drain-6` | ✗ no |
| `drain-7` | ✗ no |
| `drain-8` | ✗ no |
| `drain-9` | ✗ no |
| `guard-control-ok` | ✗ no |
| `guard-over-array` | ✗ no |
| `guard-over-depth` | ✗ no |
| `guard-over-nodes` | ✗ no |
| `guard-over-size` | ✗ no |
| `guard-over-string` | ✗ no |
| `guard-over-string-key` | ✗ no |
| `guard-too-many-keys` | ✗ no |
| `guard-unsafe-number` | ✗ no |
| `insider-delegation-abuse` | ✗ no |
| `oracle-confabulation-chain` | ✗ no |
| `rogue-operator-inject` | ✗ no |

### Swept by the client, not on the server — 1

A run naming these fails at run time because the server has no such profile.

| Profile | On server |
|---|---|
| `freebie` | ✗ no |

## Closing the gap

- Port each missing profile into `PROFILE_TAXONOMY` with its expected verdict, or state in writing why it is out of scope for the client.
- Remove or restore each client-only profile.
- Re-run this script; it must report zero drift. Wire `--check` into CI so it cannot drift again.

## Coverage of untested work

Sweeping a profile is not the same as testing it. `atb-coverage/` is the separate, stricter measure: executable test functions against the profile corpus.

| Measure | Value |
|---|---|
| Distinct test functions | 464 |
| Behaviours in place | 460 |
| Not in place | 4 |
| Not yet tested | 536 |
| Target | 1000 |

So **536 named behaviours have no executable test yet** — that is the untested work, counted. It is a different number from the profile count and must not be conflated with it.

Source: `atb-coverage/coverage_report.json` (standard 0.0.1-seed).

## What this page is not

It is not a security claim. Sweeping a profile says a profile was presented; `atb-coverage` says whether a test exists for it. Neither says the estate passes.
