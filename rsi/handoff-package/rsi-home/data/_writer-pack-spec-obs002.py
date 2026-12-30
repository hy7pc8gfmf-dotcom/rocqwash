# -*- coding: utf-8 -*-
"""pack1-obs002 spec writer: byte-located verbatim-at-line evidence, zero hand-copy.

Reads five source volumes, byte-locates every evidence line, writes
data/pack-spec-obs002.json (spec top-level keys limited to the prm_pack
whitelist: chain/post_deltas/action/pre_state/evidence/evidence_md5/resolve).
Run: python -I data/_writer-pack-spec-obs002.py
Read-only over sources; the only write is the spec json.
"""
import hashlib
import json
import re

BASE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216"
SRC = {
    "gate7_log": BASE + "/work/logs_50003738686/Certification (shared body) _ Rocq 9.3 build + coqchk (single Live tree, cold build)/10_gate7 extraction execution (post-build, red-on-growth).txt",
    "mod_forensics": BASE + "/findings/mod-forensics-002.md",
    "pin_audit": BASE + "/findings/pin-audit-002.md",
    "watch_sib": BASE + "/findings/prm-feedback/watch-sib.json",
    "wave_order": BASE + "/findings/WAVE-ORDER-OBS-002.md",
}
OUT = BASE + "/data/pack-spec-obs002.json"


def load(logical):
    raw = open(SRC[logical], "rb").read()
    lines = raw.decode("utf-8", errors="replace").splitlines()
    segs = raw.split(b"\n")
    if segs and segs[-1] == b"":
        segs.pop()
    if len(segs) != len(lines):
        raise SystemExit("fail-loud: split mismatch in %s (%d vs %d)" % (logical, len(segs), len(lines)))
    offs = []
    o = 0
    for s in segs:
        offs.append(o)
        o += len(s) + 1
    return lines, offs, hashlib.md5(raw).hexdigest()


VOLS = {k: load(k) for k in SRC}
for k, (lines, offs, digest) in sorted(VOLS.items()):
    print("volume %-13s lines=%d md5=%s" % (k, len(lines), digest))


def ev(logical, n, note):
    lines, offs, _ = VOLS[logical]
    if not (1 <= n <= len(lines)):
        raise SystemExit("fail-loud: %s line %d out of range" % (logical, n))
    return {"file": logical, "line": n, "text": lines[n - 1],
            "byte_offset": offs[n - 1], "note": note}


evidence = []

# -- 1. six gate7 per-item red reading lines (byte-located by anchor regex) --
MODULES = [
    ("cwb_rs_balanced", 1430),
    ("leaf_splits_a", 1460),
    ("leaf_splits_b", 1461),
    ("leaf_splits_c", 1462),
    ("leaf_splits_d", 1463),
    ("R1_ProperWitnessBijection_draft", 1475),
]
glines, goffs, _ = VOLS["gate7_log"]
gtext_lines = glines
found = {}
for name, expect in MODULES:
    pat = re.compile(r"GATE7 \[\d+/\d+\] %s names=" % re.escape(name))
    hits = [i + 1 for i, ln in enumerate(gtext_lines) if pat.search(ln)]
    if len(hits) != 1:
        raise SystemExit("fail-loud: anchor %r matched %d lines (%r)" % (name, len(hits), hits))
    if hits[0] != expect:
        raise SystemExit("fail-loud: anchor %r at L%d, mod-forensics card says L%d" % (name, hits[0], expect))
    found[name] = hits[0]
    evidence.append(ev("gate7_log", hits[0],
                       "gate7 红行（读数形）·%s·born-clean 违规·magic 非零（锚自 mod-forensics-002 §三，字节重定位互证）" % name))

# -- 2. six gate7 RED-block born-clean violation verdict lines --
red_block = [i + 1 for i, ln in enumerate(gtext_lines) if "born-clean violation" in ln]
if len(red_block) != 6:
    raise SystemExit("fail-loud: born-clean violation lines = %r" % red_block)
for n in red_block:
    evidence.append(ev("gate7_log", n, "gate7 红行（RED 块判定形·NEW-module born-clean violation·L%d）" % n))
red_summary = [i + 1 for i, ln in enumerate(gtext_lines) if "GATE7-RED" in ln]
if len(red_summary) != 1:
    raise SystemExit("fail-loud: GATE7-RED summary lines = %r" % red_summary)
print("gate7 anchors: %s; born-clean L%s; GATE7-RED L%d" % (found, red_block, red_summary[0]))

# -- 3. six per-item root-cause verdict rows (mod-forensics-002.md 逐件判语表) --
MOD_ROWS = [
    (63, "cwb_rs_balanced"),
    (64, "leaf_splits_a"),
    (65, "leaf_splits_b"),
    (66, "leaf_splits_c"),
    (67, "leaf_splits_d"),
    (68, "R1_ProperWitnessBijection_draft"),
]
for n, name in MOD_ROWS:
    lines = VOLS["mod_forensics"][0]
    if name not in lines[n - 1]:
        raise SystemExit("fail-loud: mod_forensics L%d lacks %r" % (n, name))
    evidence.append(ev("mod_forensics", n, "逐件根因判语行·%s（mod-forensics-002 §四判语表·PRB3 同族病灶定谳）" % name))

# -- 4. pin-audit verdict line + three audit-criteria reading lines --
pin_lines = VOLS["pin_audit"][0]
if "PIN-AUDIT-002-VERDICT" not in pin_lines[2]:
    raise SystemExit("fail-loud: pin_audit L3 lacks verdict marker")
