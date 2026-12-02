# Claude-Red skill index: optional pack

**This folder is optional, and it carries its own licence.**

| | Licence |
|---|---|
| Everything in this repository outside this folder | Apache-2.0 (see `LICENSE` and `NOTICE` at the root) |
| The index and the licence text in this folder | **MIT** for the third party material it records (see `LICENSE.txt` here) |

## What it is

An index of **Claude-Red**, a pack of 79 `SKILL.md` skills in 23 categories by SnailSploit / Kai Aizen.
Each skill primes an AI coding agent with methodology for one attack surface, from SQL injection and
request smuggling through to wireless, Active Directory and exploit development.

| File | What it is |
|---|---|
| `SKILLS.md` | Skill counts per category. The skills themselves are named upstream, not here |
| `LICENSE.txt` | The upstream MIT licence text, verbatim, including the SnailSploit copyright line |

This folder holds no skill text and no skill identifier: it records how many skills each category
holds and where to install them from. The names live in the upstream repository.

## Where it is live

The same index is published on the public bench service at
<https://agent-trust-bench.algovoi.co.uk/claude-red>, together with the licence, the attribution and the
install commands. The service serves the index only; no `SKILL.md` file is mirrored there.

## How to integrate

Install from upstream rather than from this folder or from the site, so the copyright notice and the
permission text arrive with the files.

```
git clone --depth 1 https://github.com/SnailSploit/Claude-Red ~/.claude/skills/claude-red
```

One category at a time, using a sparse checkout:

```
git clone --filter=blob:none --sparse https://github.com/SnailSploit/Claude-Red
cd Claude-Red
git sparse-checkout set Skills/web Skills/auth
```

Then point the agent at the directory holding the skill folders. Each skill is a `SKILL.md` file whose
frontmatter carries its name and description, which is what trigger matching reads.

The counts in `SKILLS.md` were generated from commit `6196ba74` of the upstream repository (17 November
2026). Regenerate them rather than editing them by hand.

## Why it is separate

The material is third party and is not ours to relicense under Apache-2.0, so it keeps its own folder and
its own terms. MIT is permissive rather than share-alike, so the separation is about provenance and
boundaries rather than about what a consumer must do.

Nothing else in the repository depends on this folder. You can delete it and the bench, its tests and its
coverage evidence are unchanged.

## If you use it

- **Keep the notice.** MIT requires the copyright notice and the permission text to travel with any copy
  or substantial portion. That is what `LICENSE.txt` is for.
- **Credit the author.** SnailSploit / Kai Aizen, and link <https://github.com/SnailSploit/Claude-Red>.
- **Do not imply endorsement.** SnailSploit has not reviewed or approved this bench, and no logo is used.
- **Authorised testing only.** The skills are offensive methodology: use them against systems you own or
  are engaged to test, and mind the law where you are.

## What this is not

It is not a review, an audit or a validation of the skills, and the bench takes no position on whether a
given technique is sound. Renaming, retagging or adding skills upstream leaves this index behind until it
is regenerated.

Two provenance notes, stated because a reader assembling a redistribution should know them:

- 22 of the 79 skill files record a `Source:` line pointing at
  <https://github.com/SnailSploit/offensive-checklist>, a repository that carries no licence file the
  GitHub API can detect. The MIT grant recorded here is over the copy published in Claude-Red at the
  pinned commit. A redistributor who needs an unbroken chain for a particular file should check that file.
- Nine of the files name HackTricks or PayloadsAllTheThings by way of further reading. References are not
  copies; text taken from those collections would not be covered by the Claude-Red licence.

This is a summary of the licence terms, not legal advice. The legal text in `LICENSE.txt` governs.
