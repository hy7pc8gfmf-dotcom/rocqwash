#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""solve_check.py - the SOLVE entry-gate checker and draft-card minter
(check-only plus one caller-named card-draft write).

Purpose.  One mechanical pre-triage pass over a SOLVE report (the
  "solution-first" board comment exported as markdown, format draft
  v1 20261130) before the coordinator spends a human
  triage minute on it.  Five checks, in the draft's order:
  C1 seven-field completeness (the SOLVE title line plus the six body
     labels 症状/证据/根因/修复/验证/蒸馏; every missing field is listed
     item by item, never summarized away);
  C2 evidence-section command word-faces (the draft's reproducible
     command forms: `python -I` / `git ` / `curl ` plus the small closed
     set below; zero hits is a red row);
  C3 distillation face names against the live roster (the AST of
     TOOL_SPECS in tools/mcp_server.py under --repo; an unknown face is
     a red row naming it - fabricating a face name is forbidden; the
     declared cap is 0-3 faces, more is a red row);
  C4 fix-section physical-evidence check, any one leg suffices: a
     commit sha verified by local `git cat-file -e <sha>^{commit}` in
     --repo, a file-list token existing on disk under --repo, or a
     GitHub PR URL reachability probe (the only network leg; it rides
     the CLI-only --pr-net flag AND the standing ROCQWASH_MCP_ALLOW_NET
     gate, default deny - without both, the leg lands its honest
     degraded row and the registered MCP face stays zero-network);
     the literal 仅配方 ("recipe only") form skips the check with the
     honest degradation annotation, never a silent pass;
  C5 fuzzy duplicate title against the existing ENG cards and the
     promote-inbox candidates under --repo (frontmatter titleZh /
     titleEn, normalized token Jaccard plus containment); a hit is a
     reminder row, never a rejection.

Interface.  python3 -I tools/solve_check.py --report PATH [--repo DIR]
  [--emit-card DIR] [--json OUT] [--pr-net] | --selftest.  The report
  (schema rocqwash-solve-check/1, sort_keys) prints to stdout, optionally
  mirrored to the caller-owned --json path.  --emit-card drafts an
  ENG-<slug>.md skeleton (frontmatter with every contract field filled,
  the five body sections prefilled verbatim, status: pending-review)
  into the caller-named directory - the promote-inbox landing is the
  coordinator's argument, this tool never writes into the canon
  experience/ set.  Nothing else is ever written.

Dependencies.  Python 3 stdlib only.  Zero network by default: the only
  subprocess is the local `git cat-file` read for the C4 commit leg and
  the only request is the C4 PR leg behind --pr-net plus
  ROCQWASH_MCP_ALLOW_NET=1 (default deny).

Exit-codes.  0 = report valid (GREEN, or GREEN-WITH-REMINDERS when C5
  hit; honest degraded rows ride inside); 1 = the report is invalid
  (any red row); 9 = a path or the roster source is missing (--report
  file, --repo root, tools/mcp_server.py under it, the --emit-card
  directory) - fail-loud, never a guessed empty roster.

Evidence.  --selftest V1..V5 over throwaway temp fixtures (the complete
  green form with the card-draft fields assertion and the recipe-only
  degraded face, the missing-fields form, the illegal-face-name form,
  the physical-evidence-missing form, the duplicate-reminder form);
  every vector asserts a first-hand return code or report field; a
  git-less host asserts the honest degraded cat-file face instead of
  the verified one, never a skip.
