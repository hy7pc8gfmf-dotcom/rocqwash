#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prm_ci_knowledge.py - CI knowledge query face (schema rocqwash-ci-knowledge-query/1).

Purpose.  One deterministic query face over the CI knowledge canon: a symptom
  (plus optional phase/gate/id filters) is matched against the canon records
  and each hit is emitted as one JSON line carrying id/kind/symptom/fix/gate/
  phase/crosswalk/anchors/source.  The canon (schema rocqwash-ci-knowledge/1,
  docs/ci-knowledge/ci-knowledge.json) is the constraint+gate+technique+fix
  distillate of the CI verdict cards (D:/CI/cards) and the cw-ci-sop taboo/
  precedent sections; this face only points at that canon - every hit carries
  its source card and first-hand anchors (furnace run / commit), the canon
  text itself is never copied here.  Pure matching core: the same query bytes
  over the same canon bytes always yield the same output bytes; no network,
  no subprocess, no state.

Interface.  `prm_ci_knowledge.py --symptom <text> [--phase PH00-PH05]
  [--gate <gate axis>] [--id CI-K-*] [--limit N] [--out P] [--knowledge FILE]
  | --selftest`.  --symptom and --selftest are the two contract faces: at
  least one is required (missing both is a usage error); --selftest takes
  precedence when both are given.  --phase freezes PH00-PH05 (the canon
  currently occupies PH01-PH04; unoccupied phases answer zero hits - data,
  not error).  --gate freezes the canon gate axis verbatim (gate1-gate7 plus
  DEP-PRECHECK/BUILD/S1/CERT; gate3/gate5 are in-vocab but unfilled per the
  canon gates_unfilled - zero hits is the honest answer), matching a hit
  whose primary gate equals it OR whose crosswalk list joins it.  --id is an
  exact id filter, --limit caps the ranked result.  Output: zero or more JSON
  lines, each stamped with this schema, printed to stdout and written
  byte-identical to --out when given (zero hits is data: rc0 with empty
  output and an empty --out file).

Canon shape.  The knowledge document is the canon object: schema pinned to
  "rocqwash-ci-knowledge/1" (a schema bump reds until this face is re-audited)
  and four category arrays - pathology (病型→修法), precedents (判例律),
  taboos (禁忌约束), calibration_canon (校准正典).  The category maps to the
  output kind by a frozen table: pathology->fix, precedents->gate,
  taboos->constraint, calibration_canon->technique.  Every record requires:
  id (CI-K- prefix), name (non-empty), phase (PH00-PH05), anchors object with
  card (source path) and baseline (non-empty strings) plus optional
  furnace_runs/commits (string lists) and line (int); pathology records also
  require a non-empty symptom string list and fix; the other categories
  require law.  Optional per record: gate (null or an axis name), refs
  (string list, carried inside the anchors bag), crosswalk (axis names the
  record additionally protects - the gate-crosswalk join axis), keywords
  (extra match-only strings).  Any bad record reds the whole query - a
  partial result set over a broken canon is never emitted.

Matching.  The symptom text is split on whitespace into terms; a record hits
  when at least one term occurs (case-insensitive substring) in its symptom
  line (name, plus the symptom list for pathology), fix/law, or keywords;
  hits rank by distinct matched terms descending, ties by id ascending - a
  total order, so the output bytes are stable.  A query with no matching term
  returns zero lines (still rc0).

Dependencies.  Python 3 standard library only; zero network; zero subprocess.

Evidence.  --selftest walks a frozen in-process canon fixture (it never reads
  the default knowledge path, so it passes regardless of canon state): the
  freeze check on every frozen vocabulary constant; match determinism (frozen
  ranking order, payload key order, rerun identity); phase and gate filters
  including an unfilled gate answering zero at rc0; the crosswalk join (a
  record with no primary gate reached through its crosswalk gates); zero-hit
  stays rc0 with an empty --out; every malformed canon face (unparseable
  file, array top level, missing category, wrong schema pin, missing file,
  record not an object, wrong id prefix, empty name, pathology without
  symptom list or fix, precedent without law, unknown phase/gate, anchors
  not an object, anchors without card/baseline, bad line type, crosswalk
  name outside the axis, empty symptom string) is rc9, names the record on
  stderr, and writes no out; the CLI end-to-end through main() and the usage
  face rc2 (missing --symptom, unknown --gate/--phase choices, negative
  --limit); and byte determinism across reruns (stdout == out-file bytes
  across two runs).

