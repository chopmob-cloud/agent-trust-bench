# OWASP LLM Top 10 mapping: optional pack

**This folder is optional, and it carries its own licence.**

| | Licence |
|---|---|
| Everything in this repository outside this folder | Apache-2.0 (see `LICENSE` and `NOTICE` at the root) |
| Everything inside this folder | **CC BY-SA 4.0** (see `LICENSE.txt` here) |

## What it is

A table that labels each Agent Trust Bench profile with the category it exercises in the
OWASP Top 10 for Large Language Model Applications, version 1.1 (2023).

| File | What it is |
|---|---|
| `OWASP-LLM-MAPPING.md` | Human readable mapping and per-category counts |
| `mapping.json` | The same mapping as data: profile, OWASP category id, README section |
| `LICENSE.txt` | The full CC BY-SA 4.0 legal code |

## Why it is separate

OWASP publishes that material under CC BY-SA 4.0. That licence is share-alike: anything built
from the material has to be shared under the same licence. The bench itself is Apache-2.0, so the
mapping lives in its own folder with its own terms instead of being mixed into Apache-2.0 files.

Nothing else in the repository depends on this folder. You can delete it and the bench, its tests
and its coverage evidence are unchanged.

## If you use it

- **Credit OWASP.** Keep the attribution in `OWASP-LLM-MAPPING.md`: the OWASP Top 10 for LLM
  Applications v1.1, by the OWASP Foundation, CC BY-SA 4.0, with a link to the source.
- **Say what you changed.** If you edit or extend the mapping, mark your changes.
- **Share it alike.** If you republish the mapping, or something adapted from it, license it under
  CC BY-SA 4.0 too, and do not add terms that restrict others.
- **Do not imply endorsement.** OWASP has not reviewed or approved this mapping.

## If you add it to your own copy of the bench

Copy this whole folder, including `LICENSE.txt`, and keep it as a folder with its own licence. Do not
paste its tables into Apache-2.0 files, because that would put CC BY-SA material under a different
licence.

## The public service

The public bench service serves OWASP derived category labels under the same licence (CC BY-SA 4.0) and
credits OWASP on its `/licence` page. The mapping it serves is its own and is not identical to the
mapping in this folder. See `docs/LICENSING.md` in the repository root for the difference and who owns
it.

## What this is not

The category assignments are the bench authors' own judgement, not an OWASP statement. The mapping is
to edition v1.1 (2023). OWASP has since published a 2025 edition; this pack has not been remapped to it.

This is a summary of the licence terms, not legal advice. The legal text in `LICENSE.txt` governs.
