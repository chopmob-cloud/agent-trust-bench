# Licensing

This page records how the Agent Trust Bench is licensed, what it refers to, and what is not settled.
It is a record of what was checked. It is not legal advice.

## Licence of this repository

| Part | Licence | Where |
|---|---|---|
| Everything outside `optional/` | Apache License 2.0 | `LICENSE`, `NOTICE` |
| `optional/owasp-llm-top10/` | CC BY-SA 4.0 | `optional/owasp-llm-top10/LICENSE.txt` |

Copyright line: `Copyright 2026 Christopher Hopley / AlgoVoi (chopmob-cloud)`, the same form used in the
`algovoi-atb` NOTICE.

The `LICENSE` file is the unmodified Apache-2.0 text from https://www.apache.org/licenses/LICENSE-2.0.txt
(11,358 bytes). It is byte-identical, after normalising line endings, to the `LICENSE` in `algovoi-atb`
and `algovoi-agent-guard`.

## Third party material

No third party source code is vendored. The bench re-implements protocol shapes and cites standards by
name or identifier.

| Material | Licence | Read at | Use here | Obligation |
|---|---|---|---|---|
| x402 | Apache-2.0, NOTICE `Copyright 2026 x402 Foundation` | `x402-foundation/x402` LICENSE and NOTICE | Vocabulary, 402 challenge shapes, re-implemented | Credit in NOTICE |
| AP2 (Agent Payments Protocol) | Apache-2.0 | `google-agentic-commerce/AP2` | Vocabulary only | Credit in NOTICE |
| A2A (Agent2Agent) | Apache-2.0 | `a2aproject/A2A` | Vocabulary only | Credit in NOTICE |
| MPP and `tempoxyz/mpp-tools` | MIT, `Copyright (c) 2026 Tempo` | `tempoxyz/mpp-tools` | Vocabulary only | Credit in NOTICE |
| FATF Recommendations | Written content CC BY 4.0, logo and visual identity excluded; data may be used for any purpose with credit | `https://www.fatf-gafi.org/en/pages/terms-conditions.html`, read in a browser on 2026-11-30 and checked against a second capture of the same page | Recommendation numbers as profile labels | Citation `FATF (month, year), Title, URL` if text is quoted; the FATF adaptation disclaimer if adapted; no logo; no endorsement or affiliation claimed |
| PCI DSS | Copyright PCI SSC, no reuse licence located | `https://www.pcisecuritystandards.org/terms_and_conditions/` | Structure only, no text reproduced. `atb-coverage/` uses neutral wording and none of the Council's marks (neutral wording was chosen over descriptive use by the founder; a test enforces it) | None |
| OWASP Top 10 for LLM Applications v1.1 (2023) | CC BY-SA 4.0 | OWASP project README, which states the licence | Category ids and titles, in the optional pack and on the public service (see below) | Attribution, indicate changes, share alike, no endorsement |
| OWASP Agentic AI - Threats and Mitigations | CC BY-SA 4.0 | The document's own licence page, read in the OWASP-hosted PDF (53 pages) | Threat ids (for example T5, T10) cited in profile descriptions on the public service | Attribution naming the project and the asset, share alike, no endorsement |
| `anthropic` (declared dependency) | Apache-2.0 | PyPI metadata | Not redistributed | None for this repository |
| `httpx` (declared dependency) | BSD-3-Clause | PyPI metadata | Not redistributed | None for this repository |

## Why the OWASP mapping is a separate folder

CC BY-SA 4.0 is share-alike. Material adapted from it has to be shared under the same licence, which
cannot be reconciled with putting it inside Apache-2.0 files. Rather than decide whether a mapping table
counts as an adaptation, the mapping lives in `optional/owasp-llm-top10/` with its own licence and
attribution. The rest of the repository does not depend on it; delete the folder and nothing else changes, and the tests skip the pack checks when it is absent.

References by name or identifier elsewhere in the repository, for example a note that cites an OWASP
Agentic risk by name, are plain citations and carry no OWASP text.

## The public service

The public bench service serves some OWASP derived material: `owasp_category` and `owasp_name` in the
`extra` object of each 402 challenge, the OWASP labels on the landing page, threat ids such as
`OWASP Agentic T5` in profile descriptions, and `owasp_covered` and `owasp_missing_vs_bench` in
`/vnext/coverage`. That material, and our assignment of profiles to categories, is licensed under
CC BY-SA 4.0 with the attribution given on the service's `/licence` page. Everything else on the service
follows the Apache License 2.0. The service points to `/licence` from its landing page, its OpenAPI
description, `/.well-known/x402.json` and `/vnext/coverage`.

The service's OpenAPI document declares Apache-2.0. It declared MIT until 2026-11-30, when it was
corrected and the correction was read back from the live document.

The `algovoi-atb` client on PyPI declares Apache-2.0 from release 0.1.9. Releases up to 0.1.8 declare MIT
in their metadata and keep it.

The mapping the service serves is not the same as the mapping in the optional pack. See the open items.

## Trademarks and endorsement

`atb-coverage/` describes payment card security concepts in neutral wording and uses none of the PCI
Security Standards Council's marks; `tests/test_licensing.py` fails if one returns. The Council is named
only in `NOTICE` and this file, to disclaim endorsement. The FATF name is used to cite recommendation
numbers. The OWASP name is used to attribute the optional pack. None of these bodies has reviewed or
endorsed this project. No logo of any of them is used. Wording that would imply compliance,
certification or endorsement must not be added.

## Open items

Each item says who owns it. None has been decided on anyone's behalf.

| Item | Owner | What would settle it |
|---|---|---|
| The OWASP mapping served by the public service differs from the optional pack. Measured on 2026-11-30 from the live service: of the 188 profiles reachable by name, 176 carry a category in `owasp_category` (173 OWASP LLM ids and 3 labelled `FATF`), and the pack maps 125 profiles. 28 profiles that both map have a different category | Repository maintainer | Decide which mapping is authoritative, then regenerate the pack from it so the repository and the service agree |
| On the live service, 3 profiles carry the label `FATF` in the `owasp_category` field, which this page describes as OWASP derived, and 8 profiles carry `LLM10` with an empty `owasp_name`. `LLM10` was Model Theft in the 2023 edition and is Unbounded Consumption in 2025 | Repository maintainer | Decide whether the `FATF` labels move to a field of their own, and whether the `LLM10` profiles get a name from the edition the service uses or are untagged |
| The OWASP pack maps to v1.1 (2023); a 2025 edition exists and was not checked | Repository maintainer | Decide whether to remap, then check the 2025 titles at the source |
| Commit authorship: 75 commits under four identities that appear to be one person; no contributor licence agreement | Founder | Confirm no outside contributions, or collect consent |

## Adding third party material

Before adding anything that comes from outside this repository:

1. Find the licence at the source and read it. Record the URL and the wording.
2. Decide whether you copy it or only cite it. Citing by name or identifier needs credit; copying needs
   the licence's conditions met.
3. If the licence is share-alike or non-commercial, or forbids derivatives, do not put the material in
   Apache-2.0 files. Use a separate folder with its own licence, or leave it out.
4. Add a row to the table above and, if the licence asks for it, an entry to `NOTICE`.
5. Do not use a body's logo, and do not word anything as compliance, certification or endorsement.