Exit-codes.  0 query answered (zero hits is data, never an error); 9 the
  knowledge file is unreadable or a record is bad - every offender is named
  on stderr and no out is written (fail loud, never a partial answer); 2
  usage error.
"""
# Design notes (outside the five-field block):
#
# Data-face law.  A query that matches nothing is an answer, not an error:
#   zero lines at rc0 with an empty --out file, exactly as a route is data
#   (prm_route) and a false green is calibration data (prm_score).  Only an
#   unreadable canon or a bad record is red - and then nothing is emitted,
#   because a partial answer over a broken canon would be a lie.  An unfilled
#   gate or phase (gate3/gate5 today) answers zero for the same reason: the
#   canon registers them as unfilled, so zero is the true answer.
#
# Category->kind map.  kind is the canon category face, mapped by a frozen
#   table: a pathology row is a 病型→修法 pair (fix), a precedent is a gate
#   判例律 (gate), a taboo is a 禁忌约束 (constraint), a calibration row is
#   校准正典 (technique).  The map is constant and total over the four
#   categories; per-record kind re-labeling is not this face's invention to
#   make.
#
# Schema pin.  The canon schema (rocqwash-ci-knowledge/1) is a named
#   constant: a bumped canon reds the query visibly instead of being
#   misparsed silently - the same fail-loud choice as a pinned rubric
#   version.
#
# Anchors discipline.  Every record carries first-hand anchors (furnace runs,
#   commits, baseline, card, line) and the card path is the emitted source;
#   the face validates their shape, never their content - the content is the
#   canon's responsibility.  refs travel inside the anchors bag so the output
#   line keeps the frozen ten-key shape.
#
# Crosswalk join.  The gate axis is two-sided: the primary gate a verdict was
#   issued under, plus the record-carried crosswalk list of gates the same
#   knowledge protects (the ci-gate-crosswalk bridge axis).  --gate accepts
#   either side, so a law with no primary gate (a pre-push rule, a landing
#   step) is still reachable from the gate axis once the canon carries the
#   crosswalk data; today the canon carries none, so joins answer empty and
#   the mechanics stay frozen and tested.
#
# Phase axis.  PH00 workflow step-zero injection, PH01 pre-push/pre-landing
#   supply, PH02 compile-loop pathology, PH03 gate audit, PH04 certification
#   close and reflow, PH05 reserved.  The canon currently occupies PH01-PH04;
#   the face freezes the wider axis the contract names, and an unoccupied
#   phase answers zero - data, not error.
#
# Independence.  --selftest runs on an inline frozen canon fixture and never
#   opens the default knowledge path, so the face self-verifies regardless of
#   docs/ci-knowledge/ci-knowledge.json state.

import argparse
import contextlib
import io
import json
import os
import sys
import tempfile

SCHEMA = "rocqwash-ci-knowledge-query/1"
DEFAULT_KNOWLEDGE = "docs/ci-knowledge/ci-knowledge.json"
CANON_SCHEMA = "rocqwash-ci-knowledge/1"
CATEGORY_KEYS = ("pathology", "precedents", "taboos", "calibration_canon")
CATEGORY_KINDS = {
    "pathology": "fix",
    "precedents": "gate",
    "taboos": "constraint",
    "calibration_canon": "technique",
}
PHASES = ("PH00", "PH01", "PH02", "PH03", "PH04", "PH05")
GATES = ("DEP-PRECHECK", "BUILD", "S1", "gate1", "gate2", "gate3", "gate4",
         "gate5", "gate6", "gate7", "CERT")
KINDS = ("constraint", "gate", "technique", "fix")
ID_PREFIX = "CI-K-"


class KnowledgeRed(Exception):
    def __init__(self, messages):
        super().__init__("; ".join(messages))
        self.messages = messages


def _is_text(value):
    return isinstance(value, str) and value.strip() != ""


def _validate_entry(rec, index, category):
    """Pure record check. Returns (normalized_entry, messages); messages is
    non-empty exactly when the record is bad."""
    msgs = []
    if not isinstance(rec, dict):
        return None, ["record %d [%s]: not a json object" % (index, category)]
    tag = " (id %s)" % rec["id"] if _is_text(rec.get("id")) else ""
    head = "record %d%s [%s]" % (index, tag, category)

    def need(cond, what):
        if not cond:
            msgs.append("%s: %s" % (head, what))

    need(_is_text(rec.get("id")) and rec["id"].startswith(ID_PREFIX),
         "id must be a non-empty string with the %s prefix" % ID_PREFIX)
    need(_is_text(rec.get("name")), "name must be a non-empty string")
    refs = rec.get("refs")
    need(refs is None or (isinstance(refs, list) and all(_is_text(r) for r in refs)),
         "refs must be a list of strings")
    crosswalk = rec.get("crosswalk")
    need(crosswalk is None or (isinstance(crosswalk, list)
                               and all(isinstance(g, str) and g in GATES for g in crosswalk)),
         "crosswalk must be a list of gate-axis names (%s)" % ", ".join(GATES))
    keywords = rec.get("keywords")
    need(keywords is None or (isinstance(keywords, list)
                              and all(isinstance(k, str) for k in keywords)),
         "keywords must be a list of strings")
    gate = rec.get("gate")
    need(gate is None or (isinstance(gate, str) and gate in GATES),
         "gate must be null or a gate-axis name (%s)" % ", ".join(GATES))
    need(rec.get("phase") in PHASES,
         "phase must be one of %s" % ", ".join(PHASES))
    anchors = rec.get("anchors")
    need(isinstance(anchors, dict), "anchors must be a json object")
    if isinstance(anchors, dict):
        need(_is_text(anchors.get("card")),
             "anchors.card must be a non-empty string (source path)")
        need(_is_text(anchors.get("baseline")),
             "anchors.baseline must be a non-empty string")
        for key in ("furnace_runs", "commits"):
            val = anchors.get(key)
            need(val is None or (isinstance(val, list)
                                 and all(isinstance(a, str) for a in val)),
                 "anchors.%s must be a list of strings" % key)
        need(anchors.get("line") is None or isinstance(anchors.get("line"), int),
             "anchors.line must be an int")
    if category == "pathology":
        symptom = rec.get("symptom")
        need(isinstance(symptom, list) and len(symptom) >= 1
             and all(_is_text(s) for s in symptom),
             "pathology symptom must be a non-empty list of strings")
        need(_is_text(rec.get("fix")), "pathology fix must be a non-empty string")
        if not msgs:
            symptom_text = rec["name"] + "：" + "；".join(symptom)
            fix_text = rec["fix"]
    else:
        need(_is_text(rec.get("law")), "%s law must be a non-empty string" % category)
        if not msgs:
            symptom_text = rec["name"]
            fix_text = rec["law"]
    if msgs:
        return None, msgs
    norm_anchors = {
        "furnace_runs": list(anchors.get("furnace_runs") or []),
        "commits": list(anchors.get("commits") or []),
        "baseline": anchors["baseline"],
        "card": anchors["card"],
    }
    if anchors.get("line") is not None:
        norm_anchors["line"] = anchors["line"]
    if refs:
        norm_anchors["refs"] = list(refs)
    entry = {
        "id": rec["id"],
        "kind": CATEGORY_KINDS[category],
        "symptom": symptom_text,
        "fix": fix_text,
        "gate": gate,
        "phase": rec["phase"],
        "crosswalk": list(crosswalk) if crosswalk else [],
        "anchors": norm_anchors,
        "source": anchors["card"],
        "keywords": [k for k in (keywords or [])],
    }
    return entry, []


def load_entries(raw):
    """Pure. Validate a parsed canon document; return the normalized entries
    or raise KnowledgeRed with every offender named."""
    if not isinstance(raw, dict):
        raise KnowledgeRed(["knowledge: top level must be the canon object "
                            "(schema %s) with category arrays" % CANON_SCHEMA])
    if raw.get("schema") != CANON_SCHEMA:
        raise KnowledgeRed(["knowledge: schema %r is not %s - re-audit this "
                            "face before reading a bumped canon"
                            % (raw.get("schema"), CANON_SCHEMA)])
    msgs = []
    entries = []
    for category in CATEGORY_KEYS:
        records = raw.get(category)
        if not isinstance(records, list):
            msgs.append("knowledge: category %s must be a json array (got %s)"
                        % (category, type(records).__name__))
            continue
        for i, rec in enumerate(records, 1):
            entry, emsgs = _validate_entry(rec, i, category)
            msgs.extend(emsgs)
            if not emsgs:
                entries.append(entry)
    if msgs:
        raise KnowledgeRed(msgs)
    return entries


def _tokens(text):
    return [t.lower() for t in text.split() if t]


def _haystack(entry):
    return " ".join([entry["symptom"], entry["fix"]] + entry["keywords"]).lower()


def rank_entries(entries, symptom, phase=None, gate=None, entry_id=None):
    """Pure filter+rank. A record must pass every given filter and match at
    least one query term; hits sort by matched terms descending then id
    ascending - a total order, so the output bytes are stable."""
    tokens = _tokens(symptom)
    hits = []
    for entry in entries:
        if phase is not None and entry["phase"] != phase:
            continue
        if entry_id is not None and entry["id"] != entry_id:
            continue
        if gate is not None and entry["gate"] != gate and gate not in entry["crosswalk"]:
            continue
        hay = _haystack(entry)
        score = sum(1 for t in tokens if t in hay)
        if score == 0:
            continue
        hits.append((score, entry))
    hits.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return [entry for _, entry in hits]


def render(entry):
    """One output payload in frozen key order (byte determinism)."""
    return {
        "schema": SCHEMA,
        "id": entry["id"],
        "kind": entry["kind"],
        "symptom": entry["symptom"],
        "fix": entry["fix"],
        "gate": entry["gate"],
        "phase": entry["phase"],
        "crosswalk": list(entry["crosswalk"]),
        "anchors": entry["anchors"],
        "source": entry["source"],
    }


def query(entries, symptom, phase=None, gate=None, entry_id=None, limit=None):
    """Pure pipeline: filter+rank then render; --limit caps the result."""
    hits = rank_entries(entries, symptom, phase, gate, entry_id)
    if limit is not None:
        hits = hits[:limit]
    return [render(e) for e in hits]


def _red_fail(messages):
    for m in messages:
        sys.stderr.write("KNOWLEDGE-RED: " + m + "\n")
    sys.stderr.write("no output written (fail loud)\n")
    return 9


def run(knowledge_path, symptom, phase=None, gate=None, entry_id=None,
        limit=None, out_path=None):
    """IO shell: read the canon, answer through the pure core, write the same
    bytes to stdout and --out. rc 0/9; never a partial answer."""
    try:
        with open(knowledge_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except (OSError, ValueError) as exc:
        sys.stderr.write("knowledge unreadable: %s\n" % exc)
        sys.stderr.write("no output written (fail loud)\n")
        return 9
    try:
        entries = load_entries(raw)
    except KnowledgeRed as red:
        return _red_fail(red.messages)
    text = "".join(json.dumps(p, ensure_ascii=False) + "\n"
                   for p in query(entries, symptom, phase, gate, entry_id, limit))
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    sys.stdout.write(text)
    return 0


def _anchor(card, line, runs=(), commits=(), baseline="0914145/run 49064485420"):
    """Fixture helper: one canon-style anchors object."""
    a = {
        "furnace_runs": list(runs),
        "commits": list(commits),
        "baseline": baseline,
        "card": card,
        "line": line,
    }
    return a


SELFTEST_KNOWLEDGE = {
    "schema": CANON_SCHEMA,
    "id": "selftest-canon",
    "title": "frozen selftest canon (inline; this face never reads the default path here)",
    "pathology": [
        {"id": "CI-K-P01", "name": "plain-rewrite 咬 Qeq 引理（Qeq＝Z 层等式定义病根族）",
         "symptom": ["plain rewrite H 按 delta 展开的 Z 子式搜索目标·任何 Q 层目标必空",
                     "报 Found no subterm matching (Qnum ... * QDen ...)%Z"],
         "fix": "setoid_rewrite 走集合体；或 unfold Qle, inject_Z 后纯 Z 层 lia/exact",
         "gate": "BUILD", "phase": "PH02",
         "anchors": _anchor("D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md", 16)},
        {"id": "CI-K-P13", "name": "gate4 词面含 ISO 破折日期戳",
         "symptom": ["gate4 词面含 ISO 破折日期戳（2026-12-13 破折形）",
                     "系八位禁忌 20 词面之外的新同落禁忌形态"],
         "fix": "改八位规范形 20261213——.v 词面日期一律八位形",
         "gate": "gate4", "phase": "PH03",
         "anchors": _anchor("D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md", 28,
                            runs=["49063764278", "49064485420"], commits=["5e985ab", "0914145"]),
         "refs": ["D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md:47（炉十一 gate4 ISO FAIL）"]},
    ],
    "precedents": [
        {"id": "CI-K-J01", "name": "gate1 毒词 import 面律",
         "law": "Lra≠Lqa 一字差——Lra 拖经典实数层＝毒词，Lqa 方是 Q 层 lra 正源；"
                "零 lra 调用的文件也不豁免（import 词面即入屏）；born-clean 词面巡检必含 Require 面",
         "gate": "gate1", "phase": "PH03",
         "anchors": _anchor("D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md", 32,
                            runs=["48748313199"], commits=["bfdcefd"])},
        {"id": "CI-K-W01", "name": "DEP-PRECHECK 闭包预检法",
         "law": "供给推岸漏依赖件本体＝coqdep 预检第一步即毙——推前本地递归闭包走查"
                "（python glob＋正则·源优先序）零缺才准推；carriers 链 7 层深全闭包落岸方放行",
         "gate": "DEP-PRECHECK", "phase": "PH01",
         "anchors": _anchor("D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md", 51,
                            runs=["49014783946", "49064485420"], commits=["6842d85", "9d3535c"])},
        {"id": "CI-K-W08", "name": "gate7 分档帽对重闭包模块过紧→显式长帽重读",
         "law": "分档正形 240s/600s 对 carriers 链 7 层级重闭包模块过紧——显式 --timeout 900 重读"
                "（脚本 docstring：explicit --timeout honored verbatim）",
         "gate": "gate7", "phase": "PH03",
         "anchors": _anchor("D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md", 58,
                            runs=["49064485420"], commits=["0914145"])},
    ],
    "taboos": [
        {"id": "CI-K-T22", "ref": "cw-ci-sop §4 禁忌 22", "name": "跨线交付前置机检四闸律",
         "law": "凡跨仓/跨沙箱交付面（外发包/移植批/rolling 汇交）·四道机检闸（gate4ext 注释面/"
                "gate6 语句面/coqdep 全树递归扫/gate7 提取面）必须在目标仓现役脚本上预跑全绿；"
                "沙箱侧闸结果不得替代目标仓闸",
         "phase": "PH01", "crosswalk": ["gate4", "gate6", "gate7"],
         "anchors": _anchor("C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md", 288,
                            runs=["run#41"])},
        {"id": "CI-K-T23", "ref": "cw-ci-sop §4 禁忌 23", "name": "模块退役双册同步律",
         "law": "模块退役（归档/删除 .v）必须同提交删 order.txt 行＋_CoqProject 裸基名行——"
                "注册行残留＝BUILD-FAIL 在编译循环收官步引爆",
         "gate": "BUILD", "phase": "PH02",
         "anchors": _anchor("C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md", 289,
                            runs=["48755887662"], commits=["72d9c38"])},
    ],
    "calibration_canon": [
        {"id": "CI-K-C02", "name": "coqchk -norec 车道化",
         "law": "-admit 全树名单 argv 必越 Windows 32K CreateProcess 帽→-norec ~3.5K/道换岸；"
                "换岸副作用＝stdlib 实检转 admit→CONTEXT SUMMARY Axioms 段 260 点名→gate2 DIRTY",
         "gate": "gate2", "phase": "PH03",
         "anchors": _anchor("D:/CI/CI_Set.md", 42,
                            runs=["48805461437", "48909423361"], commits=["38b90d2"])},
        {"id": "CI-K-C06", "name": "绿判收官三要素",
         "law": "run 号＋conclusion＋COQCHK_ALL_PASS 三要素齐方判绿（conclusion 不可单凭轻信）；"
                "红判先分内容红/尾部红再落刀",
         "gate": "CERT", "phase": "PH04",
         "anchors": _anchor("D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md", 36,
                            runs=["48909423361", "49064485420"], commits=["88c7837", "0914145"])},
    ],
}


def _write_json(path, obj):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False)


def _selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        if not cond:
            ok = False
            sys.stderr.write("SELFTEST RED: %s %s\n" % (name, detail))

    work = tempfile.mkdtemp(prefix="prm_ci_knowledge_selftest_")

    # V0 frozen vocabulary: the contract words are module constants, verbatim.
    check("V0 schema", SCHEMA == "rocqwash-ci-knowledge-query/1", SCHEMA)
    check("V0 canon schema pin", CANON_SCHEMA == "rocqwash-ci-knowledge/1", CANON_SCHEMA)
    check("V0 categories", CATEGORY_KEYS == ("pathology", "precedents", "taboos",
                                             "calibration_canon"), str(CATEGORY_KEYS))
    check("V0 category kinds", CATEGORY_KINDS == {"pathology": "fix", "precedents": "gate",
                                                  "taboos": "constraint",
                                                  "calibration_canon": "technique"},
          str(CATEGORY_KINDS))
    check("V0 phases", PHASES == ("PH00", "PH01", "PH02", "PH03", "PH04", "PH05"), str(PHASES))
    check("V0 gates", GATES == ("DEP-PRECHECK", "BUILD", "S1", "gate1", "gate2", "gate3",
                                "gate4", "gate5", "gate6", "gate7", "CERT"), str(GATES))
    check("V0 kinds", KINDS == ("constraint", "gate", "technique", "fix"), str(KINDS))
    check("V0 default path", DEFAULT_KNOWLEDGE == "docs/ci-knowledge/ci-knowledge.json", DEFAULT_KNOWLEDGE)
    check("V0 id prefix", ID_PREFIX == "CI-K-", ID_PREFIX)

    # V1 match determinism: frozen ranking (score desc, id asc), fixed payload
    # key order, rerun identity.
    path = os.path.join(work, "knowledge.json")
    _write_json(path, SELFTEST_KNOWLEDGE)
    entries = load_entries(json.loads(json.dumps(SELFTEST_KNOWLEDGE)))
    check("V1 fixture count", len(entries) == 9, str(len(entries)))
    q1 = query(entries, "词面 巡检")
    ids1 = [e["id"] for e in q1]
    check("V1 rank order", ids1 == ["CI-K-J01", "CI-K-P13"], str(ids1))
    q1b = query(entries, "词面 巡检")
    check("V1 rerun identical",
          json.dumps(q1, ensure_ascii=False) == json.dumps(q1b, ensure_ascii=False))
    keys = list(q1[0].keys()) if q1 else []
    check("V1 payload keys",
          keys == ["schema", "id", "kind", "symptom", "fix", "gate", "phase",
                   "crosswalk", "anchors", "source"],
          str(keys))
    check("V1 schema stamp", all(e["schema"] == SCHEMA for e in q1))
    kinds = dict((e["id"], e["kind"]) for e in query(entries, "词面 巡检 闭包 四闸 三要素 timeout 分档 退役 norec 绿判 Qeq ISO 毒词"))
    check("V1 kind map", kinds.get("CI-K-P01") == "fix" and kinds.get("CI-K-J01") == "gate"
          and kinds.get("CI-K-T23") == "constraint" and kinds.get("CI-K-C02") == "technique",
          str(kinds))

    # V2 phase filter; unoccupied phase answers zero (data, not error).
    ids2 = [e["id"] for e in query(entries, "闭包 交付", phase="PH01")]
    check("V2 phase PH01", ids2 == ["CI-K-T22", "CI-K-W01"], str(ids2))
    check("V2 phase PH00 empty", query(entries, "闭包 交付", phase="PH00") == [])

    # V3 gate filter and the crosswalk join: a record with no primary gate is
    # reached through its crosswalk gates; unfilled gate3 answers zero at rc0.
    ids3 = [e["id"] for e in query(entries, "timeout 900", gate="gate7")]
    check("V3 gate7 primary", ids3 == ["CI-K-W08"], str(ids3))
    xw6 = [e["id"] for e in query(entries, "四闸 预跑 沙箱", gate="gate6")]
    check("V3 crosswalk gate6", xw6 == ["CI-K-T22"], str(xw6))
    xw4 = [e["id"] for e in query(entries, "四闸 预跑 沙箱", gate="gate4")]
    check("V3 crosswalk gate4", xw4 == ["CI-K-T22"], str(xw4))
    check("V3 crosswalk negative", query(entries, "词面", gate="gate6") == [])
    check("V3 unfilled gate3 zero", query(entries, "x", gate="gate3") == [])

    # V4 zero-hit stays data; id filter composes; limit caps the ranked result.
    check("V4 zero-hit", query(entries, "zzz_nomatch_zzz") == [])
    one = [e["id"] for e in query(entries, "三要素", entry_id="CI-K-C06")]
    check("V4 id filter", one == ["CI-K-C06"], str(one))
    check("V4 id misses", query(entries, "三要素", entry_id="CI-K-W01") == [])
    lim = [e["id"] for e in query(entries, "词面 巡检", limit=1)]
    check("V4 limit 1", lim == ["CI-K-J01"], str(lim))
    check("V4 limit 0", query(entries, "词面 巡检", limit=0) == [])

    # V5 CLI end-to-end through run() + byte determinism: two reruns give the
    # same stdout bytes and the same out-file bytes, and stdout mirrors out.
    out_a = os.path.join(work, "a.jsonl")
    out_b = os.path.join(work, "b.jsonl")
    buf_a, buf_b = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf_a):
        rc_a = run(path, "词面 巡检", out_path=out_a)
    with contextlib.redirect_stdout(buf_b):
        rc_b = run(path, "词面 巡检", out_path=out_b)
    check("V5 rc", rc_a == 0 and rc_b == 0, "rc=%s/%s" % (rc_a, rc_b))
    a_bytes = open(out_a, "rb").read()
    check("V5 byte determinism", a_bytes == open(out_b, "rb").read(), "out files differ")
    check("V5 stdout mirror", a_bytes == buf_a.getvalue().encode("utf-8"), "stdout != out")
    check("V5 stdout rerun", buf_a.getvalue() == buf_b.getvalue())
    lines = a_bytes.decode("utf-8").splitlines()
    check("V5 line count", len(lines) == 2, str(len(lines)))
    first = json.loads(lines[0]) if lines else {}
    check("V5 payload", first.get("id") == "CI-K-J01" and first.get("schema") == SCHEMA)
    check("V5 anchors bag", first.get("source") == "D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md"
          and first["anchors"]["furnace_runs"] == ["48748313199"], str(first.get("anchors")))
    out_z = os.path.join(work, "z.jsonl")
    with contextlib.redirect_stdout(io.StringIO()):
        rc_z = run(path, "zzz_nomatch_zzz", out_path=out_z)
    check("V5 zero-hit rc0", rc_z == 0, "rc=%s" % rc_z)
    check("V5 zero-hit empty out", os.path.isfile(out_z) and open(out_z, "rb").read() == b"")

    # V6 red faces: every malformed canon document is rc9, names the offender
    # on stderr, and writes no out.
    good_anchors = '"anchors": {"furnace_runs": [], "commits": [], "baseline": "b", "card": "c.md", "line": 1}'
    red_cases = [
        ("V6a unparseable", None, "{oops"),
        ("V6b top array", None, '[{"id": "CI-K-X"}]'),
        ("V6c missing category", None, '{"schema": "%s", "pathology": [], "precedents": [], '
                                       '"taboos": []}' % CANON_SCHEMA),
        ("V6d schema pin", None, '{"schema": "rocqwash-ci-knowledge/2", "pathology": [], '
                                 '"precedents": [], "taboos": [], "calibration_canon": []}'),
        ("V6e record not object", "pathology", "[5]"),
        ("V6f id prefix", "pathology",
         '[{"id": "E-CI-X", "name": "n", "symptom": ["s"], "fix": "f", "phase": "PH02", %s}]' % good_anchors),
        ("V6g pathology fix missing", "pathology",
         '[{"id": "CI-K-X", "name": "n", "symptom": ["s"], "phase": "PH02", %s}]' % good_anchors),
        ("V6h symptom not list", "pathology",
         '[{"id": "CI-K-X", "name": "n", "symptom": "s", "fix": "f", "phase": "PH02", %s}]' % good_anchors),
        ("V6i law missing", "precedents",
         '[{"id": "CI-K-X", "name": "n", "phase": "PH01", %s}]' % good_anchors),
        ("V6j bad phase", "taboos",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "phase": "PH9", %s}]' % good_anchors),
        ("V6k bad gate", "calibration_canon",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "gate": "gate8", "phase": "PH03", %s}]' % good_anchors),
        ("V6l anchors not object", "taboos",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "phase": "PH02", "anchors": "x"}]'),
        ("V6m anchors no card", "taboos",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "phase": "PH02", '
         '"anchors": {"baseline": "b"}}]'),
        ("V6n bad line type", "taboos",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "phase": "PH02", '
         '"anchors": {"baseline": "b", "card": "c.md", "line": "1"}}]'),
        ("V6o bad crosswalk", "taboos",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "phase": "PH01", "crosswalk": ["gate99"], %s}]' % good_anchors),
        ("V6p empty name", "precedents",
         '[{"id": "CI-K-X", "name": "", "law": "l", "phase": "PH01", %s}]' % good_anchors),
        ("V6q bad refs", "precedents",
         '[{"id": "CI-K-X", "name": "n", "law": "l", "phase": "PH01", "refs": [7], %s}]' % good_anchors),
    ]
    for name, category, body in red_cases:
        rpath = os.path.join(work, name.split()[0].lower() + ".json")
        if category is None:
            doc = body
        else:
            doc = json.dumps({"schema": CANON_SCHEMA, category: json.loads(body),
                              **{c: [] for c in CATEGORY_KEYS if c != category}},
                             ensure_ascii=False)
        with open(rpath, "w", encoding="utf-8", newline="\n") as f:
            f.write(doc)
        rout = rpath + ".out"
        err = io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            rc = run(rpath, "s", out_path=rout)
        check(name + " rc9", rc == 9, "rc=%s" % rc)
        check(name + " named",
              "KNOWLEDGE-RED" in err.getvalue() or "knowledge unreadable" in err.getvalue(),
              err.getvalue())
        check(name + " no out", not os.path.isfile(rout))
    miss_out = os.path.join(work, "miss.json.out")
    err = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        rc = run(os.path.join(work, "nope.json"), "s", out_path=miss_out)
    check("V6r missing file rc9", rc == 9, "rc=%s" % rc)
    check("V6r named", "knowledge unreadable" in err.getvalue(), err.getvalue())
    check("V6r no out", not os.path.isfile(miss_out))

    # V7 CLI usage face through main(): rc2 on missing --symptom, unknown
    # choices, negative --limit; plus one happy end-to-end through main().
    usage_argvs = [
        [],
        ["--knowledge", path],
        ["--symptom", "x", "--gate", "gate9"],
        ["--symptom", "x", "--phase", "PH9"],
        ["--symptom", "x", "--limit", "-1"],
    ]
    for argv in usage_argvs:
        err = io.StringIO()
        try:
            with contextlib.redirect_stderr(err):
                main(list(argv))
            check("V7 usage %s" % (argv or ["<none>"]), False, "no SystemExit")
        except SystemExit as exc:
            check("V7 usage %s" % (argv or ["<none>"]), exc.code == 2, "code=%s" % exc.code)
    out_m = os.path.join(work, "m.jsonl")
    buf_m = io.StringIO()
    with contextlib.redirect_stdout(buf_m):
        rc_m = main(["--symptom", "词面 巡检", "--knowledge", path, "--out", out_m, "--limit", "1"])
    m_lines = open(out_m, encoding="utf-8").read().splitlines() if os.path.isfile(out_m) else []
    check("V7 cli e2e", rc_m == 0 and len(m_lines) == 1, "rc=%s lines=%s" % (rc_m, len(m_lines)))

    print("prm_ci_knowledge selftest:", "PASS" if ok else "RED")
    return 0 if ok else 1


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(
        description="CI knowledge query face (symptom/phase -> constraints, gates, techniques, fixes)")
    parser.add_argument("--symptom", help="symptom text to match (required unless --selftest)")
    parser.add_argument("--phase", choices=PHASES, help="filter by workflow phase (PH00-PH05)")
    parser.add_argument("--gate", choices=GATES,
                        help="filter by gate axis: primary gate or crosswalk join")
    parser.add_argument("--id", dest="entry_id", help="exact knowledge id filter (CI-K-*)")
    parser.add_argument("--limit", type=int, help="cap the number of returned lines (>=0)")
    parser.add_argument("--out", help="additionally write the query json lines to this path")
    parser.add_argument("--knowledge", default=DEFAULT_KNOWLEDGE,
                        help="knowledge canon json file (default docs/ci-knowledge/ci-knowledge.json)")
    parser.add_argument("--selftest", action="store_true",
                        help="run the frozen vector group in-process and exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return _selftest()
    if not args.symptom:
        parser.error("--symptom is required unless --selftest")
    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be >= 0")
    return run(args.knowledge, args.symptom, args.phase, args.gate,
               args.entry_id, args.limit, args.out)


if __name__ == "__main__":
    sys.exit(main())
