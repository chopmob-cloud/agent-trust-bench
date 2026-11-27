# ATB coverage matrix and overlap audit

Rewritten 2026-11-27 against the suite in the platform tree after the overlap
audit and the COSE, ML-DSA, RSA and structured field value work. Every claim
here was checked against a file or a run, not carried over.

## Method

Every test module in `platform-bench/tests` was scanned for the corpus keys it
reads, the domain terms its assertions mention, and its function count. Corpus
classes used by more than one module and module pairs sharing two or more domain
terms were treated as overlap candidates, then each candidate was opened and read
to decide whether it was duplication or legitimately different vectors.

## Overlaps found and resolved

| Overlap | Verdict | Action |
|---|---|---|
| test_rfc9421_negative_vectors versus test_rfc9421_negative_corpus | genuine duplication: same five classes, same corpus family, the older lane reading v1 only | older lane deleted, its one unique behaviour (the Ed25519-only core refusing ECDSA and RSA rather than downgrading) moved into the corpus lane |
| test_substrate_pqc roundtrip versus test_pqc_mldsa_corpus | not duplication: roundtrip proves self consistency with generated keys, the corpus proves interoperability against fixed vectors | both kept |
| test_rfc9421_negative_corpus versus test_rfc9421_verifier | not duplication: message level request verification versus vector level primitive behaviour | kept |
| test_ac2_x402_receipt versus settlement preimage lanes | not duplication: receipt verification, canonicalisation and settlement preimage are separate claims over shared vocabulary | kept |
| test_agent_guard versus test_agent_guard_boundary | not duplication: mandate policy versus hostile input at the boundary | kept |
| test_rfc9421_jws_corpus versus test_pqc_mldsa_corpus | not duplication: JOSE verification versus post quantum signatures | kept |

A duplicated pass inflates the map exactly as much as a fabricated one, so the
duplicate lane was deleted rather than marked xfail.

## False held findings withdrawn

Two held findings claimed no provider existed. Both were wrong, and in the same
way: the provider was already installed.

| Claim | What was true | Evidence |
|---|---|---|
| RSA verification has no provider anywhere in the estate | cryptography verifies all seven rsa_verify vectors, RSA-PSS-SHA512 and RSA v1_5-SHA256, both controls and all five negative cases | 7 of 7 agree |
| ECDSA has no provider | algovoi-rfc9421-ecdsa 0.1.0 verifies, and jwcrypto verifies ES256 | real tests replaced the xfail |

The RSA claim survived a first probe only because the probe read `pk_hex` when
the corpus field is `pub_spki_hex`, so every verification failed and the five
negative vectors agreed by accident. One field name away from publishing a false
gap as fact.

## Areas and their state

| Area | Lane | Provider | State |
|---|---|---|---|
| RFC 9421 signing base, both parsers, key gate, Ed25519, ECDSA, RSA | test_rfc9421_negative_corpus, test_rfc9421_verifier | core verifier, ecdsa add-on, cryptography | covered, v1 to v3 deduped |
| JWS compact, alg none, confusion, RS256, ES256, kid, crit | test_rfc9421_jws_corpus | jwcrypto, core verifier for EdDSA | covered, 29 vectors |
| COSE Sig_structure, deterministic CBOR, ES256, EdDSA, PS256 | test_rfc9421_cose_corpus | cbor2, cryptography, core verifier | covered after the rebuild |
| COSE protected-header policy and crit labels | none | no component implements them | gap: the draft tests checked a helper written in the test file, so they were removed rather than counted |
| ML-DSA-65 verify, tamper, wrong key, domain separation, malformed | test_pqc_mldsa_corpus | algovoi_substrate_pqc 0.1.2, pqcrypto 0.4.0 | covered, 21 vectors, no xfails |
| Structured field values, generic grammar | none | core verifier parses only signature header grammar | out of scope rather than covered: a draft lane marked 65 of 71 generic vectors xfail, which measures the provider's narrow scope, not a defect |
| Signature-Input and Signature parsing | test_rfc9421_negative_corpus | core verifier | covered there, so the SFV draft added nothing |
| Web Bot Auth | none | 31 vectors available, no directory client | gap |
| FAPI message signing | none | 27 vectors available, cryptography covers PS256 | gap, pure test work |
| x402 and AC2 receipts | test_ac2_x402_receipt | algovoi_receipt_verifier | covered |
| AP2 mandates, constraints, SD JWT | test_ap2_* | ap2 sdk checkout | covered, unpublished dependency |
| Agent guard admission and boundary | test_agent_guard, test_agent_guard_boundary | algovoi_agent_guard | covered |
| Passport issue and guard | test_passport_* | passport sdk and client | covered |
| Mesh intent, licence, tamper | test_mesh_* | algovoi-mesh checkout | covered, unpublished |
| Audit chain and bundle | test_audit_* | algovoi_audit_verifier | covered |
| ATB result models | test_algovoi_atb_models | algovoi_atb wheel | covered |
| MPP | none | TypeScript implementation in mpp-fork, mppx dependency | gap, needs a TypeScript lane |
| UCP | none | nothing on disk | blocked, not a roadmap item until something exists |

## What comprehensiveness requires next

1. FAPI message signing, because cryptography already covers PS256 and the
   vectors exist, so it is pure test work.
2. Web Bot Auth, with the directory and SSRF classes marked honestly if no
   directory client exists.
3. COSE header policy needs a real implementation before it can be tested; the
   test file is the wrong place for it, as the withdrawn draft showed.
4. A TypeScript lane for MPP, run from pytest through a subprocess, or an
   explicit decision that MPP is out of scope until a Python verifier exists.
5. UCP stays blocked and should not appear on the roadmap count until something
   exists to test.

## Rules this audit produced

1. A behaviour may appear in two lanes only when the vectors and the layer both
   differ. Same corpus family with the same assertions is duplication and the
   older lane is deleted.
2. A check implemented inside a test file is not coverage. The COSE header
   policy draft passed because its own helper worked, which is the same defect
   as a self-check test counting toward the map.
3. Before publishing a missing provider, import it. Two of the five held
   findings were false for want of an import and one field name.
4. Out of scope is not the same as failed. A provider that deliberately parses
   one header grammar is not defective for refusing generic structured field
   vectors, and those belong outside the target rather than in Not In Place.