"""

import argparse
import ast
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date

SCHEMA = "rocqwash-solve-check/1"

# The seven fields of the SOLVE contract (format draft v1): the title
# line plus six body labels.  Labels are matched with a full-width or
# half-width colon; values run to the next label line.
TITLE_RX = re.compile(r"^\s*SOLVE\s*[:：]\s?(.*)$")
LABEL_RX = re.compile(
    r"^\s*(\u75c7\u72b6|\u8bc1\u636e|\u6839\u56e0|\u4fee\u590d"
    r"|\u9a8c\u8bc1|\u84b8\u998f)\s*[:：]\s?(.*)$")
# roman key -> the source label, one table so every report names both
FIELD_LABELS = (
    ("symptom", "\u75c7\u72b6"),
    ("evidence", "\u8bc1\u636e"),
    ("root", "\u6839\u56e0"),
    ("fix", "\u4fee\u590d"),
    ("verify", "\u9a8c\u8bc1"),
    ("distill", "\u84b8\u998f"),
)
LABEL_KEY = {label: key for key, label in FIELD_LABELS}
SEVEN = ("title",) + tuple(key for key, _ in FIELD_LABELS)

# C2: the closed command word-face set (the draft names the first
# three; the rest are the same command-form shape, frozen here).
EVIDENCE_WORD_FACES = (
    "python -I", "python3 -I", "git ", "curl ", "ls ", "grep ", "cat ",
    "cd ", "diff ", "make ", "pytest", "wc -l", "md5sum",
)

# C3: face:<name> tokens in the distillation section; the draft cap.
FACE_RX = re.compile(r"face:([a-z0-9_]+)")
FACE_CAP = 3

# C4 shapes.
COMMIT_RX = re.compile(r"\b[0-9a-f]{7,40}\b")
PR_URL_RX = re.compile(
    r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/"
    r"([A-Za-z0-9_.-]+)/(?:pull/(\d+))")
PR_NUM_RX = re.compile(r"\bPR[\s#:]*([0-9]{1,7})\b")
PATH_TOKEN_RX = re.compile(
    r"[A-Za-z0-9_./\\-]+\.(?:py|md|sh|json|ml|mli|v|thy|txt|yml"
    r"|yaml|toml|cfg|ps1|cmd)\b")
# trailing punctuation that glues onto a path token in CJK prose
_PATH_TAIL = ".,;:)\u3001\u3002\uff09\u300b\u300d\uff1b\uff1a'\"+"
RECIPE_TOKEN = "\u4ec5\u914d\u65b9"  # the draft's literal 仅配方 form
RECIPE_TOKEN_EN = "recipe only"

NET_GATE_ENV = "ROCQWASH_MCP_ALLOW_NET"
GIT_TIMEOUT_S = 15
PR_TIMEOUT_S = 10

# C5: reminder thresholds (a reminder is advice, never a rejection).
DUP_JACCARD = 0.5


class MissingPath(Exception):
    """A required path or roster source is missing (exit 9)."""


# ---- report parsing ----

def parse_fields(text):
    """SOLVE markdown -> {key: value}.  The title line and the six
    labeled sections; continuation lines ride the last seen label."""
    fields = {}
    current = None
    buf = []
    for raw in text.splitlines():
        tm = TITLE_RX.match(raw)
        lm = LABEL_RX.match(raw)
        if tm:
            if current is not None:
                fields[current] = "\n".join(buf).strip()
            current = "title"
            buf = [tm.group(1)]
            continue
        if lm and lm.group(1) in LABEL_KEY:
            if current is not None:
                fields[current] = "\n".join(buf).strip()
            current = LABEL_KEY[lm.group(1)]
            buf = [lm.group(2)]
            continue
        if current is not None:
            buf.append(raw)
    if current is not None:
        fields[current] = "\n".join(buf).strip()
    return fields


def _norm_tokens(title):
    """Title -> the comparison token set: ascii words lowercased plus
    each CJK character as its own token."""
    low = title.lower()
    ascii_tok = re.findall(r"[a-z0-9_]+", low)
    cjk_tok = re.findall(r"[\u4e00-\u9fff]", low)
    return set(ascii_tok) | set(cjk_tok)


def _similarity(a_tokens, b_norm):
    """Token Jaccard, plus the containment shortcut: one title holding
    the other's space-stripped form is a full match."""
    a_set = a_tokens
    b_set = _norm_tokens(b_norm)
    if not a_set or not b_set:
        return 0.0
    union = len(a_set | b_set)
    inter = len(a_set & b_set)
    jac = inter / float(union) if union else 0.0
    if jac >= DUP_JACCARD:
        return jac
    a_join = "".join(sorted(a_set))
    b_join = "".join(sorted(b_set))
    short, long_ = (a_join, b_join) if len(a_join) <= len(b_join) \
        else (b_join, a_join)
    if len(short) >= 8 and short in long_:
        return 1.0
    return jac


def _card_titles(repo):
    """(path, id, [titles]) for every markdown card under
    experience/ and experience/promote-inbox/ with a parseable
    frontmatter title; files without frontmatter contribute nothing."""
    out = []
    for sub in ("experience", os.path.join("experience",
                                           "promote-inbox")):
        root = os.path.join(repo, sub)
        if not os.path.isdir(root):
            continue
        for name in sorted(os.listdir(root)):
            if not name.endswith(".md"):
                continue
            path = os.path.join(root, name)
            if not os.path.isfile(path):
                continue
            try:
                with io.open(path, "r", encoding="utf-8",
                             errors="replace") as fh:
                    head = fh.read(4000)
            except OSError:
                continue
            m = re.match(r"^---\s*\n(.*?)\n---", head, re.S)
            if not m:
                continue
            fm = m.group(1)
            mid = re.search(r"^id:\s*(\S+)", fm, re.M)
            titles = []
            for key in ("titleZh", "titleEn"):
                mm = re.search(
                    r"^%s:\s*>-\s*\n((?:[ \t]+.*\n?)+)" % key, fm, re.M)
                if mm:
                    titles.append(
                        " ".join(ln.strip()
                                 for ln in mm.group(1).splitlines()))
                else:
                    m2 = re.search(r"^%s:\s*(.+)$" % key, fm, re.M)
                    if m2:
                        titles.append(m2.group(1).strip())
            if titles:
                out.append((path, mid.group(1) if mid else name,
                            titles))
    return out


# ---- roster (the live MCP names; the AST of TOOL_SPECS) ----

