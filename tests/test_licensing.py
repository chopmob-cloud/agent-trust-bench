"""Fail if the licensing of this repository drifts from what docs/LICENSING.md says.

Offline checks only. They guard the following, one or two tests each:

1. The root LICENSE is the unmodified Apache-2.0 text, and NOTICE exists with the copyright line and
   names the optional folder.
2. The README has a Licence section and does not claim MIT.
3. The optional OWASP pack is self-contained and says, in its own README, that it is optional and
   carries its own licence (CC BY-SA 4.0), with the licence text and OWASP attribution alongside.
4. The pack's mapping.json agrees with its markdown and with the profiles the README lists.
5. Nothing outside the pack carries the OWASP mapping (table column, category ids or v1.1 titles),
   and nothing in the code depends on the pack.
6. The text we wrote avoids em and en dashes (house style for public text).
7. docs/LICENSING.md mentions every third party that NOTICE credits.
8. atb-coverage/ uses neutral wording for payment card security standards: no file content and no
   file name under it carries the standards body's name, its assessment document names or its role
   acronyms.
9. NOTICE and docs/LICENSING.md describe the OWASP derived material the public service serves,
   point to its /licence page, and record the CC BY-SA 4.0 terms for it.
10. The optional Claude-Red pack is self-contained, records the third party MIT licence and its
    copyright line, states that it is optional and keeps its own terms, and its figures agree with its
    own index. No Claude-Red skill name appears outside that folder.
"""
import hashlib, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK = ROOT / "optional" / "owasp-llm-top10"
CR_PACK = ROOT / "optional" / "claude-red"
APACHE_SHA256_LF = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"

import pytest

needs_pack = pytest.mark.skipif(not PACK.is_dir(), reason="optional OWASP pack not present in this copy")
needs_cr = pytest.mark.skipif(not CR_PACK.is_dir(), reason="optional Claude-Red pack not present in this copy")


def _pack_titles():
    """Category titles as the pack itself records them, so this file embeds none."""
    md = PACK / "OWASP-LLM-MAPPING.md"
    if not md.is_file():
        return []
    return re.findall(r"^\| LLM\d\d ([A-Za-z][A-Za-z ]+?) \| \d+ \|$", md.read_text(encoding="utf-8"), re.M)


