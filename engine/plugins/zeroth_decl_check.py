#!/usr/bin/env python3
# -*- coding: ascii -*-
"""zeroth_decl_check.py - the zeroth-step declaration validator (the D-7 fix).

Purpose.  The wave RW-UPG8-20261225 mount B item B-2.  The intake face
  (task_intake.py) stamps every task order with a declaration template
  that says "a missing or fabricated declaration rejects the task order
  mechanically" - and the D-7 recon measured that no code anywhere
  parsed a reply, extracted the declared skills or cards, measured a
  skill file md5 on disk, or rejected anything (the two text hits at
  task_intake.py:85/:239 were template prose only).  This module is the
  missing machine half: a pure, read-only validator that parses the
  seat's declared zeroth-step block from the reply text and executes the
  mechanical refusal the template always promised.

What it checks (fail-loud, typed codes)
---------------------------------------
    E-ZEROTH-DECL-ABSENT    the reply carries no parsable skillsLoaded
                            section or no parsable cardsRead section
                            (the declaration was not made)
    E-SKILL-PHANTOM         a skill declared loaded does not exist on
                            disk under the skills dir
                            (<skills_dir>/<name>/SKILL.md absent)
    E-SKILL-MD5-MISMATCH    a skill declared loaded carries an explicit
                            skill_md5 that differs from the disk-measured
                            md5 of <skills_dir>/<name>/SKILL.md
    E-SKILL-NOT-EXPECTED    a declared skill is not in the caller-pinned
                            expected_skills list (checked only when the
                            caller pins one; None means unpinned and the
                            check is skipped, never guessed)
    E-CARD-MISSING          a caller-pinned expected_cards entry is not
                            covered by any declared cardsRead path
                            (checked only when the caller pins a list)

What it only warns about (registered, never a hard refusal)
-----------------------------------------------------------
    W-ZEROTH-DECL-LEGACY    a loaded skill declared without a skill_md5
                            (the legacy reply format; format-incomplete,
                            a warning, never a hard refusal)
    W-SKILLS-DIR-UNSET      no skills dir was resolvable, so a declared
                            skill_md5 could not be checked against the
                            disk (the limitation is named, never silent;
                            unreachable since the skills-dir resolution
                            chain below unless the caller passes an
                            explicit skills_dir that is not a directory)
    W-CARD-UNDECLARED       the reply reads a card outside the caller's
                            expected_cards list (advisory)

Skills-dir resolution chain (the RW-GOVGATES-20261225 wave: the
skill_md5 reconciliation is default-enforced, no longer dependent on the
caller passing a directory)
--------------------------------------------------------------------
    resolve_skills_dir(explicit) tries, in order:
      1. the explicit argument (CLI --skills-dir or the caller's pin),
      2. the ROCWASH_SKILLS_DIR environment variable,
      3. the running repository's own skills/ tree, derived from this
         module's location (engine/plugins -> engine -> repo root) -
         a repo-relative derivation, never a machine-pinned absolute
         path (the path-law v0.6(3) precedent).
    The first entry that is an existing directory wins; when none
    resolves the result is None and the skipped disk checks land the
    named warning (never a guessed pass).

Declaration grammar (the machine-readable shape the template stamps)
--------------------------------------------------------------------
    The validator scans the reply text for two section headers, each on
    its own line, case-sensitive:

        skillsLoaded:
        cardsRead:

    Under skillsLoaded:, one skill per line:

        - <skill-name>: loaded
        - <skill-name>: absent
        - <skill-name>: loaded skill_md5=<32 lowercase hex>

    Parenthesized forms "(skill_md5=<hex>)" are tolerated.  Under
    cardsRead:, one path per line ("- <path>") or a comma/space
    separated list on one line.  Anything else between the headers is
    ignored prose.  A reply that names neither header is a missing
    declaration (the absent code above), not a parse fault.

Interface.  python -I engine/plugins/zeroth_decl_check.py --reply-file
    PATH [--expected-skills NAME,...] [--expected-cards PATH,...]
    [--skills-dir DIR] [--json OUT] [--selftest].  Exit codes: 0 the
    declaration passes (warnings may ride along), 1 refused (at least
    one violation), 2 usage fault.  The engine hook consumes the pure
    functions (parse_declaration + validate_declaration) directly; the
    CLI exists so a caller can enforce the same gate on any stored reply
    file without importing Python.

Dependencies.  Python 3 standard library only; zero network; read-only
  on the reply text and the skill files it measures.

Evidence.  --selftest runs V1..V8 on temp fixtures: the legal sample
  passes clean; each hard code fires on its exact negative vector; the
  legacy no-md5 format warns and passes; the unpinned-list checks stay
  skipped and named.

Determinism.  No clock, no counters, no floats: same inputs give the
  byte-identical verdict document.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile

SCHEMA = "zeroth-decl-check/1"

E_ZEROTH_DECL_ABSENT = "E-ZEROTH-DECL-ABSENT"
E_SKILL_PHANTOM = "E-SKILL-PHANTOM"
E_SKILL_MD5_MISMATCH = "E-SKILL-MD5-MISMATCH"
E_SKILL_NOT_EXPECTED = "E-SKILL-NOT-EXPECTED"
E_CARD_MISSING = "E-CARD-MISSING"
W_ZEROTH_DECL_LEGACY = "W-ZEROTH-DECL-LEGACY"
W_SKILLS_DIR_UNSET = "W-SKILLS-DIR-UNSET"
W_CARD_UNDECLARED = "W-CARD-UNDECLARED"

SECTION_SKILLS = "skillsLoaded"
SECTION_CARDS = "cardsRead"

# The two section headers: a line that starts with the header word and
# (optionally, after optional space) a colon.  Case-sensitive: the
# template stamps exactly these words and a fabricated declaration that
# cannot even spell the header is a missing declaration.
_SKILLS_HEADER_RE = re.compile(r"^skillsLoaded\s*:\s*$")
_CARDS_HEADER_RE = re.compile(r"^cardsRead\s*:\s*$")
# "- name: loaded [skill_md5=<hex>]" with a tolerated parenthesized md5.
_SKILL_LINE_RE = re.compile(
    r"^\s*-\s+([A-Za-z0-9][A-Za-z0-9._:-]*)\s*:\s*"
    r"(loaded|absent)\s*(.*)$")
_MD5_RE = re.compile(r"skill_md5=([0-9a-f]{32})")
_HEX32_RE = re.compile(r"^[0-9a-f]{32}$")
# "- path" lines and bare one-line lists under cardsRead.
_CARD_LINE_RE = re.compile(r"^\s*-\s+(\S.*?)\s*$")


class DeclUsageError(Exception):
    """A usage fault of this face (rc 2 family); never a chain verdict."""


def _split_sections(reply_text):
    """Split the reply into (skills_lines, cards_lines).  A header line
    opens its section; the next header or a blank-line-then-non-list
    line closes it.  Any line outside both sections is ignored prose."""
    skills = []
    cards = []
    current = None
    for raw_line in reply_text.splitlines():
        line = raw_line.rstrip()
        if _SKILLS_HEADER_RE.match(line):
            current = SECTION_SKILLS
            continue
        if _CARDS_HEADER_RE.match(line):
            current = SECTION_CARDS
            continue
        if current is None:
            continue
        if not line.strip():
            continue
        if current == SECTION_SKILLS:
            if _CARDS_HEADER_RE.match(line):
                current = SECTION_CARDS
                continue
            if _SKILL_LINE_RE.match(line) or line.lstrip().startswith("-"):
                skills.append(line)
            else:
                # a non-list prose line closes the section (the header
                # grammar is line-typed; prose after the list is not
                # silently swallowed into it)
                current = None
        else:
            if _SKILLS_HEADER_RE.match(line):
                current = SECTION_SKILLS
                continue
            if _CARD_LINE_RE.match(line) or line.lstrip().startswith("-"):
                cards.append(line)
            else:
                current = None
    return skills, cards


def parse_declaration(reply_text):
    """Parse the reply text -> declaration dict.  Pure text work; never
    touches the disk.  Keys: present / skills / cards / format_errors."""
    if not isinstance(reply_text, str):
        raise DeclUsageError("reply_text must be a string, got %s"
                             % type(reply_text).__name__)
    skills_lines, cards_lines = _split_sections(reply_text)
    skills = {}
    format_errors = []
    for line in skills_lines:
        match = _SKILL_LINE_RE.match(line)
        if match is None:
            format_errors.append("unparsable skillsLoaded line: %s"
                                 % line.strip()[:120])
            continue
        name, state, tail = match.group(1), match.group(2), match.group(3)
        md5 = None
        md5_match = _MD5_RE.search(tail)
        if md5_match is not None:
            md5 = md5_match.group(1)
        elif "skill_md5" in tail:
            # the field was attempted but is not a well-formed md5
            format_errors.append("skill_md5 on %r is not 32 lowercase "
                                 "hex chars" % name)
        skills[name] = {"loaded": state == "loaded", "skill_md5": md5}
    cards = []
    for line in cards_lines:
        stripped = line.strip()
        if stripped.startswith("-"):
            match = _CARD_LINE_RE.match(line)
            if match is None:
                format_errors.append("unparsable cardsRead line: %s"
                                     % stripped[:120])
                continue
            cards.append(match.group(1).strip())
        else:
            # a bare one-line list: comma or semicolon separated
            for part in re.split(r"[,;]", stripped):
                part = part.strip()
                if part:
                    cards.append(part)
    return {
        "present": bool(skills_lines) and bool(cards_lines),
        "skills": skills,
        "cards": cards,
        "format_errors": format_errors,
    }


def _md5_of_file(path):
    with open(path, "rb") as handle:
        return hashlib.md5(handle.read()).hexdigest()


SKILLS_DIR_ENV = "ROCWASH_SKILLS_DIR"


def resolve_skills_dir(explicit=None):
    """The skills-dir resolution chain: explicit pin, then the
    ROCWASH_SKILLS_DIR environment variable, then the running
    repository's own skills/ tree derived from this module's location
    (a repo-relative derivation, never a machine-pinned absolute path).
    Returns the first entry that is an existing directory, else None
    (the caller then sees the named W-SKILLS-DIR-UNSET limitation, never
    a guessed pass)."""
    candidates = []
    if isinstance(explicit, str) and explicit != "":
        candidates.append(explicit)
    env_dir = os.environ.get(SKILLS_DIR_ENV)
    if isinstance(env_dir, str) and env_dir != "":
        candidates.append(env_dir)
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))
    candidates.append(os.path.join(repo_root, "skills"))
    for candidate in candidates:
        if os.path.isdir(candidate):
            return candidate
    return None


def validate_declaration(parsed, expected_skills=None, skills_dir=None,
                         expected_cards=None):
    """Validate a parsed declaration against the caller-pinned facts.

    expected_skills / expected_cards may be None (unpinned - the check
    is skipped and named, never guessed).  skills_dir may be None (the
    disk checks are then unavailable and every skipped disk check lands
    a named warning).  Returns {"violations", "warnings", "checked"}.
    Violations and warnings are dicts {code, detail, evidence_path}.
    """
    violations = []
    warnings = []
    if expected_skills is not None and not isinstance(expected_skills,
                                                      (list, tuple)):
        raise DeclUsageError("expected_skills must be a list/tuple or None")
    if expected_cards is not None and not isinstance(expected_cards,
                                                     (list, tuple)):
        raise DeclUsageError("expected_cards must be a list/tuple or None")
    if skills_dir is not None and not os.path.isdir(skills_dir):
        raise DeclUsageError("skills_dir is not a directory: %s" % skills_dir)

    if not parsed["present"]:
        violations.append({
            "code": E_ZEROTH_DECL_ABSENT,
            "detail": "the reply carries no parsable %s section and/or no "
                      "parsable %s section; the declaration was not made"
                      % (SECTION_SKILLS, SECTION_CARDS),
            "evidence_path": None,
        })
        return {"violations": violations, "warnings": warnings,
                "checked": {"skills": 0, "cards": 0}}
    for err in parsed["format_errors"]:
        warnings.append({
            "code": W_ZEROTH_DECL_LEGACY,
            "detail": "format-incomplete declaration line: %s" % err,
            "evidence_path": None,
        })

    checked_skills = 0
    for name in sorted(parsed["skills"]):
        checked_skills += 1
        entry = parsed["skills"][name]
        if expected_skills is not None and name not in expected_skills:
            violations.append({
                "code": E_SKILL_NOT_EXPECTED,
                "detail": "declared skill %r is not in the caller-pinned "
                          "expected_skills list %s"
                          % (name, sorted(expected_skills)),
                "evidence_path": None,
            })
            continue
        if not entry["loaded"]:
            continue
        skill_file = None
        if skills_dir is not None:
            skill_file = os.path.join(skills_dir, name, "SKILL.md")
            if not os.path.isfile(skill_file):
                violations.append({
                    "code": E_SKILL_PHANTOM,
                    "detail": "skill %r is declared loaded but %s does not "
                              "exist on disk" % (name, skill_file),
                    "evidence_path": skill_file,
                })
                continue
        if entry["skill_md5"] is not None:
            if skill_file is None:
                warnings.append({
                    "code": W_SKILLS_DIR_UNSET,
                    "detail": "skill %r declares skill_md5 but no skills "
                              "dir was resolvable; the md5 was not checked "
                              "against the disk (named limitation, not a "
                              "pass)" % name,
                    "evidence_path": None,
                })
            else:
                disk_md5 = _md5_of_file(skill_file)
                if disk_md5 != entry["skill_md5"]:
                    violations.append({
                        "code": E_SKILL_MD5_MISMATCH,
                        "detail": "skill %r declares skill_md5=%s but the "
                                  "disk-measured md5 of %s is %s"
                                  % (name, entry["skill_md5"], skill_file,
                                     disk_md5),
                        "evidence_path": skill_file,
                    })
        else:
            warnings.append({
                "code": W_ZEROTH_DECL_LEGACY,
                "detail": "skill %r is declared loaded without a skill_md5 "
                          "field (the legacy reply format; format-"
                          "incomplete, a warning, never a hard refusal)"
                          % name,
                "evidence_path": None,
            })

    checked_cards = 0
    declared_cards = parsed["cards"]
    if expected_cards is not None:
        for want in expected_cards:
            checked_cards += 1
            want_norm = want.replace("\\", "/")
            covered = any(
                want_norm in card.replace("\\", "/")
                or card.replace("\\", "/").endswith(want_norm.split("/")[-1])
                for card in declared_cards)
            if not covered:
                violations.append({
                    "code": E_CARD_MISSING,
                    "detail": "expected card %r is not covered by any "
                              "declared cardsRead path %s"
                              % (want, declared_cards),
                    "evidence_path": None,
                })
        for card in declared_cards:
            if not any(want in card or card.endswith(want)
                       for want in expected_cards):
                warnings.append({
                    "code": W_CARD_UNDECLARED,
                    "detail": "declared card path %r is outside the "
                              "caller-pinned expected_cards list" % card,
                    "evidence_path": None,
                })
    return {"violations": violations, "warnings": warnings,
            "checked": {"skills": checked_skills, "cards": checked_cards}}


def enforce_reply(reply_text, expected_skills=None, skills_dir=None,
                  expected_cards=None):
    """One enforcement pass: parse + validate -> the verdict document."""
    parsed = parse_declaration(reply_text)
    verdict = validate_declaration(parsed, expected_skills=expected_skills,
                                   skills_dir=skills_dir,
                                   expected_cards=expected_cards)
    document = {
        "schema": SCHEMA,
        "verdict": "refused" if verdict["violations"] else "pass",
        "parsed": {
            "present": parsed["present"],
            "skills": parsed["skills"],
            "cards": parsed["cards"],
            "format_errors": parsed["format_errors"],
        },
        "violations": verdict["violations"],
        "warnings": verdict["warnings"],
        "checked": verdict["checked"],
    }
    return document


# ---- CLI ----

def _csv_list(text):
    if text is None:
        return None
    parts = [p.strip() for p in re.split(r"[,;]", text) if p.strip()]
    if not parts:
        raise DeclUsageError("--expected-skills/--expected-cards given but "
                             "empty after splitting on commas")
    return parts


def run_cli(args):
    document = enforce_reply(args.reply_text, expected_skills=args.expected,
                             skills_dir=args.skills_dir,
                             expected_cards=args.cards)
    text = json.dumps(document, ensure_ascii=True, sort_keys=True, indent=1)
    print(text)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8", newline="\n") as h:
            h.write(text + "\n")
    return 1 if document["verdict"] == "refused" else 0


# ---- selftest (temp fixtures; zero repo writes) ----

def _w(root, rel, text):
    path = os.path.join(root, rel)
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def _md5(text):
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def _skill_fixture(root, name, body):
    _w(root, os.path.join(name, "SKILL.md"), body)


def _legal_reply(md5_one, md5_two):
    return (
        "zeroth step: skills loaded + cards read\n"
        "skillsLoaded:\n"
        "- skill-one: loaded skill_md5=%s\n"
        "- skill-two: loaded skill_md5=%s\n"
        "- skill-three: absent\n"
        "cardsRead:\n"
        "- D:/fixture/cards/card-one.md\n"
        "- D:/fixture/cards/card-two.md\n"
        "standards: criteria adopted from both skills; cards read in full\n"
        % (md5_one, md5_two))


def _report(tag, desc, ok, want, got_lines):
    status = "PASS" if ok else "FAIL"
    print("%s %s %s (want %s)" % (status, tag, desc, want))
    if not ok:
        for line in got_lines:
            print("     got: %s" % line)
    return ok


def _codes(document, kind="violations"):
    return [row["code"] for row in document[kind]]


def selftest():
    """V1..V8 over temp fixtures; rc 0 iff every vector holds."""
    results = []
    base = tempfile.mkdtemp(prefix="zeroth-decl-selftest-")
    try:
        skills_dir = os.path.join(base, "skills")
        body_one = "skill one canon bytes\n"
        body_two = "skill two canon bytes\n"
        _skill_fixture(skills_dir, "skill-one", body_one)
        _skill_fixture(skills_dir, "skill-two", body_two)
        md5_one = _md5(body_one)
        md5_two = _md5(body_two)
        expected = ("skill-one", "skill-two", "skill-three")
        expected_cards = ("D:/fixture/cards/card-one.md",
                          "D:/fixture/cards/card-two.md")

        # V1 the legal sample: declared skills all expected, md5s match
        # the disk, every expected card covered -> pass, zero hard.
        doc = enforce_reply(_legal_reply(md5_one, md5_two),
                            expected_skills=list(expected),
                            skills_dir=skills_dir,
                            expected_cards=list(expected_cards))
        ok = (doc["verdict"] == "pass" and not doc["violations"]
              and not doc["warnings"] and doc["checked"]["skills"] == 3
              and doc["checked"]["cards"] == 2)
        results.append(_report("V1", "legal sample passes clean", ok,
                               "pass, 0 violations, 0 warnings",
                               [_codes(doc), _codes(doc, "warnings")]))

        # V2 no skillsLoaded section at all -> E-ZEROTH-DECL-ABSENT.
        doc = enforce_reply("cardsRead:\n- D:/x.md\n")
        ok = doc["verdict"] == "refused" and _codes(doc) == [
            E_ZEROTH_DECL_ABSENT]
        results.append(_report("V2", "skillsLoaded section missing", ok,
                               "refused " + E_ZEROTH_DECL_ABSENT,
                               [_codes(doc)]))

        # V3 no cardsRead section at all -> E-ZEROTH-DECL-ABSENT.
        doc = enforce_reply("skillsLoaded:\n- skill-one: loaded\n")
        ok = doc["verdict"] == "refused" and _codes(doc) == [
            E_ZEROTH_DECL_ABSENT]
        results.append(_report("V3", "cardsRead section missing", ok,
                               "refused " + E_ZEROTH_DECL_ABSENT,
                               [_codes(doc)]))

        # V4 a loaded skill with no SKILL.md on disk -> E-SKILL-PHANTOM.
        reply = _legal_reply(md5_one, md5_two).replace(
            "- skill-three: absent",
            "- skill-ghost: loaded skill_md5=%s" % ("0" * 32))
        doc = enforce_reply(reply, expected_skills=None,
                            skills_dir=skills_dir, expected_cards=None)
        ok = doc["verdict"] == "refused" and _codes(doc) == [E_SKILL_PHANTOM]
        results.append(_report("V4", "phantom loaded skill", ok,
                               "refused " + E_SKILL_PHANTOM, [_codes(doc)]))

        # V5 a declared md5 that differs from the disk -> mismatch.
        reply = _legal_reply(("f" * 32), md5_two)
        doc = enforce_reply(reply, expected_skills=None,
                            skills_dir=skills_dir, expected_cards=None)
        ok = doc["verdict"] == "refused" and _codes(doc) == [
            E_SKILL_MD5_MISMATCH]
        results.append(_report("V5", "declared md5 mismatches the disk", ok,
                               "refused " + E_SKILL_MD5_MISMATCH,
                               [_codes(doc)]))

        # V6 the legacy format (loaded, no md5) -> warning only, pass.
        reply = _legal_reply(md5_one, md5_two).replace(
            " skill_md5=%s" % md5_two, "")
        doc = enforce_reply(reply, expected_skills=None,
                            skills_dir=skills_dir, expected_cards=None)
        ok = (doc["verdict"] == "pass" and not doc["violations"]
              and _codes(doc, "warnings") == [W_ZEROTH_DECL_LEGACY])
        results.append(_report("V6", "legacy no-md5 format warns", ok,
                               "pass + " + W_ZEROTH_DECL_LEGACY,
                               [_codes(doc), _codes(doc, "warnings")]))

        # V7 a declared skill outside the pinned expected list -> hard.
        reply = _legal_reply(md5_one, md5_two).replace(
            "- skill-three: absent", "- skill-rogue: loaded")
        doc = enforce_reply(reply, expected_skills=list(expected),
                            skills_dir=skills_dir, expected_cards=None)
        ok = doc["verdict"] == "refused" and _codes(doc) == [
            E_SKILL_NOT_EXPECTED]
        results.append(_report("V7", "skill outside the expected list", ok,
                               "refused " + E_SKILL_NOT_EXPECTED,
                               [_codes(doc)]))

        # V8 a pinned expected card not read -> hard; an extra read card
        # outside the list -> advisory warning only.
        reply = _legal_reply(md5_one, md5_two).replace(
            "- D:/fixture/cards/card-two.md",
            "- D:/fixture/cards/card-foreign.md")
        doc = enforce_reply(reply, expected_skills=None,
                            skills_dir=skills_dir,
                            expected_cards=list(expected_cards))
        ok = (doc["verdict"] == "refused"
              and _codes(doc) == [E_CARD_MISSING]
              and _codes(doc, "warnings") == [W_CARD_UNDECLARED])
        results.append(_report("V8", "expected card missing + extra card "
                               "warns", ok,
                               "refused " + E_CARD_MISSING + " + "
                               + W_CARD_UNDECLARED,
                               [_codes(doc), _codes(doc, "warnings")]))

        # V9 the resolution chain (the RW-GOVGATES-20261225 default-on
        # md5 reconciliation): an env-pinned dir wins over the repo
        # derivation; a bogus explicit pin falls through to the env
        # dir; a declared md5 mismatch is a hard refusal through the
        # resolved dir even when the caller passed no directory.
        old_env = os.environ.pop(SKILLS_DIR_ENV, None)
        try:
            os.environ[SKILLS_DIR_ENV] = skills_dir
            got = resolve_skills_dir(None)
            got_bogus = resolve_skills_dir(os.path.join(base, "no-such"))
            reply = _legal_reply(("0" * 32), md5_two)
            doc = enforce_reply(reply, expected_skills=None,
                                skills_dir=resolve_skills_dir(None),
                                expected_cards=None)
        finally:
            if old_env is not None:
                os.environ[SKILLS_DIR_ENV] = old_env
            else:
                os.environ.pop(SKILLS_DIR_ENV, None)
        ok = (got == skills_dir
              and got_bogus == skills_dir
              and doc["verdict"] == "refused"
              and _codes(doc) == [E_SKILL_MD5_MISMATCH]
              and not doc["warnings"])
        results.append(_report("V9", "skills-dir chain resolves (env "
                               "over repo derivation) and the md5 "
                               "reconciliation stays hard through it", ok,
                               "env dir picked; bogus pin falls through; "
                               "refused " + E_SKILL_MD5_MISMATCH
                               + " with zero warnings",
                               [str(got), str(got_bogus), _codes(doc),
                                _codes(doc, "warnings")]))

        # V10 the repo derivation tail of the chain: with no explicit
        # pin and no env var the running repository's own skills/ tree
        # resolves (this module lives in engine/plugins -> repo/skills).
        old_env = os.environ.pop(SKILLS_DIR_ENV, None)
        try:
            got_repo = resolve_skills_dir(None)
        finally:
            if old_env is not None:
                os.environ[SKILLS_DIR_ENV] = old_env
            else:
                os.environ.pop(SKILLS_DIR_ENV, None)
        ok = (got_repo is not None
              and os.path.isdir(got_repo)
              and os.path.basename(got_repo) == "skills"
              and os.path.isfile(os.path.join(got_repo, "cw-ci-sop",
                                              "SKILL.md")))
        results.append(_report("V10", "repo-derived skills dir is the "
                               "chain's tail (repo-relative, never a "
                               "machine-pinned path)", ok,
                               "an existing directory under the running "
                               "repository",
                               [str(got_repo)]))
    finally:
        import shutil
        shutil.rmtree(base, ignore_errors=True)
    fails = sum(1 for ok in results if not ok)
    print("ZEROTH-DECL-CHECK-SELFTEST %s (%d vectors, %d FAIL)"
          % ("PASS" if fails == 0 else "FAIL", len(results), fails))
    return 0 if fails == 0 else 1


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="zeroth-step declaration validator (the D-7 fix)")
    parser.add_argument("--reply-file", dest="reply_file", default=None,
                        help="the seat reply text file to validate")
    parser.add_argument("--expected-skills", dest="expected",
                        default=None,
                        help="comma/semicolon-separated expected skill "
                             "names (default: unpinned)")
    parser.add_argument("--expected-cards", dest="cards", default=None,
                        help="comma/semicolon-separated expected card "
                             "paths (default: unpinned)")
    parser.add_argument("--skills-dir", dest="skills_dir", default=None,
                        help="the skills directory holding "
                             "<name>/SKILL.md faces")
    parser.add_argument("--json", dest="json_out", default=None,
                        help="write the verdict document to this "
                             "caller-owned path")
    parser.add_argument("--selftest", action="store_true",
                        help="run the embedded V1-V8 vectors against temp "
                             "fixtures")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.reply_file is None:
        sys.stderr.write("FAULT zeroth-decl-check: --reply-file is "
                         "required (or use --selftest)\n")
        return 2
    # the md5 reconciliation is default-on: an unset --skills-dir falls
    # through the resolution chain (env, then the repository's own
    # skills/ tree) instead of degrading to the unchecked warning path
    args.skills_dir = resolve_skills_dir(args.skills_dir)
    try:
        with open(args.reply_file, "r", encoding="utf-8",
                  errors="replace") as handle:
            args.reply_text = handle.read()
    except OSError as exc:
        sys.stderr.write("FAULT zeroth-decl-check: reply file unreadable: "
                         "%s\n" % exc)
        return 2
    try:
        args.expected = _csv_list(args.expected)
        args.cards = _csv_list(args.cards)
        return run_cli(args)
    except DeclUsageError as exc:
        sys.stderr.write("FAULT zeroth-decl-check: %s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