def load_roster(repo):
    """The live roster names from the AST of TOOL_SPECS in
    tools/mcp_server.py under repo.  A missing source is exit 9 -
    never a guessed empty roster."""
    mcp_rel = os.path.join("tools", "mcp_server.py")
    mcp_path = os.path.join(repo, mcp_rel)
    if not os.path.isfile(mcp_path):
        raise MissingPath("missing roster source: %s" % mcp_rel)
    with io.open(mcp_path, "r", encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    names = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "TOOL_SPECS"
                for t in node.targets):
            for elt in node.value.elts:
                if not isinstance(elt, ast.Dict) or not elt.keys:
                    continue
                for key, val in zip(elt.keys, elt.values):
                    if getattr(key, "value", None) == "name" \
                            and isinstance(getattr(val, "value", None),
                                           str):
                        names.append(val.value)
                        break
    if not names:
        raise MissingPath("no TOOL_SPECS names parsed from %s" % mcp_rel)
    return names


# ---- C4 legs ----

def _git_cat_file(repo, sha):
    """True when the local git answers cat-file -e for the sha as a
    commit; None when git itself is unresolvable (the honest
    unavailable face, distinct from a failed verification)."""
    try:
        proc = subprocess.run(
            ["git", "-C", repo, "cat-file", "-e", sha + "^{commit}"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=GIT_TIMEOUT_S)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return proc.returncode == 0


def _pr_reachable(owner, name, number):
    """True when the GitHub API answers the pulls endpoint; raises
    OSError-shaped failures to the caller (the leg runs only under
    the explicit CLI flag plus the net gate)."""
    url = "https://api.github.com/repos/%s/%s/pulls/%s" % (
        owner, name, number)
    req = urllib.request.Request(url, headers={"User-Agent":
                                               "rocqwash-solve-check"})
    with urllib.request.urlopen(req, timeout=PR_TIMEOUT_S) as resp:
        return resp.status == 200


def _strip_path_tail(token):
    return token.rstrip(_PATH_TAIL)


def check_physical(fix_text, repo, pr_net):
    """The C4 leg walk -> (status, details, facts).  status: ok (some
    leg verified) / red (forms present, all failed) / degraded (the
    recipe-only form or a withheld leg; loud, never silent)."""
    facts = {"shas_checked": 0, "shas_verified": [],
             "paths_checked": 0, "paths_verified": [],
             "pr": {"url_form": None, "bare_numbers": [],
                    "status": "not-present"},
             "recipe_only": False}
    details = []
    has_recipe = RECIPE_TOKEN in fix_text or RECIPE_TOKEN_EN in fix_text
    shas = []
    seen = set()
    for m in COMMIT_RX.finditer(fix_text):
        tok = m.group(0)
        if tok not in seen:
            seen.add(tok)
            shas.append(tok)
    shas = shas[:8]
    pr_urls = list(PR_URL_RX.finditer(fix_text))
    bare_prs = [m.group(1) for m in PR_NUM_RX.finditer(fix_text)]
    bare_prs += [m.group(1) for m in
                 re.finditer(r"(?<![\w/&])#([0-9]{1,7})\b", fix_text)]
    bare_prs = sorted(set(bare_prs)
                      - {m.group(3) for m in pr_urls})[:4]
    path_toks = []
    seenp = set()
    for m in PATH_TOKEN_RX.finditer(fix_text):
        tok = _strip_path_tail(m.group(0))
        if tok not in seenp:
            seenp.add(tok)
            path_toks.append(tok)
    path_toks = path_toks[:8]

    has_form = bool(shas or pr_urls or bare_prs or path_toks)
    if has_recipe and not has_form:
        facts["recipe_only"] = True
        details.append(
            "degraded: the fix section declares the recipe-only form "
            "(%s); the physical check is skipped honestly - the card "
            "stays pending-review until a landed artifact exists"
            % RECIPE_TOKEN)
        return "degraded", details, facts

    verified = False
    definite_red = False
    inconclusive = False
    # leg 1: commit shas via the local git cat-file
    for sha in shas:
        facts["shas_checked"] += 1
        verdict = _git_cat_file(repo, sha)
        if verdict is None:
            inconclusive = True
            details.append(
                "degraded: git is unresolvable on this host; the sha "
                "%s could not be cat-file checked (the honest "
                "unavailable face, never a silent pass)" % sha)
        elif verdict:
            facts["shas_verified"].append(sha)
            verified = True
            details.append(
                "ok: commit %s verified in --repo by git cat-file"
                % sha)
        else:
            definite_red = True
            details.append(
                "red: commit %s is not an object of --repo "
                "(cat-file -e failed); the claimed fix artifact is "
                "missing" % sha)
    # leg 2: PR URL reachability (CLI --pr-net plus the net gate only)
    for m in pr_urls[:2]:
        owner, name, number = m.group(1), m.group(2), m.group(3)
        facts["pr"]["url_form"] = m.group(0)
        gate = os.environ.get(NET_GATE_ENV) == "1"
        if not pr_net or not gate:
            facts["pr"]["status"] = "withheld"
            inconclusive = True
            details.append(
                "degraded: the PR %s reachability probe is withheld "
                "(zero-network default; the leg rides the CLI-only "
                "--pr-net flag under %s=1) - the reference is "
                "recorded, not reachable-checked" % (m.group(0),
                                                     NET_GATE_ENV))
            continue
        try:
            ok = _pr_reachable(owner, name, number)
        except Exception as exc:  # urllib errors, timeouts, HTTP errors
            facts["pr"]["status"] = "unreachable"
            definite_red = True
            details.append(
                "red: the PR api probe for %s failed (%s); the "
                "claimed artifact is not reachable" % (m.group(0), exc))
            continue
        if ok:
            facts["pr"]["status"] = "verified"
            verified = True
            details.append(
                "ok: PR %s reachable through the GitHub api"
                % m.group(0))
    # leg 2b: bare PR numbers without a URL (endpoint not derivable)
    if bare_prs and facts["pr"]["status"] == "not-present":
        facts["pr"]["bare_numbers"] = bare_prs
        facts["pr"]["status"] = "not-derivable"
        inconclusive = True
        details.append(
            "degraded: bare PR number(s) %s without a repository URL; "
            "the api endpoint is not derivable from the report"
            % ", ".join(bare_prs))
    # leg 3: file-list tokens on disk under --repo
    for tok in path_toks:
        facts["paths_checked"] += 1
        cand = tok if os.path.isabs(tok) else os.path.join(repo, tok)
        cand = cand.replace("/", os.sep)
        if os.path.isfile(cand):
            facts["paths_verified"].append(tok)
            verified = True
            details.append("ok: file %s exists on disk under --repo"
                           % tok)
        else:
            definite_red = True
            details.append(
                "red: file %s does not exist under --repo; the "
                "claimed artifact is missing" % tok)

    if verified:
        return "ok", details, facts
    if definite_red:
        return "red", details, facts
    if inconclusive:
        return "degraded", details, facts
    details.append(
        "red: the fix section carries no recognizable physical-evidence "
        "form (commit sha / PR reference / file path / the recipe-only "
        "form); the SOLVE contract requires a landed artifact or the "
        "honest recipe-only declaration")
    return "red", details, facts


# ---- card drafting ----

def _slug_for(title):
    words = re.findall(r"[a-z0-9]+", title.lower())
    words = [w for w in words if w not in ("the", "a", "an", "of")]
    if len(words) >= 2:
        slug = "-".join(words[:6])[:48]
    else:
        digest = hashlib.md5(title.encode("utf-8")).hexdigest()[:8]
        slug = "solve-%s" % digest
    return slug


def _card_path(directory, slug):
    base = "ENG-%s.md" % slug
    path = os.path.join(directory, base)
    n = 2
    while os.path.exists(path) and n < 100:
        path = os.path.join(directory, "ENG-%s-%d.md" % (slug, n))
        n += 1
    return path, os.path.basename(path)


def draft_card(directory, report_path, fields, faces, note_lines):
    """Write the ENG-<slug>.md skeleton into directory; returns the
    emitted path.  The skeleton keeps the source wording verbatim in
    the five prefilled sections; the reviewer distills the Chinese
    canon surface and fills the EN mirror (the inbox contract)."""
    if not os.path.isdir(directory):
        raise MissingPath("missing --emit-card directory: %s"
                          % directory)
    title = fields.get("title", "")
    slug = _slug_for(title)
    path, fname = _card_path(directory, slug)
    tags = ["face:%s" % f for f in faces] + ["solve"]
    today = date.today().isoformat()
    def _sec(label, key):
        return "**%s**\n\n%s\n" % (label, fields.get(key, "").strip())
    body_cn = "\n".join([
        _sec("\u75c7\u72b6", "symptom"),
        _sec("\u8bc1\u636e", "evidence"),
        _sec("\u6839\u56e0", "root"),
        _sec("\u4fee\u590d", "fix"),
        _sec("\u9a8c\u8bc1", "verify"),
    ])
    text = (
        "---\n"
        "id: %s\n"
        "titleZh: >-\n  %s\n"
        "titleEn: >-\n  %s\n"
        "tags: [%s]\n"
        "type: tool-lesson\n"
        "related-skill: null\n"
        "provenance:\n"
        "  - solve_check face draft from the SOLVE report %s\n"
        "updated: %s\n"
        "status: pending-review\n"
        "---\n"
        "\n"
        "## \u4e2d\u6587\u6b63\u672c\n"
        "\n"
        "solve_check \u8d77\u8349\u5361\u00b7\u5f85\u4eba\u5ba1\u3002"
        "\u4ee5\u4e0b\u4e94\u6bb5\u7167\u5f55 SOLVE \u697c\u539f\u6587"
        "\uff0c\u4eba\u5ba1\u540e\u84b8\u998f\u4e3a "
        "\u662f\u4ec0\u4e48/\u4e3a\u4ec0\u4e48/\u600e\u4e48\u7528 "
        "\u4e09\u6bb5\u3002\n"
        "\n%s\n"
        "## EN mirror\n"
        "\n"
        "### What\n\n"
        "(placeholder; the reviewer distills the Chinese canon "
        "surface into plain engineering English)\n\n"
        "%s\n\n"
        "### Why\n\n%s\n\n"
        "### How to apply\n\n%s\n"
        "%s"
        % (
            "ENG-%s" % slug,
            title,
            title,
            ", ".join(tags),
            report_path,
            today,
            body_cn,
            fields.get("symptom", "").strip(),
            fields.get("root", "").strip(),
            fields.get("fix", "").strip(),
            "".join("> " + ln + "\n" for ln in note_lines),
        )
    )
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path


# ---- the five checks over one report ----

def run_check(report_path, repo, emit_dir=None, pr_net=False):
    """The full five-check pass -> the rocqwash-solve-check/1 report
    dict (pure read plus the optional card write; no printing)."""
    if not os.path.isfile(report_path):
        raise MissingPath("missing --report file: %s" % report_path)
    repo = os.path.abspath(repo)
    if not os.path.isdir(repo):
        raise MissingPath("missing --repo root: %s" % repo)
    roster = load_roster(repo)
    if emit_dir is not None and not os.path.isdir(emit_dir):
        raise MissingPath("missing --emit-card directory: %s" % emit_dir)

    with io.open(report_path, "r", encoding="utf-8",
                 errors="replace") as fh:
        text = fh.read()
    fields = parse_fields(text)

    red = []
    reminders = []
    degraded = []
    checks = []

    # C1 seven-field completeness
    missing = [key for key in SEVEN
               if not fields.get(key)]
    c1_details = []
    for key in missing:
        label = dict(FIELD_LABELS).get(key, "SOLVE title")
        c1_details.append("missing field: %s (%s)"
                          % (key, label if key != "title"
                             else "the SOLVE: title line"))
    if missing:
        red.append("C1 seven-fields: %d field(s) missing - %s"
                   % (len(missing), "; ".join(c1_details)))
        checks.append({"id": "C1", "name": "seven-fields",
                       "status": "red", "details": c1_details})
    else:
        checks.append({"id": "C1", "name": "seven-fields",
                       "status": "ok",
                       "details": ["all seven fields present"]})

    # C2 evidence command word-faces
    evidence = fields.get("evidence", "")
    hits = [w for w in EVIDENCE_WORD_FACES if w in evidence]
    if hits:
        checks.append({"id": "C2", "name": "evidence-command-face",
                       "status": "ok",
                       "details": ["word-faces: " + ", ".join(hits)]})
    else:
        row = ("C2 evidence-command-face: no reproducible command "
               "word-face in the evidence section (checked: %s)"
               % ", ".join(repr(w) for w in EVIDENCE_WORD_FACES))
        red.append(row)
        checks.append({"id": "C2", "name": "evidence-command-face",
                       "status": "red", "details": [row]})

    # C3 distillation face names against the live roster
    distill = fields.get("distill", "")
    declared = []
    seenf = set()
    for m in FACE_RX.finditer(distill):
        name = m.group(1)
        if name not in seenf:
            seenf.add(name)
            declared.append(name)
    unknown = [n for n in declared if n not in roster]
    c3_details = []
    if len(declared) > FACE_CAP:
        row = ("C3 face cap: %d face names declared, the contract cap "
               "is %d (%s)" % (len(declared), FACE_CAP,
                               ", ".join(declared)))
        red.append(row)
        c3_details.append(row)
    for name in unknown:
        row = ("C3 face name '%s' is not in the live roster (size %d); "
               "fabricating a face name is forbidden"
               % (name, len(roster)))
        red.append(row)
        c3_details.append(row)
    if unknown or len(declared) > FACE_CAP:
        checks.append({"id": "C3", "name": "distill-face-roster",
                       "status": "red", "details": c3_details})
    else:
        checks.append({"id": "C3", "name": "distill-face-roster",
                       "status": "ok",
                       "details": ["declared faces: %s (all live)"
                                   % (", ".join(declared) or "none")]})

    # C4 physical evidence
    fix_text = fields.get("fix", "")
    c4_status, c4_details, phys = check_physical(fix_text, repo, pr_net)
    checks.append({"id": "C4", "name": "physical-evidence",
                   "status": c4_status, "details": c4_details})
    for d in c4_details:
        if d.startswith("red:") and c4_status == "red":
            # the top-level red list drives the verdict, so a leg-level
            # failed claim only lifts when the whole check is red; an
            # ok C4 keeps its failed-claim detail visible in the row
            red.append("C4 physical-evidence: " + d[len("red:"):].strip())
        elif d.startswith("degraded:"):
            degraded.append("C4 physical-evidence: "
                            + d[len("degraded:"):].strip())

    # C5 fuzzy duplicate titles (reminder, never rejection)
    title = fields.get("title", "")
    title_toks = _norm_tokens(title)
    for path, cid, titles in _card_titles(repo):
        best = 0.0
        best_t = ""
        for t in titles:
            s = _similarity(title_toks, t)
            if s > best:
                best, best_t = s, t
        if best >= DUP_JACCARD:
            reminders.append({
                "card": cid, "title": best_t,
                "path": os.path.relpath(path, repo),
                "score": round(best, 3)})
    if reminders:
        checks.append({"id": "C5", "name": "duplicate-title",
                       "status": "reminder",
                       "details": [
                           "reminder: near %s (score %.3f, %s)"
                           % (r["card"], r["score"], r["path"])
                           for r in reminders]})
    else:
        checks.append({"id": "C5", "name": "duplicate-title",
                       "status": "ok",
                       "details": ["no near-title card under "
                                   "experience/ or the inbox"]})

    # the card draft (the one caller-named write)
    card = {"emitted": None, "name": None, "notes": []}
    if emit_dir is not None:
        notes = list(degraded)
        path = draft_card(emit_dir, report_path, fields, declared, [])
        card["emitted"] = path
        card["name"] = os.path.basename(path)
        card["notes"] = notes

    verdict = "GREEN"
    if reminders:
        verdict = "GREEN-WITH-REMINDERS"
    if red:
        verdict = "RED"
    report = {
        "schema": SCHEMA,
        "report": os.path.abspath(report_path),
        "repo": repo,
        "fields": {"missing": missing,
                   "found": [k for k in SEVEN if k not in missing]},
        "checks": checks,
        "faces": {"declared": declared, "unknown": unknown,
                  "cap": FACE_CAP, "roster_size": len(roster)},
        "physical": phys,
        "reminders": reminders,
        "degraded": degraded,
        "red": red,
        "card": card,
        "verdict": verdict,
        "exit_code": 1 if red else 0,
    }
    return report


# ---- emit ----

def emit(report):
    """Print the report face: one JSON object (sort_keys).  Nothing
    else is ever printed."""
    print(json.dumps(report, indent=2, sort_keys=True))


# ---- selftest (temp fixtures; zero repo writes, zero network) ----

def _w(root, rel, text):
    path = os.path.join(root, rel)
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


ROSTER_NAMES = ["solve_check", "exp_append", "ledger_sync", "net_diag"]


def _fixture_repo(root):
    """A minimal repo whose roster source carries the fixture names
    (the AST needs only the module-level assigns)."""
    specs = "".join('    {"name": "%s"},\n' % n for n in ROSTER_NAMES)
    _w(root, "tools/mcp_server.py",
       "SELFTEST_ROSTER_COUNT = %d\nTOOL_SPECS = [\n%s]\n"
       % (len(ROSTER_NAMES), specs))


def _fixture_git_commit(root):
    """One real commit in the fixture repo -> (sha, git_usable)."""
    try:
        def _g(*argv):
            return subprocess.run(
                ["git", "-C", root] + list(argv),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=GIT_TIMEOUT_S)
        if _g("init", "-q").returncode != 0:
            return None, False
        _g("config", "user.email", "fixture@example.invalid")
        _g("config", "user.name", "fixture")
        _w(root, "notes/seed.txt", "seed\n")
        if _g("add", "notes/seed.txt").returncode != 0:
            return None, False
        done = _g("commit", "-q", "-m", "seed")
        if done.returncode != 0:
            return None, False
        head = _g("rev-parse", "HEAD")
        if head.returncode != 0:
            return None, False
        return head.stdout.decode().strip(), True
    except (OSError, subprocess.TimeoutExpired):
        return None, False


def _full_report_text(sha_line, extra_fix=("tools/mcp_server.py",)):
    fix_body = "\n".join((sha_line,) + tuple(extra_fix))
    return (
        "SOLVE: exp append ingests title and body only\n"
        "\u75c7\u72b6\uff1aexternal cards dumped whole keep failing "
        "the ledger format\n"
        "\u8bc1\u636e\uff1a\n"
        "```\n"
        "python -I tools/exp_port.py list --tag face:exp_append\n"
        "```\n"
        "\u6839\u56e0\uff1aappend reads exactly two fields, the rest "
        "is noise\n"
        "\u4fee\u590d\uff1a\n"
        "%s\n"
        "\u9a8c\u8bc1\uff1a\n"
        "```\n"
        "python -I tools/exp_port.py list --tag mcp  # row count "
        "unchanged\n"
        "```\n"
        "\u84b8\u998f\uff1aface:solve_check face:exp_append \u5efa"
        "\u8bae\u53bb\u5411\uff1a\u5361\n"
        % (fix_body,)
    )


def _check(desc, cond, detail=""):
    line = "[%s] %s%s" % ("PASS" if cond else "FAIL", desc,
                          "" if cond else " (%s)" % detail)
    print(line)
    return cond


def selftest():
    """V1..V5 over throwaway temp fixtures; every vector asserts a
    first-hand return code or report field; zero network, zero repo
    writes.  A git-less host asserts the honest degraded cat-file
    face instead of the verified one - never a silent skip."""
    fails = []
    base = tempfile.mkdtemp(prefix="solve_check_selftest_")
    try:
        repo = os.path.join(base, "repo")
        os.makedirs(os.path.join(repo, "tools"))
        os.makedirs(os.path.join(repo, "experience"))
        os.makedirs(os.path.join(repo, "experience", "promote-inbox"))
        _fixture_repo(repo)
        sha, git_usable = _fixture_git_commit(repo)
        if sha:
            sha_line = "commit %s" % sha
        else:
            # the honest stand-in: a well-formed sha the fixture git
            # cannot know; V1 then asserts the degraded/unavailable
            # face, V4 the red face (both loud, never silent)
            sha_line = ("commit 0123456789abcdef0123456789abcdef"
                        "01234567")

        # V1 the complete green form + the card draft fields
        v1_dir = os.path.join(base, "v1")
        os.makedirs(v1_dir)
        rep1 = os.path.join(v1_dir, "report.md")
        _w(v1_dir, "report.md", _full_report_text(sha_line))
        out1 = os.path.join(v1_dir, "cards")
        os.makedirs(out1)
        r1 = run_check(rep1, repo, emit_dir=out1)
        if not _check("V1 complete form verdict GREEN",
                      r1["verdict"] == "GREEN", r1["verdict"]):
            fails.append("V1 verdict %s" % r1["verdict"])
        if not _check("V1 exit_code 0", r1["exit_code"] == 0,
                      str(r1["exit_code"])):
            fails.append("V1 exit_code")
        if git_usable and sha:
            if not _check("V1 the commit leg verified the fixture sha",
                          r1["physical"]["shas_verified"] == [sha],
                          json.dumps(r1["physical"])):
                fails.append("V1 sha verification")
        else:
            if not _check(
                    "V1 git-less host asserts the honest degraded "
                    "cat-file face",
                    r1["physical"]["shas_verified"] == []
                    and r1["physical"]["shas_checked"] == 1
                    and any("unresolvable" in d
                            for d in r1["degraded"]),
                    json.dumps(r1["degraded"])):
                fails.append("V1 git-less degraded face")
        if not _check("V1 no reminders", r1["reminders"] == [],
                      json.dumps(r1["reminders"])):
            fails.append("V1 reminders")
        card_path = r1["card"]["emitted"]
        if not _check("V1 card emitted", bool(card_path)
                      and os.path.isfile(card_path),
                      str(card_path)):
            fails.append("V1 card missing")
        else:
            with io.open(card_path, "r", encoding="utf-8") as fh:
                card_text = fh.read()
            fm_ok = ("id: ENG-" in card_text
                     and "status: pending-review" in card_text
                     and "titleZh: >-" in card_text
                     and "titleEn: >-" in card_text
                     and "tags: [face:solve_check, face:exp_append,"
                         " solve]" in card_text
                     and "related-skill: null" in card_text
                     and "provenance:" in card_text
                     and "updated: " in card_text)
            if not _check("V1 card frontmatter fields complete",
                          fm_ok, card_text[:400]):
                fails.append("V1 card frontmatter")
            if not _check(
                    "V1 card five sections prefilled",
                    all(tok in card_text for tok in (
                        "\u75c7\u72b6", "\u8bc1\u636e", "\u6839\u56e0",
                        "\u4fee\u590d", "\u9a8c\u8bc1"))
                    and "## \u4e2d\u6587\u6b63\u672c" in card_text
                    and "## EN mirror" in card_text,
                    card_text[:400]):
                fails.append("V1 card sections")
        # V1b (inside V1) the recipe-only form: the fix section carries
        # the literal recipe-only token and nothing landed -> C4 lands
        # the honest degraded row and the report stays exit 0
        rep1b = os.path.join(v1_dir, "report-recipe.md")
        _w(v1_dir, "report-recipe.md",
           _full_report_text(RECIPE_TOKEN + "\uff08\u672a\u63d0\u4ea4"
                             "\uff09", extra_fix=()))
        r1b = run_check(rep1b, repo)
        if not _check(
                "V1b recipe-only form degrades honestly, exit stays 0",
                r1b["checks"][3]["status"] == "degraded"
                and r1b["physical"]["recipe_only"] is True
                and r1b["exit_code"] == 0,
                json.dumps(r1b["checks"][3])):
            fails.append("V1b recipe-only degraded face")

        # V2 the missing-fields form (drop the evidence and verify
        # labels from the fixture text, line-wise: LABEL_RX is
        # line-anchored by match, not a multiline sub)
        v2_dir = os.path.join(base, "v2")
        os.makedirs(v2_dir)
        kept = []
        for ln in _full_report_text(sha_line).splitlines():
            lm = LABEL_RX.match(ln)
            if lm and lm.group(1) in ("\u8bc1\u636e", "\u9a8c\u8bc1"):
                kept.append("REMOVED")
            else:
                kept.append(ln)
        broken = "\n".join(kept) + "\n"
        rep2 = os.path.join(v2_dir, "report.md")
        _w(v2_dir, "report.md", broken)
        r2 = run_check(rep2, repo)
        if not _check("V2 missing fields listed item by item",
                      r2["fields"]["missing"] == ["evidence", "verify"],
                      json.dumps(r2["fields"])):
            fails.append("V2 missing list")
        if not _check("V2 exit_code 1", r2["exit_code"] == 1,
                      str(r2["exit_code"])):
            fails.append("V2 exit_code")
        if not _check("V2 verdict RED", r2["verdict"] == "RED",
                      r2["verdict"]):
            fails.append("V2 verdict")

        # V3 the illegal-face-name form
        v3_dir = os.path.join(base, "v3")
        os.makedirs(v3_dir)
        rep3 = os.path.join(v3_dir, "report.md")
        _w(v3_dir, "report.md",
           _full_report_text(sha_line).replace(
               "face:solve_check face:exp_append",
               "face:no_such_face_here face:exp_append"))
        r3 = run_check(os.path.join(v3_dir, "report.md"), repo)
        if not _check("V3 unknown face named in red",
                      r3["faces"]["unknown"] == ["no_such_face_here"]
                      and any("no_such_face_here" in r
                              for r in r3["red"]),
                      json.dumps(r3["red"])):
            fails.append("V3 unknown face")
        if not _check("V3 exit_code 1", r3["exit_code"] == 1,
                      str(r3["exit_code"])):
            fails.append("V3 exit_code")

        # V4 the physical-evidence-missing form (a well-formed sha the
        # fixture git does not know; the on-disk file token stays out
        # so the one-leg-suffices rule cannot mask the dead sha)
        v4_dir = os.path.join(base, "v4")
        os.makedirs(v4_dir)
        _w(v4_dir, "report.md", _full_report_text(
            "commit 0123456789abcdef0123456789abcdef01234567",
            extra_fix=()))
        r4 = run_check(os.path.join(v4_dir, "report.md"), repo)
        if git_usable:
            if not _check(
                    "V4 missing artifact is red with the sha named",
                    r4["checks"][3]["status"] == "red"
                    and any("01234567" in d
                            for d in r4["checks"][3]["details"]),
                    json.dumps(r4["checks"][3])):
                fails.append("V4 red face")
            if not _check("V4 exit_code 1", r4["exit_code"] == 1,
                          str(r4["exit_code"])):
                fails.append("V4 exit_code")
        else:
            if not _check(
                    "V4 git-less host asserts the honest degraded "
                    "face (loud, rc-neutral)",
                    r4["checks"][3]["status"] == "degraded"
                    and any("unresolvable" in d
                            for d in r4["checks"][3]["details"]),
                    json.dumps(r4["checks"][3])):
                fails.append("V4 degraded face")

        # V5 the duplicate-reminder form (a near-title canon card)
        _w(repo, os.path.join("experience",
                              "ENG-exp-append-title-body.md"),
           "---\n"
           "id: ENG-exp-append-title-body\n"
           "titleZh: >-\n  exp_append \u53ea\u5403\u6807\u9898\u52a0"
           "\u6b63\u6587\n"
           "titleEn: >-\n  exp_append ingests title and body only\n"
           "tags: [face:exp_append]\n"
           "type: tool-lesson\n"
           "related-skill: null\n"
           "provenance:\n  - fixture\n"
           "updated: 2026-11-30\n"
           "status: canon\n"
           "---\n\nbody\n")
        v5_dir = os.path.join(base, "v5")
        os.makedirs(v5_dir)
        _w(v5_dir, "report.md", _full_report_text(sha_line))
        r5 = run_check(os.path.join(v5_dir, "report.md"), repo)
        if not _check(
                "V5 duplicate reminder, exit stays 0",
                r5["verdict"] == "GREEN-WITH-REMINDERS"
                and r5["exit_code"] == 0
                and len(r5["reminders"]) == 1
                and r5["reminders"][0]["card"]
                == "ENG-exp-append-title-body",
                json.dumps(r5["reminders"])):
            fails.append("V5 reminder face")

        fails = [f for f in fails if f]
    finally:
        shutil.rmtree(base, ignore_errors=True)
    if fails:
        for line in fails:
            sys.stderr.write("SOLVE-CHECK-SELFTEST FAIL %s\n" % line)
        return 1
    sys.stdout.write("[SELFTEST] solve_check green: 5 vector(s), "
                     "0 fail\n")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="SOLVE entry-gate checker and draft-card minter "
                    "(five checks, one caller-named card write)")
    ap.add_argument("--report", default=None,
                    help="the SOLVE report markdown path")
    ap.add_argument("--repo", default=".",
                    help="repository root supplying the live roster "
                         "(default: cwd)")
    ap.add_argument("--emit-card", dest="emit_card", default=None,
                    help="draft the ENG-<slug>.md skeleton into this "
                         "directory (the promote-inbox landing is the "
                         "caller's argument)")
    ap.add_argument("--json", dest="json_out", default=None,
                    help="write the rocqwash-solve-check/1 report to "
                         "this caller-owned path")
    ap.add_argument("--pr-net",
                    action="store_true",
                    help="allow the C4 PR-URL reachability probe (the "
                         "one network leg; also requires %s=1 - "
                         "default deny)" % NET_GATE_ENV)
    ap.add_argument("--selftest", action="store_true",
                    help="run the five embedded vectors against temp "
                         "fixtures")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.report:
        ap.error("--report is required unless --selftest")
    try:
        report = run_check(args.report, args.repo,
                           emit_dir=args.emit_card,
                           pr_net=args.pr_net)
    except MissingPath as exc:
        sys.stderr.write("SOLVE-CHECK rc 9: %s\n" % exc)
        return 9
    emit(report)
    if args.json_out:
        with io.open(args.json_out, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(report, indent=2, sort_keys=True)
                     + "\n")
    return report["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
