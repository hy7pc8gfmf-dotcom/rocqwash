# -*- coding: utf-8 -*-
"""pack1-obs001 spec writer (SETCI-RSI-OBS-001 CP1).

Evidence is extracted verbatim-at-line from the source volumes by byte-level
parsing -- the evidence text is never hand-typed. For every evidence row the
writer locates the line's byte offset, asserts a caller-declared anchor
substring (short ASCII fragment, wrong-line => red exit), and computes the
source md5. The only write is data/pack-spec-obs001.json; sources are read
only. Stdlib only; run as: python -I <this file>.
"""
import hashlib
import json
import sys

BASE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216"

SOURCES = {
    "cand_002":   BASE + "/candidates/cand-002-gate5-selfhit-77.json",
    "watch_obs":  BASE + "/findings/watch-obs-77.md",
    "doc_obs":    BASE + "/findings/doc-obs.md",
    "obs_map":    BASE + "/data/obs-map-001.json",
    "ledger_row": BASE + "/ledger.jsonl",
}

# (logical_name, 1-based line, anchor substring that must occur on that line, note)
EVIDENCE = [
    ("cand_002", 9, "49815017981",
     "cand-002 预测签名行·target（furnace #77·head 4297fe2）"),
    ("cand_002", 10, "CONTROL-SELF-HIT-PASS",
     "cand-002 预测签名行·observable（预测本体：gate5 SELF-HIT-PASS＋success＋gate7 5件0/0）"),
    ("cand_002", 12, "2026-12-24",
     "cand-002 预测签名行·expires（盯守席实测未过期）"),
    ("watch_obs", 35, "run conclusion success",
     "watch 对答案命中表·第1行（run conclusion 逐字命中）"),
    ("watch_obs", 36, "GATE5-VERDICT: CLEAN",
     "watch 对答案命中表·第2行（gate5 语义变体命中·字面变体 fail-loud 登记）"),
    ("watch_obs", 38, "gate7",
     "watch 对答案命中表·第4行（gate7 我方 5 件 0/0 逐字命中）"),
    ("watch_obs", 40, "4/4",
     "watch 对答案总判行（3 逐字＋1 语义变体＝4/4 命中·环真转了）"),
    ("watch_obs", 44, "49815017981",
     "#77 终态读数行·watch 判定行（四读数齐：gate5 语义面＋gate7 0/0＋COQCHK_ALL_PASS）"),
    ("doc_obs", 42, "4297fe2",
     "#77 终态读数行·doc-obs 对答案面（330.6min／19,836,000ms·gate5/gate7 逐行 logs403 未直证如实申报）"),
    ("doc_obs", 53, "74.1",
     "doc 噪声判定行（噪声地板＝74.1%·出自真实历史数据·子地板 success-only 21.1%）"),
    ("obs_map", 43, '"conclusion": "success"',
     "映射表关键行·probe_77.conclusion=success（HTTP 200 匿名只读直证）"),
    ("obs_map", 62, "gate5 step reports",
     "映射表关键行·cand-002↔#77 终态签名挂接 observable（S3-scan-face）"),
    ("ledger_row", 1, "furnace-49815017981",
     "ledger 迭代行·第1行（冻结九字段 setci-rsi-ledger-row/1·verdict=pending）"),
]

cache = {}
md5_pins = []
for logical in sorted(SOURCES):
    with open(SOURCES[logical], "rb") as fh:
        raw = fh.read()
    cache[logical] = raw
    md5_pins.append({"file": logical, "md5": hashlib.md5(raw).hexdigest()})

evidence = []
report = []
reds = 0
for logical, lno, anchor, note in EVIDENCE:
    raw = cache[logical]
    lines = raw.split(b"\n")
    if lno < 1 or lno > len(lines):
        print("RED line-range %s L%d (file has %d split-lines)" % (logical, lno, len(lines)))
        reds += 1
        continue
    line_bytes = lines[lno - 1]
    byte_offset = sum(len(seg) + 1 for seg in lines[: lno - 1])
    text = line_bytes.decode("utf-8")
    if text.endswith("\r"):
        text = text[:-1]
    if anchor not in text:
        print("RED anchor %s L%d missing %r; line head: %s" % (logical, lno, anchor, text[:80]))
        reds += 1
        continue
    evidence.append({
        "file": logical,
        "line": lno,
        "text": text,
        "byte_offset": byte_offset,
        "note": note,
    })
    report.append("%-10s L%-3d off=%-7d len=%-4d %s" % (
        logical, lno, byte_offset, len(line_bytes), text[:56].replace("\t", " ")))