evidence.append(ev("pin_audit", 3, "pin 审计判定行（PIN-AUDIT-002-VERDICT·4/8 MATCH＋5 rendition-mismatch·零内容差）"))
for n, tag, note in [
    (90, "判据①", "watch 修法三判据读数行·判据①（gate 脚本 md5 红线·基线判定闸未动·判据须换 blob md5 基准面）"),
    (91, "判据②", "watch 修法三判据读数行·判据②（删件登记·零删除提交 PASS）"),
    (92, "判据③", "watch 修法三判据读数行·判据③（禁 roster 操纵·窗内无异常·全量对账 not-covered 如实登记）"),
]:
    if tag not in pin_lines[n - 1]:
        raise SystemExit("fail-loud: pin_audit L%d lacks %r" % (n, tag))
    evidence.append(ev("pin_audit", n, note))

# -- 5. watch-sib interim three-criteria reading line --
wsib_lines = VOLS["watch_sib"][0]
if '"verdict_semantics"' not in wsib_lines[37]:
    raise SystemExit("fail-loud: watch_sib L38 lacks verdict_semantics")
evidence.append(ev("watch_sib", 38, "watch 修法三判据读数行·watch-sib 中场读数（兄弟修复炉未落岸·三判据基线已备 10/10＋1463/1380 六件全在·cand-005 pending）"))

# -- 6. WAVE-ORDER dispatch-law line (clause O) --
wave_lines = VOLS["wave_order"][0]
if "first-lock-wins" not in wave_lines[5]:
    raise SystemExit("fail-loud: wave_order L6 lacks first-lock-wins")
evidence.append(ev("wave_order", 6, "WAVE-ORDER 派令律行（条款 O·first-lock-wins·本波零推送零抢跑零 mid-flight 干预）"))

spec = {
    "chain": {
        "chain_id": "SETCI-RSI-OBS-002",
        "chain_type": "setci-rsi-observation-verification",
        "step_no": 1,
        "round": 2,
        "step_id": "CP1-obs-pack",
        "step_kind": "observation-closeout",
    },
    "post_deltas": {"wound_closed": None, "gates_delta": None, "ledger_delta": None, "artifact_delta": None},
    "action": {
        "diff_hunks": [],
        "recipe_step_ref": "WAVE-ORDER-OBS-002.md 使命/验收（findings/WAVE-ORDER-OBS-002.md:3-7）",
        "auth_span": (
            "SETCI-RSI-OBS-002 CP1 observation-closeout pack. Claim under judgement: "
            "redrun #81 (run 50003738686, head 6908b474, conclusion failure) gate7-RED is a true content red - "
            "six NEW modules (cwb_rs_balanced 22, leaf_splits_a..d 2/3/3/6, R1_ProperWitnessBijection_draft 4; "
            "all rc=0 missing=0) born with extraction-face Obj.magic (born-clean zero-tolerance); "
            "per-item root cause = PRB3-family extraction-face disease: source faces carry zero poison across six "
            "channels (vm_cast_no_check / Obj.magic / Require Reals / Admitted-sorry / axioms / Prop heads), "
            "the poison is case-type Set carriers (match bool -> unit/Empty_set) and non-constructor proof terms "
            "(exact tt / lia chains) that make the extractor patch Obj.magic per carrier statement - splits family "
            "exact-tt counts reconcile 4/4 with magic 2/3/3/6; PRB3 precedent chain closed (weighted@5593717 7 magic "
            "-> sibling 8af5c2f RECAST Id-inductive-head + id_refl direct proofs -> run #81 reads weighted 0/0 = the "
            "prescription works); prescription = born-clean law-4a RECAST (inductive-head carriers, constructor direct "
            "proofs, keep the Set face, no Prop downgrade) with five prohibitions (no gate-script/baseline/order.txt "
            "touching, no baseline stock injection, no roster removal without registered deletion commit); "
            "pin audit verdict = PIN-AUDIT-002-VERDICT: pin-table 4/8 MATCH + 5 rendition-mismatch (all LF-STRIP-MATCH, "
            "zero content delta), origin gates zero-touch since mint-head 4297fe2, sibling zero gate-touch - the five "
            "contract pins sit on CRLF disk renditions, so watch must judge against the recorded origin blob md5 "
            "baseline, never against the CRLF pins (permanent false red); watch fix-audit three criteria baselines "
            "recorded (c1 gate-pin redline baseline = measurements[].origin_blob_md5, c2 deletion-registered PASS "
            "zero deletion commits, c3 no roster manipulation in-window, full order.txt/_CoqProject reconciliation "
            "not-covered honestly registered); sibling fix IN FLIGHT - main head still 6908b474, zero new Set CI main "
            "furnace at the watch interim round (interim verdict=pending, polling continues, 95s interval / 125s "
            "backoff / 60-round cap), cand-005 pending expires 2026-12-24; two GAP tickets ride the pack "
            "(GAP-[PA002]-1 CRLF rendition pin defect incl. GAP-[MF002]-1 errata, GAP-[PA002]-2 baseline json unpinned "
            "fake-green wash channel, baseline md5 bad5d73a recorded). keep/discard is NOT claimed by this pack - "
            "per the attach-to-PRM law it belongs to the blind judge / wave owner; post_deltas stay null so "
            "claimed_outcome=no-advance-claimed (mechanical L0 route)."
        ),
    },
    "pre_state": {"wave": "SETCI-RSI-OBS-002", "mint_date": "2026-12-17", "set_head_at_mint": "6908b474"},
    "evidence": evidence,
    "evidence_md5": [{"file": k, "md5": VOLS[k][2]} for k in SRC],
    "resolve": {k: SRC[k] for k in SRC},
}

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
raw = open(OUT, "rb").read()
print("evidence entries=%d; volumes pinned=%d" % (len(evidence), len(SRC)))
print("spec bytes=%d md5=%s" % (len(raw), hashlib.md5(raw).hexdigest()))