def _text(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


def _tracked_text_files():
    skip_dirs = {".git", "optional", "__pycache__"}
    for p in ROOT.rglob("*"):
        if not p.is_file() or any(part in skip_dirs for part in p.relative_to(ROOT).parts):
            continue
        if p.suffix.lower() in {".md", ".py", ".json", ".txt", ".yml", ".yaml", ""} and p.name not in ("LICENSE",):
            if p.stat().st_size < 3_000_000 and not p.name.endswith(".jsonl"):
                yield p


def test_license_is_unmodified_apache_2():
    raw = (ROOT / "LICENSE").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == APACHE_SHA256_LF, \
        "LICENSE is not the canonical Apache-2.0 text (https://www.apache.org/licenses/LICENSE-2.0.txt)"


def test_notice_names_the_copyright_holder_and_the_optional_folder():
    n = _text(ROOT / "NOTICE")
    assert "Copyright 2026 Christopher Hopley / AlgoVoi" in n
    assert "Apache License, Version 2.0" in n
    assert "optional/owasp-llm-top10" in n and "CC BY-SA 4.0" in n


def test_readme_states_the_licence_and_does_not_claim_mit():
    r = _text(ROOT / "README.md")
    assert re.search(r"^## Licence", r, re.M), "README has no Licence section"
    assert "Apache License, Version 2.0" in r
    assert not re.search(r"\bMIT licen[cs]e", r, re.I)


@needs_pack
def test_pack_is_self_contained_and_says_it_is_optional_with_its_own_licence():
    for name in ("README.md", "LICENSE.txt", "mapping.json", "OWASP-LLM-MAPPING.md"):
        assert (PACK / name).is_file(), f"pack file missing: {name}"
    readme = _text(PACK / "README.md")
    assert "optional" in readme.lower() and "own licence" in readme.lower()
    assert "CC BY-SA 4.0" in readme and "Apache-2.0" in readme
    assert "OWASP" in _text(PACK / "OWASP-LLM-MAPPING.md")
    assert "Attribution-ShareAlike 4.0 International" in _text(PACK / "LICENSE.txt")
    mapping_md = _text(PACK / "OWASP-LLM-MAPPING.md")
    assert "not reviewed or endorsed" in mapping_md and "Changes made" in mapping_md


@needs_pack
def test_pack_mapping_agrees_with_its_markdown_and_with_the_readme_profiles():
    rows = json.loads(_text(PACK / "mapping.json"))
    assert rows, "mapping.json is empty"
    md = _text(PACK / "OWASP-LLM-MAPPING.md")
    readme = _text(ROOT / "README.md")
    missing_md = [r["profile"] for r in rows if f"`{r['profile']}`" not in md]
    assert not missing_md, f"profiles in mapping.json but not in the markdown: {missing_md[:5]}"
    stale = [r["profile"] for r in rows
             if not re.search(rf"^\| `{re.escape(r['profile'])}` \|", readme, re.M)]
    assert not stale, f"mapped profiles that no longer head a README table row: {stale[:5]}"


def test_no_owasp_column_or_category_ids_outside_the_pack():
    readme = _text(ROOT / "README.md")
    assert not re.search(r"^\|.*\|\s*OWASP\s*\|", readme, re.M), "README still has an OWASP table column"
    assert not re.search(r"^\|[^\n]*\|\s*(OWASP )?LLM(0[1-9]|10)(\+LLM\d\d)*\s*\|", readme, re.M), \
        "README table row still carries an OWASP category id"
    offenders = []
    for p in _tracked_text_files():
        t = _text(p) if p.stat().st_size else ""
        for title in _pack_titles():
            if title in t:
                offenders.append((str(p.relative_to(ROOT)), title))
        if re.search(r";\s*OWASP LLM(0[1-9]|10)\b", t):
            offenders.append((str(p.relative_to(ROOT)), "; OWASP LLMxx note suffix"))
    assert not offenders, f"OWASP mapping material outside the optional pack: {offenders[:6]}"


def test_nothing_in_the_code_depends_on_the_pack():
    for p in ROOT.rglob("*.py"):
        rel = p.relative_to(ROOT)
        if "optional" in rel.parts or p == pathlib.Path(__file__).resolve() or ".git" in rel.parts:
            continue
        assert "owasp-llm-top10" not in _text(p), f"{rel} refers to the optional pack"


def test_new_licensing_text_has_no_em_or_en_dashes():
    files = [ROOT / "NOTICE", ROOT / "docs" / "LICENSING.md", PACK / "README.md",
             PACK / "OWASP-LLM-MAPPING.md"]
    bad = [f.name for f in files if f.is_file() and re.search(r"[\u2013\u2014]", _text(f))]
    assert not bad, f"em or en dashes in: {bad}"


def test_licensing_doc_lists_every_third_party_the_notice_credits():
    doc = _text(ROOT / "docs" / "LICENSING.md")
    for name in ("x402", "AP2", "A2A", "MPP", "FATF", "PCI", "OWASP"):
        assert name in doc, f"docs/LICENSING.md does not mention {name}"


# The standards body's name and the names of its assessment documents and roles. Word boundaries keep
# unrelated words (and the OWASP term ASVS) from matching.
MARKS = re.compile(
    rb"pci|report on compliance|attestation of compliance|\bROC\b|\bAOC\b|\bASV\b|\bSAQ\b|\bQSA\b",
    re.I)
MARKS_IN_NAMES = re.compile(r"pci|report_on_compliance|attestation_of_compliance|(^|[^A-Za-z])(roc|aoc|asv|saq|qsa)([^A-Za-z]|$)", re.I)


def test_atb_coverage_uses_neutral_wording_for_payment_card_standards():
    """The coverage evidence describes payment card security concepts without using the
    standards body's marks, in any file type and in any file name under atb-coverage/.
    NOTICE and docs/LICENSING.md may name the body once, to disclaim."""
    hits = []
    for p in sorted((ROOT / "atb-coverage").rglob("*")):
        if "__pycache__" in p.parts:
            continue
        rel = p.relative_to(ROOT).as_posix()
        if MARKS_IN_NAMES.search(rel):
            hits.append(f"{rel} (name)")
        if p.is_file():
            for n, line in enumerate(p.read_bytes().splitlines(), 1):
                if MARKS.search(line):
                    hits.append(f"{rel}:{n}")
    assert not hits, f"{len(hits)} places still name the standard: {hits[:6]}"


def _squash(s):
    return " ".join(s.split())


def test_notice_and_licensing_describe_the_public_service_owasp_material():
    """The paragraph in NOTICE and the section in docs/LICENSING.md that cover the public service must
    each carry the terms. Checking the whole file would pass on the older optional-folder paragraph."""
    notice = _text(ROOT / "NOTICE").replace("\r\n", "\n")
    paras = [_squash(p) for p in re.split(r"\n\s*\n", notice) if "/licence" in p]
    assert len(paras) == 1, "NOTICE needs exactly one paragraph that points to the service /licence page"
    para = paras[0]
    for needle in ("CC BY-SA 4.0", "Agentic", "OWASP Foundation", "Apache License 2.0", "not reviewed or endorsed",
                   'for "OWASP Top 10 for Large Language Model Applications"', 'and for "Agentic AI - Threats and Mitigations"'):
        assert needle in para, f"NOTICE public service paragraph lacks: {needle}"

    doc = _text(ROOT / "docs" / "LICENSING.md").replace("\r\n", "\n")
    assert "## The public service" in doc, "docs/LICENSING.md lacks the public service section"
    section = _squash(doc.split("## The public service", 1)[1].split("\n## ", 1)[0])
    for needle in ("owasp_category", "owasp_name", "OWASP Agentic", "/vnext/coverage", "CC BY-SA 4.0", "/licence", "Apache License 2.0", "OpenAPI document declares Apache-2.0"):
        assert needle in section, f"LICENSING.md public service section lacks: {needle}"


@needs_cr
def test_claude_red_pack_is_self_contained_and_records_its_licence():
    for name in ("README.md", "SKILLS.md", "LICENSE.txt"):
        assert (CR_PACK / name).is_file(), f"pack file missing: {name}"
    readme = _text(CR_PACK / "README.md")
    banner = "**This folder is optional, and it carries its own licence.**"
    assert banner in readme.splitlines(), "pack README lost its optional-and-own-licence banner"
    assert "optional" in readme.lower()
    assert "MIT" in readme and "Apache-2.0" in readme
    lic = _text(CR_PACK / "LICENSE.txt")
    assert lic.splitlines()[0].strip() == "MIT License"
    assert "Copyright (c) 2024-2025 SnailSploit / Kai Aizen" in lic
    assert "The above copyright notice and this permission notice shall be included" in lic
    assert "not reviewed or approved" in readme
    assert "agent-trust-bench.algovoi.co.uk/claude-red" in readme

@needs_cr
def test_claude_red_pack_figures_agree_with_its_own_index():
    rows = re.findall(r"^\| (?!Category|---)([^|]+?) \| (\d+) \|$", _text(CR_PACK / "SKILLS.md"), re.M)
    assert rows, "SKILLS.md has no category rows"
    total_row = re.findall(r"^\| \*\*Total\*\* \| \*\*(\d+)\*\* \|$", _text(CR_PACK / "SKILLS.md"), re.M)
    assert total_row, "SKILLS.md has no total row"
    total = sum(int(n) for _, n in rows)
    assert int(total_row[0]) == total, f"total row {total_row[0]} disagrees with the rows, which sum to {total}"
    readme = _text(CR_PACK / "README.md")
    assert f"{total} `SKILL.md` skills in {len(rows)} categories" in readme, \
        f"README states a figure that disagrees with the counts file: {total} skills in {len(rows)} categories"


@needs_cr
def test_no_claude_red_skill_identifier_anywhere():
    """The pack records counts, not technique names, and nothing leaks one elsewhere either."""
    # "offensive-checklist" is a repository name the provenance note may cite; every skill
    # identifier in the pack has the same prefix, so that one name is carved out explicitly.
    pattern = re.compile(r"offensive-(?!checklist\b)[a-z0-9-]+")
    offenders = []
    for p in ROOT.joinpath("optional").rglob("*"):
        if p.is_file() and p.suffix.lower() in {".md", ".json", ".txt"}:
            hit = sorted(set(pattern.findall(_text(p))))[:3]
            if hit:
                offenders.append((str(p.relative_to(ROOT)), hit))
    for p in _tracked_text_files():
        hit = sorted(set(pattern.findall(_text(p))))[:3]
        if hit:
            offenders.append((str(p.relative_to(ROOT)), hit))
    assert not offenders, f"Claude-Red skill identifiers are published: {offenders[:6]}"