if reds:
    sys.exit("spec-writer FAIL: %d red row(s), spec not written" % reds)

spec = {
    "chain": {
        "chain_id": "SETCI-RSI-OBS-001",
        "chain_type": "setci-rsi-observation-verification",
        "step_no": 1,
        "round": 1,
        "step_id": "CP1-obs-pack",
        "step_kind": "observation-closeout",
    },
    "post_deltas": {
        "wound_closed": None,
        "gates_delta": None,
        "ledger_delta": None,
        "artifact_delta": None,
    },
    "action": {
        "diff_hunks": [],
        "recipe_step_ref": "WAVE-ORDER-OBS-001.md 使命/验收（findings/WAVE-ORDER-OBS-001.md:3-7）",
        "auth_span": "SETCI-RSI-OBS-001 CP1 observation-closeout pack. Claim under judgement: the RSI first observation loop truly turned - furnace #77 (run 49815017981, head 4297fe2) reached final state completed success (attempt 1); gate5 SELF-HIT PASS holds on the semantic triple (SELF-HIT PASS / control SELF-HIT pass / GATE5-VERDICT: CLEAN exit 0) with zero CONTROL-ABSENT literal hits; gate7 keeps our 5 modules all rc=0 magic=0/0 missing=0 with GATE7-GREEN modules=1400; COQCHK_ALL_PASS lanes=10 modules=1383 fail=0; cand-002 prediction hits 4/4 (3 verbatim + 1 semantic variant, expires 2026-12-24 unexpired); noise floor 74.1% is derived from real completed-furnace history (success-only subfloor 21.1%); the observation map is filed and the frozen nine-field ledger iteration row sits at verdict=pending. keep/discard is NOT claimed by this pack - per the attach-to-PRM law it belongs to the blind judge; post_deltas stay null so claimed_outcome=no-advance-claimed (mechanical L0 route).",
    },
    "pre_state": {
        "wave": "SETCI-RSI-OBS-001",
        "mint_date": "2026-12-17",
        "set_head_at_mint": "4297fe2",
    },
    "evidence": evidence,
    "evidence_md5": md5_pins,
    "resolve": {
        "cand_002":   SOURCES["cand_002"],
        "watch_obs":  SOURCES["watch_obs"],
        "doc_obs":    SOURCES["doc_obs"],
        "obs_map":    SOURCES["obs_map"],
        "ledger_row": SOURCES["ledger_row"],
    },
}

out_path = BASE + "/data/pack-spec-obs001.json"
with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(spec, fh, ensure_ascii=False, indent=1)

# independent re-check: reload the emitted spec and re-verify every row
# verbatim-at-line plus byte offset against a fresh read of the source.
with open(out_path, "rb") as fh:
    spec_bytes = fh.read()
reloaded = json.loads(spec_bytes.decode("utf-8"))
ok = 0
for ev in reloaded["evidence"]:
    with open(SOURCES[ev["file"]], "rb") as fh:
        src = fh.read()
    lines = src.split(b"\n")
    text = lines[ev["line"] - 1].decode("utf-8")
    if text.endswith("\r"):
        text = text[:-1]
    offset = sum(len(seg) + 1 for seg in lines[: ev["line"] - 1])
    if text != ev["text"] or offset != ev["byte_offset"]:
        print("RED recheck %s L%d (text or byte_offset mismatch)" % (ev["file"], ev["line"]))
        sys.exit(1)
    ok += 1

print("spec written:", out_path)
print("spec bytes:", len(spec_bytes), "spec md5:", hashlib.md5(spec_bytes).hexdigest())
print("evidence rows:", len(reloaded["evidence"]), "recheck ok:", ok, "reds:", reds)
for row in md5_pins:
    print("md5 pin:", row["file"], row["md5"])
for line in report:
    print("ev:", line)
