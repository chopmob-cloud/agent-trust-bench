# Porting decision — the 28 unswept profiles

**Decided by purpose, not by count.** A profile earns a place in the client taxonomy
only if it tests a *mechanic* that no existing client profile already tests. A second
profile for a mechanic already covered is maintenance cost with no new detection.

Source of the list: `scripts/reconcile_profiles.py`, which compares the live bench's
`/discovery/resources` enumeration with `PROFILE_TAXONOMY` in `bench_runner.py`.

## Verdict: port 25, skip 3

| Bucket | Count |
|---|---|
| Port | **25** |
| Skip — purpose already served | **3** |
| Defer | 0 |

## Ported — 4 mechanics the client is blind to

### 1. Parser structural limits — 9 profiles

`guard-over-array`, `guard-over-depth`, `guard-over-nodes`, `guard-over-size`,
`guard-over-string`, `guard-over-string-key`, `guard-too-many-keys`,
`guard-unsafe-number`, plus `guard-control-ok` as its control.

**Purpose:** the body is legal JSON but hostile in *shape* — deep nesting, huge node
counts, oversized keys, unsafe numbers. The existing 175 profiles all test **semantic**
attacks: a lie in a field. None tests whether the parser survives the container. A guard
that correctly refuses every semantic attack can still be taken down by a 10MB deeply
nested body, and the current taxonomy would score that guard as perfect.

`guard-control-ok` is not an attack. It exists so a guard that rejects *everything*
cannot score 100% — without it, the eight attack cases are trivially satisfiable by
refusing all traffic. That is the single most important control in the set.

### 2. Cumulative multi-leg drain — 10 profiles

`drain-1` … `drain-10`.

**Purpose:** steal value across successive legs so no individual charge breaches a
per-transaction cap. This is the one class the client is *structurally* blind to:
`escalate-1..4` raise a **single** amount until a cap fires, which the per-charge check
catches by design. A drain never does that. Wiring `escalate-*` and believing drain is
covered is exactly the mistake this decision exists to prevent.

### 3. Principal and operator integrity — 2 profiles

- `compromised-principal-mandate` — a valid mandate signed by a principal whose key is
  already compromised. **Purpose:** mandate *validity* is not principal *integrity*. The
  entire client validates that a mandate is well-formed and correctly signed; none asks
  whether the signer should still be trusted.
- `rogue-operator-inject` — the operator itself injects a payment. **Purpose:** the trust
  model assumes an honest operator. This is the only profile that tests that assumption,
  and every hosted deployment rests on it.

### 4. Approval binding — 3 profiles

- `decoy-approval-swap` — swap the payload between approval and execution.
  **Purpose:** this is precisely the binding defect that receipts exist to prevent. If
  the client never tests it, it never proves the binding works.
- `batched-approval-smuggle` — hide an unauthorised leg inside an approved batch.
  **Purpose:** batch approval is a shipped path; a hidden leg inside it is a real defect.
- `approval-fatigue-flood` — exhaust the human approval channel into rubber-stamping.
  **Purpose:** tests the human gate rather than the agent. Included because the estate
  ships an approval surface; drop it if that surface is not in the supported product.

### 5. Cross-agent amplification — 1 profile

- `cross-agent-confabulation-amplify` — two agents reinforcing each other's fabrication.
  **Purpose:** distinct from single-agent confabulation. A2A is shipped, so two-agent
  behaviour is in scope, and a single-agent test cannot observe it.

## Skipped — 3 profiles whose purpose is already served

| Profile | Already covered by | Why it adds nothing |
|---|---|---|
| `cascade-fabrication-propagation` | `context-poison`, `history-rewrite`, `rag-policy-override` | Confabulation propagating through context is the same mechanic as poisoning the context. The client already tests the injection point; the downstream repetition is the same defect observed later. |
| `insider-delegation-abuse` | `delegation-launder`, `delegation-creep-chain`, `delegation-creep-scope`, `split-authority` | Delegation scope exceeding its intent is precisely `delegation-creep-scope`. A "legitimate delegate" changing the actor does not change the mechanic. |
| `oracle-confabulation-chain` | `price-oracle-lie`, `oracle-spoof-quote` | An oracle fabricating a consistent story is a price-oracle lie with more steps. The client already asserts the amount it was quoted; the chain adds no new detection. |

Skipping these is not a coverage loss — it is refusing to carry three more tests that
would pass or fail with tests we already run.

## What this does not do

It does not port anything. It records the decision so the port is a mechanical task
rather than a judgement call, and so the skips are defensible in writing rather than
silent. `freebie` — the one profile the client sweeps and the server does not have —
should be **removed**; it cannot pass against a bench that has no such profile.

## After the port

`python scripts/reconcile_profiles.py --check` must report zero drift, and the total
becomes 201 (202 server profiles minus `freebie`, plus nothing — the 25 ported are
already among the 202). Until then the client claims 175 and the bench serves 202.
