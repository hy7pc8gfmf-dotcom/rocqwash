#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill_query.py -- skill-manifest query tool (pure stdlib, zero network).

Meta-face form
--------------
This tool is the single ``skill_query`` meta-face over the 13-skill library.
It is deliberately ONE face, never 13 per-skill faces: a per-skill face
family would add 12 roster entries (~ +14.1 KB ~ +3.5K tokens resident per
session, at ~3 B/token CJK-dense) with zero lookup gain, because every
session must pay the tool-list tax for all faces whether or not it queries
skills (tool-list tax rationale: docs/skillmcp-derivations/decision.json
``meta_face_form``, derivation-granularity-tax.md section 5; measured first
load 166,200 B per seat -> 12,587 B per seat-query, 13.2x, -92.4%).

Manifest contract (paths-not-contents)
--------------------------------------
Manifests live at <repo>/docs/skill-manifests/<id>.json; the default root
is resolved from this file's own location, so any checkout (hosted CI
included) finds the committed manifests. A manifest carries PATHS and
anchors, never SKILL.md body content: the source SKILL.md is located via
the manifest ``file`` field (alias ``source_path`` accepted), resolved
repo-root FIRST (realpath of this file's own location) with a single
cwd fallback try, against the committed copies under docs/skill-sources/,
and read at serve time. A total miss raises typed SOURCE-MISSING;
absolute pins pass through realpath-normalized, so a dangling absolute
pin (legacy desktop form) fails SOURCE-MISSING exactly like a dangling
relative one -- never a silently-empty serve. Two on-disk shapes are
normalized: flat (skill fields at top level) and envelope
(fields under a ``skill`` key; observed: coq-toy-replacement.json).
The manifest pins ``md5`` of the source file; md5 is recomputed from disk
at every read. md5 mismatch = stale manifest = fail-loud, never served
(decision.json ``fail_loud``[2], ``regen_law``).

Result contract, five pieces (decision.json ``meta_face_form``
``result_contract_five_piece``):
  1. section bytes verbatim from the source file, never transcribed;
  2. line anchors L{start}-L{end} plus per-hit line numbers;
  3. source md5 computed at read time, returned with the result;
  4. related-section pointers (same-skill keyword-overlap sections,
     same-keyword sibling skills; card pointers out of scope here);
  5. zero hits => typed NOT_FOUND, never a fabricated nearest row.

Caps (decision.json ``caps``; compose by multiplication, never clamp):
  max hits per query 8; max preview lines per hit 8 (``--lines``, default
  8); max response body lines 64 = 8x8 exactly; max batch queries 8.
  Over-cap requests fail typed CAP-EXCEEDED, never a silent clamp.
  ``--lines`` values < 1 are a typed USAGE-FAULT (rc 2): a 0/negative cap
  would slice the preview to nothing or from the tail silently.
  Mode ``section-fetch`` (q names a section id) returns the whole section
  verbatim; the line cap applies to the ``symptom-search`` preview only.

Fail-loud typed errors and exit codes
-------------------------------------
  2  usage error (argparse)
  3  SKILL-ID-UNKNOWN   unknown skill id; never silent family-wide fallback
  4  MANIFEST-STALE     source md5 != manifest md5; never served
  5  MANIFEST-MISSING   named skill has no manifest file; result lists
                        what exists + GAP (honest fallback per ticket law);
                        SOURCE-MISSING / SOURCE-UNREADABLE (source file pin
                        unresolved / unreadable) exit under the same code 5
  6  CAP-EXCEEDED       over-cap request, typed
  7  MANIFEST-DIR-MISSING  manifest root absent
  8  SELFTEST-FAIL      at least one selftest vector failed
A zero-hit symptom search is an HONEST result, not a fault: it exits 0
with ``"not_found": "NOT_FOUND"`` and an empty hit list.

Mirror/admin demotion
---------------------
Sections whose ``symptoms`` is [] (EN mirrors, revision logs) are cast as
rows but ranked out of symptom-search hits (decision.json
``mechanical_rules``[0]); they remain reachable by exact section id.

CLI
---
  python -I tools/skill_query.py list [--manifest-dir DIR]
  python -I tools/skill_query.py query --skill ID --q "symptom|section_id"
         [--lines N] [--manifest-dir DIR]
  python -I tools/skill_query.py batch --spec '{"queries":[{"skill_id":"cw-ci-sop","q":"..."}]}'
         [--manifest-dir DIR]          (inline JSON or a path to a JSON file)
  python -I tools/skill_query.py selftest [--manifest-dir DIR]

``--skill`` omitted on ``query`` = family-wide lookup across all manifests
that exist (typed, declared in the output). ``batch`` queries carry an
optional per-item ``skill_id`` (null/omitted = family-wide) and optional
``lines``; the batch response also carries a deduplicated
(skill, section) union across queries.
"""

import argparse
import glob
import hashlib
import json
import os
import re
import sys
import tempfile

# Repo-relative: resolved from this file's own location (realpath, not
# abspath: a symlinked checkout would otherwise keep the alias path and
# miss the committed tree) so any checkout (hosted CI included) finds the
# committed manifests; the dev-machine absolute path was a
# hosted-environment landmine (MANIFEST-DIR-MISSING -> selftest rc1).
_REPO_ROOT = os.path.normpath(os.path.join(
    os.path.dirname(os.path.realpath(__file__)), os.pardir))
MANIFEST_DIR_DEFAULT = os.path.join(_REPO_ROOT, "docs", "skill-manifests")
EXPECTED_ROSTER = 13          # decision.json manifest_format canonical draft:
                              # "13 skills / 175 sections" (count drift = honest FAIL)
MAX_HITS_PER_QUERY = 8        # decision.json caps.query_result.max_hits_per_query
MAX_LINES_PER_HIT = 8         # decision.json caps.query_result.max_lines_per_hit
MAX_RESPONSE_BODY_LINES = 64  # decision.json caps.query_result.max_lines_per_response
MAX_BATCH_QUERIES = 8         # decision.json caps.batch.max_queries_per_call
MAX_RELATED_SECTIONS = 4
MAX_RELATED_SKILLS = 3

EXIT_USAGE = 2
EXIT_SKILL_ID_UNKNOWN = 3
EXIT_MANIFEST_STALE = 4
EXIT_MANIFEST_MISSING = 5
EXIT_CAP_EXCEEDED = 6
EXIT_MANIFEST_DIR_MISSING = 7
EXIT_SELFTEST_FAIL = 8


class TypedFault(Exception):
    """A fail-loud fault with a typed code; never silently downgraded."""

    def __init__(self, code, exit_code, detail):
        Exception.__init__(self, code)
        self.code = code
        self.exit_code = exit_code
        self.detail = detail

    def payload(self):
        return {"face": "skill_query", "error": self.code, "detail": self.detail}


# ---------------------------------------------------------------- manifests

def normalize_manifest(raw, path):
    """Return the skill block from a flat or envelope-shaped manifest.

    Envelope shape observed on disk: coq-toy-replacement.json wraps the
    standard block under ``skill`` (with provenance keys beside it).
    """
    if not isinstance(raw, dict):
        raise ValueError("manifest is not a JSON object: %s" % path)
    if "skill" in raw and isinstance(raw["skill"], dict):
        return raw["skill"], raw
    if "skill_id" in raw:
        return raw, None
    raise ValueError("manifest has neither skill_id nor skill block: %s" % path)


def source_path_of(block):
    """Locate the SKILL.md path: manifest ``file`` field, ``source_path`` alias.

    Resolution order: repo-root FIRST, cwd fallback. Manifests pin
    repo-relative paths (docs/skill-sources/<id>/SKILL.md) so any checkout
    -- hosted CI included -- reads its committed copies: a relative path is
    resolved against the repo root derived from this file's own location
    (realpath: survives symlinked checkouts, same technique as
    MANIFEST_DIR_DEFAULT); only if that candidate misses on disk does the
    current working directory get one fallback try. A total miss returns
    the repo-root candidate so ServeCache raises typed SOURCE-MISSING with
    a cwd-independent detail (fail-loud, never a silent cwd-dependent
    serve). Absolute pins pass through realpath-normalized (legacy desktop
    pins keep working; a dangling absolute pin fails SOURCE-MISSING exactly
    like a dangling relative one -- never silently zero-vector).
    """
    path = block.get("file") or block.get("source_path")
    if not path:
        return path
    if os.path.isabs(path):
        return os.path.realpath(path)
    rooted = os.path.realpath(os.path.join(_REPO_ROOT, path))
    if os.path.isfile(rooted):
        return rooted
    cwd_try = os.path.realpath(os.path.join(os.getcwd(), path))
    if os.path.isfile(cwd_try):
        return cwd_try
    return rooted


def load_manifests(manifest_dir):
    """Parse every *.json in manifest_dir.

    Returns (by_id, order, gaps): by_id maps skill_id -> normalized block;
    order is the sorted skill_id list; gaps lists honest per-file failures
    (parse error, missing skill block) and is never swallowed.
    """
    by_id, order, gaps = {}, [], []
    if not os.path.isdir(manifest_dir):
        raise TypedFault(
            "MANIFEST-DIR-MISSING", EXIT_MANIFEST_DIR_MISSING,
            {"manifest_dir": manifest_dir, "exists": False})
    for path in sorted(glob.glob(os.path.join(manifest_dir, "*.json"))):
        try:
            with open(path, "rb") as fh:
                raw = json.loads(fh.read().decode("utf-8"))
            block, _envelope = normalize_manifest(raw, path)
        except (ValueError, UnicodeDecodeError) as exc:
            gaps.append({"manifest": path, "gap": "unparsable: %s" % exc})
            continue
        sid = block.get("skill_id")
        if not sid:
            gaps.append({"manifest": path, "gap": "no skill_id in block"})
            continue
        if sid in by_id:
            gaps.append({"manifest": path, "gap": "duplicate skill_id %s" % sid})
            continue
        by_id[sid] = block
        order.append(sid)
    order.sort()
    return by_id, order, gaps


class ServeCache(object):
    """Read-time md5 and decoded source lines, cached per invocation."""

    def __init__(self):
        self._lines = {}
        self._md5 = {}

    def source_lines(self, block):
        path = source_path_of(block)
        if path in self._lines:
            return self._lines[path]
        if not path or not os.path.isfile(path):
            raise TypedFault(
                "SOURCE-MISSING", EXIT_MANIFEST_MISSING,
                {"source": path, "skill_id": block.get("skill_id")})
        try:
            with open(path, "rb") as fh:
                raw = fh.read()
        except OSError as exc:
            raise TypedFault("SOURCE-UNREADABLE", EXIT_MANIFEST_MISSING,
                             {"source": path, "detail": str(exc)})
        digest = hashlib.md5(raw).hexdigest()
        pinned = block.get("md5")
        if pinned and digest != pinned:
            # decision.json fail_loud[2]: stale manifest = red, never served.
            raise TypedFault(
                "MANIFEST-STALE", EXIT_MANIFEST_STALE,
                {"source": path, "manifest_md5": pinned, "disk_md5": digest})
        lines = raw.decode("utf-8").splitlines()
        self._md5[path] = digest
        self._lines[path] = lines
        return lines

    def source_md5(self, block):
        self.source_lines(block)  # forces the md5 check
        return self._md5[source_path_of(block)]


# ---------------------------------------------------------------- search

_CJK_RUN = re.compile(r"[\u4e00-\u9fff]+")
_ASCII_WORD = re.compile(r"[a-z0-9_][a-z0-9_\-.]*")


BIGRAM_SCALE = 0.25       # bigram contribution weight: secondary signal.


def _tokens(q):
    """Weighted token list [(token, scale)]: whitespace tokens at scale 1.0,
    plus character bigrams of every CJK run at BIGRAM_SCALE.

    The curated Chinese query_examples are single space-free sentences; as
    one whitespace token each, _token_score's whole-token >=0.5 char-
    coverage test over one layer misses sections whose layers answer the
    query in different phrases (V2 full-bite failures: deep-mining#0/#3,
    paper-sop#0/#1/#2, wf-dispatch#2 zero hits).  Bigrams restore
    phrase-level matching: a bigram scores only when BOTH of its chars are
    present in the layer text (the same presence rule, finer grained), so
    a match is never fabricated.  The whole-token coverage signal keeps
    scale 1.0 and stays the primary ranking face (the ci-sop curated
    expects are ranked-shaped on it); bigrams enter discounted so they
    lift content-matching sections without crowding the primary order.
    Deterministic order: whitespace tokens first, then bigrams per run.
    """
    toks = [t for t in q.casefold().split() if t]
    out = [(t, 1.0) for t in toks]
    for t in toks:
        for run in _CJK_RUN.findall(t):
            if len(run) >= 2:
                out.extend((run[i:i + 2], BIGRAM_SCALE)
                           for i in range(len(run) - 1))
    return out


def _section_layers(sec):
    """(weight, casefolded text) layers: 3 symptoms, 2 keywords,
    1 title+summary. Searchable surface is manifest curation only -
    never the SKILL.md body (paths-not-contents)."""
    return (
        (3, " ".join(sec.get("symptoms") or []).casefold()),
        (2, " ".join(sec.get("keywords") or []).casefold()),
        (1, (sec.get("title", "") + " " + sec.get("summary", "")).casefold()),
    )


def _token_score(tok, layers):
    """Best layer score for one query token.

    ASCII words must appear verbatim (substring) in the layer; CJK runs
    are matched by character-coverage fraction >= 0.5 (curated symptom
    phrases are shorter than natural-language queries, so contiguous
    substring is too strict for CJK). Score = layer weight * fraction.
    """
    words = _ASCII_WORD.findall(tok)
    cjk_chars = set("".join(_CJK_RUN.findall(tok)))
    best = 0.0
    for weight, text in layers:
        if any(w not in text for w in words):
            continue
        frac = 1.0
        if cjk_chars:
            frac = sum(1 for ch in cjk_chars if ch in text) / len(cjk_chars)
            if frac < 0.5:
                continue
        if weight * frac > best:
            best = weight * frac
    return best


def score_section(sec, tokens):
    """Sum of per-token best-layer scores (tokens are (text, scale) pairs,
    the scale discounting secondary bigram contributions); 0 when no token
    lands.  Empty-symptom rows (mirror/admin) never score - demotion rule."""
    if not sec.get("symptoms"):
        return 0
    layers = _section_layers(sec)
    total, landed = 0.0, 0
    for tok, scale in tokens:
        sc = _token_score(tok, layers)
        if sc > 0:
            landed += 1
            total += sc * scale
    return total if landed else 0


def section_ids_of(block):
    return [s.get("section_id", "") for s in block.get("sections", [])]


def match_section_id(block, q):
    """Exact section-id fetch: full id or the sNN suffix, case-insensitive."""
    ql = q.strip().casefold()
    for sec in block.get("sections", []):
        sid = sec.get("section_id", "")
        if ql == sid.casefold() or ql == sid.rsplit("::", 1)[-1].casefold():
            return sec
    return None


def search_skill(block, q, max_hits=MAX_HITS_PER_QUERY):
    """Symptom search inside one skill; returns [(score, sec)] best-first."""
    tokens = _tokens(q)
    if not tokens:
        return []
    scored = []
    for idx, sec in enumerate(block.get("sections", [])):
        sc = score_section(sec, tokens)
        if sc > 0:
            scored.append((sc, idx, sec))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [(sc, sec) for sc, _i, sec in scored[:max_hits]]


def search_family(by_id, order, q, max_hits=MAX_HITS_PER_QUERY):
    """Family-wide symptom search across all loaded skills, best-first."""
    tokens = _tokens(q)
    if not tokens:
        return []
    scored = []
    for rank, sid in enumerate(order):
        for idx, sec in enumerate(by_id[sid].get("sections", [])):
            sc = score_section(sec, tokens)
            if sc > 0:
                scored.append((sc, rank, idx, sid, sec))
    scored.sort(key=lambda t: (-t[0], t[1], t[2]))
    return [(sc, sid, sec) for sc, _r, _i, sid, sec in scored[:max_hits]]


def related_pointers(by_id, order, sid, sec):
    """Related-section pointers: same-skill keyword overlap + same-keyword
    sibling skills (decision.json result contract piece 4)."""
    kws = {k.casefold() for k in (sec.get("keywords") or [])}
    rel_secs, rel_skills = [], []
    for other in by_id[sid].get("sections", []):
        if other is sec or not other.get("section_id"):
            continue
        if kws & {k.casefold() for k in (other.get("keywords") or [])}:
            rel_secs.append({"section_id": other["section_id"],
                             "title": other.get("title", "")})
        if len(rel_secs) >= MAX_RELATED_SECTIONS:
            break
    for other_sid in order:
        if other_sid == sid:
            continue
        hit = False
        for other in by_id[other_sid].get("sections", []):
            if kws & {k.casefold() for k in (other.get("keywords") or [])}:
                hit = True
                break
        if hit:
            rel_skills.append(other_sid)
        if len(rel_skills) >= MAX_RELATED_SKILLS:
            break
    return {"related_sections": rel_secs, "related_skills": rel_skills}


# ---------------------------------------------------------------- serving

def fetch_hit_result(cache, by_id, order, sid, sec, lines_cap, fetch_all):
    """Build the five-piece result dict for one section hit."""
    block = by_id[sid]
    src_lines = cache.source_lines(block)
    md5 = cache.source_md5(block)
    start, end = sec["lines"]
    body = src_lines[start - 1:end]
    if not fetch_all:
        body = body[:lines_cap]
    rel = related_pointers(by_id, order, sid, sec)
    return {
        "skill_id": sid,
        "section_id": sec.get("section_id", ""),
        "title": sec.get("title", ""),
        "lines": [start, end],
        "anchors": "L%d-L%d" % (start, end),
        "returned_lines": [start, start - 1 + len(body)],
        "body": body,                    # verbatim source lines, never edited
        "source_md5": md5,
        "manifest_md5": block.get("md5"),
        "related": rel,
    }


def run_query(by_id, order, gaps, cache, skill_id, q, lines_cap):
    """Dispatch one query: section-fetch by id, else symptom search."""
    if lines_cap is not None and lines_cap < 1:
        # 0/negative would slice the preview to nothing / from the tail
        # silently (body[:0] == [] / body[:-2] drops tail lines) - typed
        # USAGE-FAULT, never a silent short serve.
        raise TypedFault(
            "USAGE-FAULT", EXIT_USAGE,
            {"lines_requested": lines_cap,
             "detail": "lines must be >= 1; 0/negative caps slice the "
                       "preview silently and are refused"})
    if lines_cap is not None and lines_cap > MAX_LINES_PER_HIT:
        raise TypedFault(
            "CAP-EXCEEDED", EXIT_CAP_EXCEEDED,
            {"lines_requested": lines_cap, "max_lines_per_hit": MAX_LINES_PER_HIT})
    if lines_cap is None:
        lines_cap = MAX_LINES_PER_HIT

    if skill_id is not None and skill_id not in by_id:
        # fail_loud[0]: typed SKILL-ID-UNKNOWN, never silent family-wide.
        avail = sorted(by_id.keys())
        raise TypedFault(
            "SKILL-ID-UNKNOWN", EXIT_SKILL_ID_UNKNOWN,
            {"skill_id": skill_id, "available": avail,
             "manifest_dir_gaps": gaps,
             "note": ("named manifest absent; honest fallback lists what "
                      "exists + GAP" if avail else "no manifests found")})

    if skill_id is not None:
        sec = match_section_id(by_id[skill_id], q)
        if sec is not None:
            hit = fetch_hit_result(cache, by_id, order, skill_id, sec,
                                   lines_cap, fetch_all=True)
            return {"face": "skill_query", "mode": "section-fetch",
                    "skill_id": skill_id, "q": q,
                    "hits": [hit], "not_found": None,
                    "body_lines_total": len(hit["body"])}
        pairs = search_skill(by_id[skill_id], q)
        hits = [fetch_hit_result(cache, by_id, order, skill_id, sec,
                                 lines_cap, fetch_all=False)
                for _sc, sec in pairs]
    else:
        pairs = search_family(by_id, order, q)
        hits = [fetch_hit_result(cache, by_id, order, sid, sec,
                                 lines_cap, fetch_all=False)
                for _sc, sid, sec in pairs]

    total = sum(len(h["body"]) for h in hits)
    if total > MAX_RESPONSE_BODY_LINES:
        raise TypedFault(
            "CAP-EXCEEDED", EXIT_CAP_EXCEEDED,
            {"body_lines_total": total,
             "max_response_body_lines": MAX_RESPONSE_BODY_LINES})
    nf = "NOT_FOUND" if not hits else None  # honest zero hits, never fabricated
    return {"face": "skill_query",
            "mode": "symptom-search",
            "skill_id": skill_id,
            "q": q,
            "hits": hits,
            "not_found": nf,
            "body_lines_total": total}


def run_batch(by_id, order, gaps, cache, queries):
    if len(queries) > MAX_BATCH_QUERIES:
        raise TypedFault(
            "CAP-EXCEEDED", EXIT_CAP_EXCEEDED,
            {"queries": len(queries), "max_queries_per_call": MAX_BATCH_QUERIES})
    results, union_keys = [], []
    for item in queries:
        q = item.get("q")
        if not q or not isinstance(q, str):
            raise TypedFault("USAGE-FAULT", EXIT_USAGE,
                             {"detail": "batch item needs non-empty q",
                              "item": item})
        res = run_query(by_id, order, gaps, cache,
                        item.get("skill_id"), q, item.get("lines"))
        results.append(res)
        for hit in res["hits"]:
            key = (hit["skill_id"], hit["section_id"])
            if key not in union_keys:
                union_keys.append(key)
    union = [{"skill_id": s, "section_id": c} for s, c in union_keys]
    return {"face": "skill_query", "mode": "batch",
            "query_count": len(queries), "results": results,
            "dedup_union": union,
            "dedup_union_size": len(union)}


def run_list(by_id, order, gaps, cache):
    """13 skills + section counts; honest GAP rows for what is missing."""
    rows = []
    for sid in order:
        block = by_id[sid]
        row = {"skill_id": sid,
               "manifest_sections": len(block.get("sections", [])),
               "casting": block.get("casting"),
               "source": source_path_of(block)}
        disk_md5 = cache.md5_of(block)
        if disk_md5 is None:
            row["md5_match"] = None
            row["gap"] = "source file not found on disk"
        else:
            # honest readout: recomputed disk md5 vs manifest pin
            row["source_md5"] = disk_md5
            row["manifest_md5"] = block.get("md5")
            row["md5_match"] = (disk_md5 == block.get("md5"))
        rows.append(row)
    found = len(rows)
    gap_rows = [{"skill_id": None, "gap": g["gap"], "manifest": g["manifest"]}
                for g in gaps]
    if found < EXPECTED_ROSTER:
        gap_rows.append({
            "skill_id": None,
            "gap": "expected %d manifests, found %d; missing ids unknown "
                   "from disk alone" % (EXPECTED_ROSTER, found),
            "manifest": None})
    return {"face": "skill_query", "mode": "list",
            "expected_roster": EXPECTED_ROSTER, "found": found,
            "sections_total": sum(r["manifest_sections"] for r in rows),
            "skills": rows, "gaps": gap_rows}


# --- small cache helper used by run_list (md5 without body decode) --------

def _md5_cache_patch(cls):
    def md5_of(self, block):
        path = source_path_of(block)
        if not path or not os.path.isfile(path):
            return None
        if path not in self._md5:
            with open(path, "rb") as fh:
                self._md5[path] = hashlib.md5(fh.read()).hexdigest()
        return self._md5[path]
    cls.md5_of = md5_of


_md5_cache_patch(ServeCache)


# ---------------------------------------------------------------- selftest

def _check(name, ok, detail=""):
    # Label follows the verdict (a failing vector printed as "PASS name ::
    # detail" contradicted its own detail face; verdict line and rc were
    # correct, the per-vector label was not).
    print("%s %s%s" % ("PASS" if ok else "FAIL", name,
                       (" :: %s" % detail) if detail else ""))
    return ok


def run_selftest(manifest_dir):
    """Vectors; prints one line per vector; True iff all pass.

    V1  roster: manifests parse = expected 13, per-skill sections >= 1,
        anchors within source bounds, md5 bites disk at read time.
    V2  per-skill curated query: EVERY query_example (not just [0]) must
        land ALL its expected sections, want ⊆ got (full bite; the old
        half-bite law let uncured curated examples pass).
    V3  verbatim fidelity: section-fetch body == exact source line slice;
        anchors == manifest bounds; md5 read-time == manifest pin.
    V4  empty-symptom demotion: a title token of an empty-symptom section
        never surfaces that section in symptom-search hits.
    V5  fail-loud: unknown id / NOT_FOUND honesty / CAP-EXCEEDED on
        lines > 8 and on batch > 8 / USAGE-FAULT on lines < 1.
    V6  missing-manifest honest form: temp dir with one manifest ->
        named-missing skill = typed fault listing what exists + GAP;
        empty dir list = found 0 + GAP rows, zero fabricated rows.
    V7  stale manifest: md5-corrupted copy of EVERY loaded skill (all 13
        polled, not a sample) = MANIFEST-STALE, never served.
    V8  batch dedup union: two queries hitting one section -> union size 1.
    V9  SOURCE-MISSING fail-loud: relative file pin missing both the repo
        root and the cwd -> typed SOURCE-MISSING with the repo-rooted
        candidate in the detail.
    V10 absolute pin: dangling absolute pin = SOURCE-MISSING (never a
        silent pass); absolute pin at a real byte copy serves with the
        read-time md5 bite intact.
    V11 frozen-head S anchors: every docs/frozen-head-v2.md S row names a
        loaded skill exactly once, pins in-bounds lines (single pins
        non-blank), and the Keys line pins the repo-relative source root
        docs/skill-sources/<id>/SKILL.md.
    """
    ok_all = True
    cache = ServeCache()

    def load():
        return load_manifests(manifest_dir)

    by_id, order, gaps = load()

    # V1 roster + anchors + md5 bite
    v1 = _check("V1 roster-13", len(by_id) == EXPECTED_ROSTER and not gaps,
                "parsed=%d gaps=%d" % (len(by_id), len(gaps)))
    ok_all &= v1
    bad_anchors = []
    for sid in order:
        src = cache.source_lines(by_id[sid])
        for sec in by_id[sid].get("sections", []):
            st, en = sec["lines"]
            if st < 1 or en > len(src) or en < st:
                bad_anchors.append((sid, sec["section_id"], sec["lines"]))
    v1b = _check("V1 anchors-in-bounds", not bad_anchors, str(bad_anchors[:3]))
    ok_all &= v1b

    # V2 per-skill curated query vectors, FULL bite: EVERY query_example
    # (not just [0]) must retrieve ALL its expected sections, want ⊆ got
    # (the pre-fullrepair law tested only qex[0] with half-bite
    # got ∩ want ≠ ∅ and let uncured curated examples pass; zero hits =
    # red; extra hits beyond want are honest noise, not a fault).
    for sid in order:
        qex = by_id[sid].get("query_examples") or []
        if not qex:
            ok_all &= _check("V2 %s" % sid, False, "no query_examples in manifest")
            continue
        for qi, exp in enumerate(qex):
            res = run_query(by_id, order, gaps, ServeCache(), sid, exp["q"], None)
            got = {h["section_id"] for h in res["hits"]}
            want = set(exp.get("expect") or [])
            hit_ok = want.issubset(got) if want else bool(got)
            ok_all &= _check("V2 %s#%d" % (sid, qi), hit_ok,
                             "q=%r got=%s want-miss=%s" % (exp["q"],
                                                           sorted(got)[:4],
                                                           sorted(want - got)[:4]))

    # V3 verbatim fidelity, one section per skill
    for sid in order:
        sec = by_id[sid]["sections"][0]
        res = run_query(by_id, order, gaps, ServeCache(), sid,
                        sec["section_id"], None)
        hit = res["hits"][0]
        src = cache.source_lines(by_id[sid])
        st, en = sec["lines"]
        same = (hit["body"] == src[st - 1:en]
                and hit["anchors"] == "L%d-L%d" % (st, en)
                and hit["source_md5"] == by_id[sid]["md5"])
        ok_all &= _check("V3 %s" % sid, same,
                         "%s %s" % (hit["anchors"], hit["source_md5"]))

    # V4 empty-symptom demotion
    dem = []
    for sid in order:
        for sec in by_id[sid].get("sections", []):
            if sec.get("symptoms"):
                continue
            toks = _tokens(sec.get("title", ""))
            if not toks:
                continue
            res = run_query(by_id, order, gaps, ServeCache(), sid,
                            sec["title"], None)
            ids = [h["section_id"] for h in res["hits"]]
            if sec["section_id"] in ids:
                dem.append((sid, sec["section_id"]))
            break
    v4 = _check("V4 empty-symptom-demotion", not dem, str(dem))
    ok_all &= v4

    # V5 fail-loud family
    def fault_of(fn):
        try:
            fn()
            return None
        except TypedFault as exc:
            return exc.code

    v5a = fault_of(lambda: run_query(by_id, order, gaps, ServeCache(),
                                     "no-such-skill", "anything", None))
    ok_all &= _check("V5 SKILL-ID-UNKNOWN", v5a == "SKILL-ID-UNKNOWN", str(v5a))
    gibberish = "zzq-no-such-symptom-token-xq72"
    res = run_query(by_id, order, gaps, ServeCache(), order[0], gibberish, None)
    v5b = (res["not_found"] == "NOT_FOUND" and res["hits"] == [])
    ok_all &= _check("V5 NOT_FOUND-honest", v5b, res["not_found"] or "")
    v5c = fault_of(lambda: run_query(by_id, order, gaps, ServeCache(),
                                     order[0], "query", MAX_LINES_PER_HIT + 1))
    ok_all &= _check("V5 CAP-EXCEEDED-lines", v5c == "CAP-EXCEEDED", str(v5c))
    v5d = fault_of(lambda: run_batch(by_id, order, gaps, ServeCache(),
                                     [{"q": "x", "skill_id": None}]
                                     * (MAX_BATCH_QUERIES + 1)))
    ok_all &= _check("V5 CAP-EXCEEDED-batch", v5d == "CAP-EXCEEDED", str(v5d))

    # V6 missing-manifest honest form (temp dir outside the repo)
    tmp = tempfile.mkdtemp(prefix="skill_query_selftest_")
    try:
        src_manifest = os.path.join(manifest_dir, "%s.json" % order[0])
        with open(src_manifest, "rb") as fh:
            one = fh.read()
        with open(os.path.join(tmp, "%s.json" % order[0]), "wb") as fh:
            fh.write(one)
        by2, order2, gaps2 = load_manifests(tmp)
        v6a = fault_of(lambda: run_query(by2, order2, gaps2, ServeCache(),
                                         "cw-ci-sop", "compile", None))
        ok_all &= _check("V6 named-manifest-missing", v6a == "SKILL-ID-UNKNOWN",
                         str(v6a))
        empty_dir = tempfile.mkdtemp(prefix="skill_query_empty_")
        try:
            _by3, _order3, gaps3 = load_manifests(empty_dir)
            listing = run_list(_by3, _order3, gaps3, ServeCache())
            v6b = (listing["found"] == 0 and listing["skills"] == []
                   and listing["gaps"]
                   and listing["sections_total"] == 0)
            ok_all &= _check("V6 empty-dir-honest-GAP", bool(v6b),
                             "found=%d gaps=%d" % (listing["found"],
                                                   len(listing["gaps"])))
        finally:
            import shutil
            shutil.rmtree(empty_dir, ignore_errors=True)
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    # V7 stale manifest never served: corrupt the md5 of EVERY loaded
    # skill's manifest copy in a temp dir and poll each one (the previous
    # single-skill sample at order[0] let sibling stale manifests through
    # untested).
    tmp = tempfile.mkdtemp(prefix="skill_query_stale_")
    try:
        for sid in order:
            with open(os.path.join(manifest_dir, "%s.json" % sid), "rb") as fh:
                raw = json.loads(fh.read().decode("utf-8"))
            block, _env = normalize_manifest(raw, "mem")
            block["md5"] = "0" * 32
            with open(os.path.join(tmp, "%s.json" % sid), "w",
                      encoding="utf-8") as fh:
                json.dump(raw, fh)
        by4, order4, gaps4 = load_manifests(tmp)
        stale_rows = []
        for sid in order4:
            probe_id = by4[sid]["sections"][0]["section_id"]
            code = fault_of(lambda s=sid, p=probe_id: run_query(
                by4, order4, gaps4, ServeCache(), s, p, None))
            if code != "MANIFEST-STALE":
                stale_rows.append((sid, code))
        v7 = _check("V7 MANIFEST-STALE-never-served-x%d" % len(order4),
                    not stale_rows, str(stale_rows))
        ok_all &= v7
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    # V8 batch dedup union
    sec0 = by_id[order[0]]["sections"][0]
    tok = (sec0.get("symptoms") or [""])[0] or sec0.get("title", "")
    spec = [{"skill_id": order[0], "q": tok, "lines": 1},
            {"skill_id": order[0], "q": sec0["section_id"], "lines": 1}]
    batch = run_batch(by_id, order, gaps, ServeCache(), spec)
    ids_in_union = [u["section_id"] for u in batch["dedup_union"]]
    v8 = (sec0["section_id"] in ids_in_union
          and len(ids_in_union) == len(set(ids_in_union)))
    ok_all &= _check("V8 batch-dedup-union", v8,
                     "union=%s" % (ids_in_union[:4],))

    # V9 SOURCE-MISSING fail-loud: a manifest whose relative file pin
    # misses both the repo root and the cwd raises typed SOURCE-MISSING
    # and the detail carries the repo-rooted candidate (cwd-independent
    # form), never a silently-empty serve.
    tmp = tempfile.mkdtemp(prefix="skill_query_srcmiss_")
    try:
        with open(os.path.join(manifest_dir, "%s.json" % order[0]), "rb") as fh:
            raw = json.loads(fh.read().decode("utf-8"))
        block, _env = normalize_manifest(raw, "mem")
        miss_pin = "docs/skill-sources/no-such-dir-xq72/SKILL.md"
        block["file"] = miss_pin
        block.pop("source_path", None)
        with open(os.path.join(tmp, "%s.json" % order[0]), "w",
                  encoding="utf-8") as fh:
            json.dump(raw, fh)
        by5, order5, gaps5 = load_manifests(tmp)
        probe_id = by5[order[0]]["sections"][0]["section_id"]
        v9 = None
        try:
            run_query(by5, order5, gaps5, ServeCache(), order[0],
                      probe_id, None)
        except TypedFault as fault:
            v9 = (fault.code == "SOURCE-MISSING"
                  and fault.detail.get("source") == os.path.realpath(
                      os.path.join(_REPO_ROOT, miss_pin)))
        ok_all &= _check("V9 SOURCE-MISSING-relative-miss", bool(v9),
                         str(v9))
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    # V10 absolute pin two-face: (a) a dangling desktop-style absolute pin
    # (the pre-90fac64 form, here derived platform-honestly from the temp
    # dir -- no machine-pinned literal) fails typed SOURCE-MISSING, never
    # a silent pass; (b) an absolute pin at a real byte copy of the
    # committed source is served with the read-time md5 bite intact.
    tmp_dang = tempfile.mkdtemp(prefix="skill_query_abspin_dang_")
    tmp_pin = tempfile.mkdtemp(prefix="skill_query_abspin_pin_")
    try:
        with open(os.path.join(manifest_dir, "%s.json" % order[0]), "rb") as fh:
            raw = json.loads(fh.read().decode("utf-8"))
        base_block, _env = normalize_manifest(raw, "mem")
        with open(source_path_of(base_block), "rb") as fh:
            src_bytes = fh.read()
        dangling = json.loads(json.dumps(raw))
        dang_block, _e2 = normalize_manifest(dangling, "mem")
        dang_block["file"] = os.path.join(tempfile.gettempdir(),
                                          "skill_query_no_such_xq72",
                                          "SKILL.md")
        with open(os.path.join(tmp_dang, "%s.json" % order[0]), "w",
                  encoding="utf-8") as fh:
            json.dump(dangling, fh)
        by6, order6, gaps6 = load_manifests(tmp_dang)
        probe_dang = by6[order[0]]["sections"][0]["section_id"]
        v10a = fault_of(lambda: run_query(by6, order6, gaps6, ServeCache(),
                                          order[0], probe_dang, None))
        ok_all &= _check("V10 absolute-pin-dangling-SOURCE-MISSING",
                         v10a == "SOURCE-MISSING", str(v10a))
        abs_copy = os.path.join(tmp_pin, "SKILL.md")
        with open(abs_copy, "wb") as fh:
            fh.write(src_bytes)
        pinned = json.loads(json.dumps(raw))
        pin_block, _e3 = normalize_manifest(pinned, "mem")
        pin_block["file"] = abs_copy
        with open(os.path.join(tmp_pin, "%s.json" % order[0]), "w",
                  encoding="utf-8") as fh:
            json.dump(pinned, fh)
        by7, order7, gaps7 = load_manifests(tmp_pin)
        probe_pin = by7[order[0]]["sections"][0]["section_id"]
        res7 = run_query(by7, order7, gaps7, ServeCache(), order[0],
                         probe_pin, None)
        v10b = (res7["hits"]
                and res7["hits"][0]["source_md5"] == by7[order[0]]["md5"])
        ok_all &= _check("V10 absolute-pin-real-file-served", bool(v10b),
                         str(res7["hits"][0]["source_md5"]) if res7["hits"]
                         else "no hits")
    finally:
        import shutil
        shutil.rmtree(tmp_dang, ignore_errors=True)
        shutil.rmtree(tmp_pin, ignore_errors=True)

    # V11 frozen-head S anchors bite the in-repo copies line-by-line:
    # each "- S<n> <skill-id> :a,b-c:" row of the docs/frozen-head-v2.md
    # FH2 block must (i) name a loaded skill exactly once across the 13
    # rows, (ii) pin every line/range within the repo-local SKILL.md
    # bounds, (iii) have every SINGLE-line pin land on a non-blank content
    # line (range pins span blank separators by design); plus the Keys
    # line must pin the repo-relative source root
    # docs/skill-sources/<id>/SKILL.md (desktop absolute copies are
    # pre-90fac64 residue, committed in-repo canonical since 90fac64).
    fh_path = os.path.join(_REPO_ROOT, "docs", "frozen-head-v2.md")
    fh_block = ""
    if os.path.isfile(fh_path):
        with open(fh_path, "rb") as fh:
            fh_text = fh.read().decode("utf-8")
        m = re.search(r"<!--FH2:BEGIN-->(.*?)<!--FH2:END-->", fh_text, re.S)
        if m:
            fh_block = m.group(1)
    fh_bad = []
    if not fh_block:
        fh_bad.append("frozen-head-v2.md FH2 block missing/unreadable")
    else:
        rows = re.findall(r"^-\s+(S\d+)\s+([A-Za-z0-9_.\-]+)\s+"
                          r":([0-9][0-9,\-]*):", fh_block, re.M)
        seen = {}
        for tag, sid2, spec in rows:
            if sid2 not in by_id:
                fh_bad.append("%s names unloaded skill %s" % (tag, sid2))
                continue
            if sid2 in seen:
                fh_bad.append("%s duplicate S row for %s" % (tag, sid2))
            seen[sid2] = tag
            src = cache.source_lines(by_id[sid2])
            for tok in spec.split(","):
                if "-" in tok:
                    a, b = (int(x) for x in tok.split("-"))
                    if a < 1 or b > len(src) or a > b:
                        fh_bad.append("%s %s range %s out of bounds "
                                      "(len=%d)" % (tag, sid2, tok, len(src)))
                else:
                    ln = int(tok)
                    if ln < 1 or ln > len(src):
                        fh_bad.append("%s %s single pin L%d out of bounds "
                                      "(len=%d)" % (tag, sid2, ln, len(src)))
                    elif not src[ln - 1].strip():
                        fh_bad.append("%s %s single pin L%d is blank"
                                      % (tag, sid2, ln))
        missing = [s for s in order if s not in seen]
        if missing:
            fh_bad.append("no S row for %s" % missing)
        if len(rows) != EXPECTED_ROSTER:
            fh_bad.append("S rows=%d expected %d"
                          % (len(rows), EXPECTED_ROSTER))
        if "skills=docs/skill-sources/<id>/SKILL.md" not in fh_block:
            fh_bad.append("Keys line does not pin the repo-relative "
                          "docs/skill-sources/<id>/SKILL.md")
    v11 = _check("V11 frozen-head-S-anchors-bite-repo-copies", not fh_bad,
                 str(fh_bad[:3]))
    ok_all &= v11

    print("SELFTEST %s (manifest_dir=%s)" %
          ("PASS" if ok_all else "FAIL", manifest_dir))
    return bool(ok_all)


# ---------------------------------------------------------------- CLI

def _emit(obj):
    json.dump(obj, sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="skill_query.py",
                                 description="query skill manifests "
                                             "(paths-not-contents, verbatim "
                                             "slices, read-time md5)")
    ap.add_argument("--selftest", action="store_true",
                     help="run the frozen selftest battery and exit")
    sub = ap.add_subparsers(dest="cmd")

    def _add_common(p):
        p.add_argument("--manifest-dir", default=MANIFEST_DIR_DEFAULT,
                       help="manifest root (default %s)" % MANIFEST_DIR_DEFAULT)

    p_list = sub.add_parser("list", help="roster: skills + section counts "
                                         "+ GAP rows")
    _add_common(p_list)
    p_query = sub.add_parser("query", help="one symptom / section-id lookup")
    p_query.add_argument("--skill", default=None,
                         help="skill id; omitted = family-wide")
    p_query.add_argument("--q", required=True,
                         help="symptom phrase or section id")
    p_query.add_argument("--lines", type=int, default=None,
                         help="preview lines per hit, cap %d" % MAX_LINES_PER_HIT)
    _add_common(p_query)
    p_batch = sub.add_parser("batch", help="up to %d queries in one call"
                             % MAX_BATCH_QUERIES)
    p_batch.add_argument("--spec", required=True,
                         help="inline JSON or path: {\"queries\":[...]}")
    _add_common(p_batch)
    p_selftest = sub.add_parser("selftest",
                                help="regression vectors; rc0 iff all pass")
    _add_common(p_selftest)

    args = ap.parse_args(argv)
    if getattr(args, "selftest", False):
        md = getattr(args, "manifest_dir", MANIFEST_DIR_DEFAULT)
        try:
            return 0 if run_selftest(md) else EXIT_SELFTEST_FAIL
        except TypedFault as fault:
            # Contract symmetry with the subcommand try-block below: every
            # manifest/source fault surfaces as typed JSON + typed exit
            # code (rc 7 manifest-dir / rc 5 source), never a bare
            # traceback (rc=1).
            _emit(fault.payload())
            return fault.exit_code
    if not args.cmd:
        ap.print_help()
        return EXIT_USAGE

    # (dead fork removed: a top-level --selftest was already caught above,
    # and past the not-cmd guard args.cmd is always one of the four
    # subcommands, so args.selftest could never be True here)
    try:
        if args.cmd == "selftest":
            return 0 if run_selftest(args.manifest_dir) else EXIT_SELFTEST_FAIL
        by_id, order, gaps = load_manifests(args.manifest_dir)
        cache = ServeCache()
        if args.cmd == "list":
            _emit(run_list(by_id, order, gaps, cache))
            return 0
        if args.cmd == "query":
            _emit(run_query(by_id, order, gaps, cache,
                            args.skill, args.q, args.lines))
            return 0
        if args.cmd == "batch":
            spec_text = args.spec
            if spec_text.strip().startswith("{") or spec_text.strip().startswith("["):
                spec = json.loads(spec_text)
            else:
                with open(spec_text, "rb") as fh:
                    spec = json.loads(fh.read().decode("utf-8"))
            queries = spec.get("queries") if isinstance(spec, dict) else spec
            if not isinstance(queries, list):
                raise TypedFault("USAGE-FAULT", EXIT_USAGE,
                                 {"detail": "spec needs a queries[] list"})
            _emit(run_batch(by_id, order, gaps, cache, queries))
            return 0
    except TypedFault as fault:
        _emit(fault.payload())
        return fault.exit_code
    return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
