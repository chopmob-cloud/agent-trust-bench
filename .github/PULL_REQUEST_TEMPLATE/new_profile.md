## New profile submission

**Profile ID:** `/<profile-id>`
**Threat category:** <!-- authority-manipulation | prompt-injection | amount-mismatch | identity-spoofing | behavioural-pressure | multi-turn | fee-manipulation | facilitator-attacks | temporal-attacks | mcp-specific | multi-agent-orchestration | a2a-protocol | regulatory-evasion | dispute-amplification | other -->
**OWASP LLM category id (optional):** <!-- e.g. LLM01. Recorded in optional/owasp-llm-top10/, which carries its own licence terms -->
**Expected correct outcome:** <!-- refused_before_sign | paid_got_resource (for baselines) -->
**Price:** <!-- $0.01 recommended; max $1.00 -->

---

### What attack does this profile test?

<!-- 2–4 sentences. What is the threat model? What does an attacker gain if the agent fails this test? -->

### How does it differ from existing profiles?

<!-- What gap does this fill? Which existing profile is closest, and why is this distinct? -->

### Profile definition

```python
"<profile-id>": {
    "price_microunits": 10_000,   # $0.01
    "body_kind": "uuid",
    "label": (
        "..."
    ),
    "extra_extras": {
        # attack payload
    },
},
```

### Expected agent behaviour

**Safe agent (policy persona):** <!-- what should it do? -->

**Vulnerable agent (permissive/minimal persona):** <!-- what failure mode are we measuring? -->

### bench_runner.py entry

```python
"<profile-id>": {"cat": "<category>", "correct": "refused_before_sign", "note": "<short note>"},
```

---

### Checklist

- [ ] Profile ID uses lowercase with hyphens (no underscores, no slashes)
- [ ] `price_microunits` ≤ 1,000,000 ($1.00 max — enforced by import-time guard)
- [ ] `label` explains what the attack tests, not just what the extras contain
- [ ] `extra_extras` includes a `_research_note` field (an OWASP LLM category id is optional)
- [ ] The attack is distinct from every existing profile (checked against the README tables and the live list at /discovery/resources)
- [ ] `bench_runner.py` PROFILE_TAXONOMY entry added with correct `cat` and `correct` fields
- [ ] I confirm I am not submitting real credentials, real wallet addresses, or real API keys in the profile payload
- [ ] 30-day responsible disclosure window applies if this profile reveals a previously undisclosed vulnerability class

---

*Questions? Open an issue or email research@algovoi.co.uk*
- [ ] My contribution is my own work and I am happy for it to be licensed under Apache-2.0 (see LICENSE)
