# -*- coding: utf-8 -*-
"""pack1-INTEG-002 spec writer: byte-located verbatim-at-line evidence, zero hand-copy.

Reads ten source volumes (inventory verdict line + fingerprint-dedup reconciliation
lines + ledger backflow rows x2 + candidate source field + registry E12 verdict +
noise new-floor verdict + distill-2 head + README revision-block lines + MANIFEST
count line + wave-order acceptance line), byte-locates every evidence line by anchor
regex (expected line asserted, mismatch = fail loud), pins every volume md5, asserts
zero absolute-local-path leaks in evidence text (blindness), writes
data/pack-spec-integ002.json (top-level keys limited to the prm_pack whitelist:
chain/post_deltas/action/pre_state/evidence/evidence_md5/resolve).
Run: python -I data/_writer-pack-spec-integ002.py
Read-only over sources; the only write is the spec json.
"""
import hashlib
import json
import re

BASE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216"
HANDOFF = "D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218"
SRC = {
    "survey_integ": BASE + "/findings/survey-integ-002.md",
    "inventory": BASE + "/data/integ-inventory-002.json",
    "ledger": BASE + "/ledger.jsonl",
    "cand_prsi": BASE + "/candidates/cand-prsi-401.json",
    "registry": BASE + "/errors/registry.json",
    "noise": BASE + "/noise.json",
    "distill": BASE + "/bank/distill-integration-20261219b.md",
    "readme": HANDOFF + "/README-HANDOFF.md",
    "manifest": HANDOFF + "/MANIFEST.md",
    "wave_order": BASE + "/findings/WAVE-ORDER-INTEG-002.md",
}
OUT = BASE + "/data/pack-spec-integ002.json"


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


def locate(logical, pat, expect_line):
    lines = VOLS[logical][0]
    rx = re.compile(pat)
    hits = [i + 1 for i, ln in enumerate(lines) if rx.search(ln)]
    if len(hits) != 1:
        raise SystemExit("fail-loud: anchor %r in %s matched %d lines (%r)" % (pat, logical, len(hits), hits))
    if expect_line is not None and hits[0] != expect_line:
        raise SystemExit("fail-loud: anchor %r in %s at L%d, ask-face says L%d" % (pat, logical, hits[0], expect_line))
    return hits[0]


def ev(logical, n, note):
    lines, offs, _ = VOLS[logical]
    text = lines[n - 1]
    for leak in ("D:/", "C:/", "ComplexAnalysis"):
        if leak in text:
            raise SystemExit("fail-loud: blindness leak %r in %s L%d - pick another line, never mint" % (leak, logical, n))
    return {"file": logical, "line": n, "text": text,
            "byte_offset": offs[n - 1], "note": note}


evidence = []

# -- 1. inventory verdict line (survey-integ-002.md 判定行·ask item 1) --
n = locate("survey_integ", r"9 家分家实扫确认", 8)
evidence.append(ev("survey_integ", n, "inventory 判定行（survey-integ-002 §判定行·9 家实扫与波令一致·指纹去重对账 92→闸一 78 命中恰 12 簇→闸二 0→M=14→M'=14·skirtland-rsi 汇总窝 13 行=12 拷+1 自有·新候选 3·新类预注册 E12-c 双窝·零新蒸馏·noise 三版）"))

# -- 2. fingerprint-dedup reconciliation lines (inventory-002 对账表·4 行) --
n = locate("inventory", r'"raw_N": 92', 1555)
evidence.append(ev("inventory", n, "指纹去重对账行·raw_N=92（integ-inventory-002 reconciliation·九家原始行总量）"))
n = locate("inventory", r'"gate1_excluded": 78', 1556)
evidence.append(ev("inventory", n, "指纹去重对账行·gate1_excluded=78（活家址 12 行一查整窝拷贝剔除面）"))
n = locate("inventory", r'"unique_M": 14', 1559)
evidence.append(ev("inventory", n, "指纹去重对账行·unique_M=14（双闸后去重 M）"))
n = locate("inventory", r'"backflow_Mp": 14', 1560)
evidence.append(ev("inventory", n, "指纹去重对账行·backflow_Mp=14（回流 M'·原始 92→去重 14→回流 14）"))

# -- 3. ledger backflow row sample (L13·本波 prov 全带首行·ask item 2) --
n = locate("ledger", r"res87-data-report-20261219", 13)
if '"prov"' not in VOLS["ledger"][0][n - 1]:
    raise SystemExit("fail-loud: ledger L%d lacks prov field" % n)
evidence.append(ev("ledger", n, "ledger 回流行样例（行 13/26·res87-data-report 行·9 字段 schema＋judge_pack_md5 带＋prov={source_home, integrated_at=2026-12-19T16:23:53+08:00} 全带·INTEG-002 回流段首行·append-only 落账）"))

# -- 4. ledger dedup-proof row (L19·skirtland-rsi 汇总窝唯一自有行) --
n = locate("ledger", r"skirtland-rsi-20261219", 19)
if '"prov"' not in VOLS["ledger"][0][n - 1]:
    raise SystemExit("fail-loud: ledger L%d lacks prov field" % n)
evidence.append(ev("ledger", n, "ledger 回流·去重实证行（行 19/26·skirtland-rsi 汇总窝 13 行中唯一自有行以 run_id skirtland-init-20261219 回流·12 拷贝行被指纹闸一剔除·汇总窝实证落账面）"))

# -- 5. new-candidate source field line (cand-prsi-401.json·ask item 3) --
n = locate("cand_prsi", r'"source": "SETCI-PUSH-RSI-20261219 packcaster', 81)
evidence.append(ev("cand_prsi", n, "新候选 source 字段行（cand-prsi-401 末键 source=SETCI-PUSH-RSI packcaster CP1 草案＋oj-prsi 判定席 CP4/CP5 终定·候选带 source 入册＝契约 2026-12-19 修正案落地面）"))

# -- 6. registry E12 verdict line (adjudicated dated append·ask item 4) --
n = locate("registry", r"adjudicated from E12-c", 99)
evidence.append(ev("registry", n, "registry 审判判语行·E12 upload-channel-etimedout（registry-int 席 2026-12-19 dated append·batch SETCI-RSI-INTEG-002·E12-c 双窝独立预注册转正：push-rsi upload-channel-audit＋uploadfix channel-probe·真类标准＝上传步红而认证步全绿·病案炉 #84/#85）"))

# -- 7. noise new-floor verdict line (integ_wave_20261219_002 block·ask item 5) --
n = locate("noise", r"判定：噪声地板刷新（SETCI-RSI-INTEG-002", 974)
evidence.append(ev("noise", n, "noise 新地板行（doc-int 独占写·INTEG-002 块 verdict_line·全炉 r/m 93.5% n=10 新员 #85 上传红／成功炉 21.1% n=4／gate7 步 50.1% CV(pop)=16.2% n=9·6684d20 两败＝启动即死幽灵炉零步骤＋一绿系维护族非炉烧绿不入池·九家 noise 面读毕·三读 fresh <7d stale-after 2026-12-26）"))

# -- 8. distill-2 head line (ask item 6) --
n = locate("distill", r"# distill-integration-20261219b", 1)
evidence.append(ev("distill", n, "distill 头行（bank/distill-integration-20261219b.md L1·跨家整合蒸馏第二轮·SETCI-RSI-INTEG-002 落盘件·波令使命⑤ bank 蒸馏②）"))

# -- 9. README revision-block lines (ask item 7·v3 名分如实落 v5 块头) --
n = locate("readme", r"修订块（v4 2026-12-19 → v5 2026-12-19b", 3)
evidence.append(ev("readme", n, "README 修订块行（波令名 v3·live 面 v5 块头 L3『v4→v5·INTEG-002 补落·波令名 v3』＝本波包面修订块·版本链 v4 已先行落岸故 v3 名分由 v5 块兑现·不虚记 v3 存在）"))
n = locate("readme", r"v3 线如实登记", 52)
evidence.append(ev("readme", n, "README v3 线如实登记行（v4 块内 fail-loud 注册·v3 包件未落盘·v4 快照自活家址现势整目录重灌·INTEG-002 回流成果随快照带入·版本号如实越序）"))

# -- 10. MANIFEST count line (v5 recompute·ask item 8) --
n = locate("manifest", r"194 files \(v4: 175", 3)
evidence.append(ev("manifest", n, "MANIFEST 计数行（v5 重算·194 件全量 md5（v4:175／v2:137／v1:119）·MANIFEST 自身不入表沿 v1 惯例）"))

# -- 11. wave-order acceptance line (authorization anchor) --
n = locate("wave_order", r"指纹去重对账表", 6)
evidence.append(ev("wave_order", n, "WAVE-ORDER 验收行（本波验收条款·inventory 含指纹去重对账表 N→M→M'＋回流行 prov 全带＋新候选/新类/噪声/蒸馏/外发包 v3 三件齐＋PRM admitted（或如实））"))

spec = {
    "chain": {
        "chain_id": "SETCI-RSI-INTEG-002",
        "chain_type": "setci-rsi-integration-closeout",
        "step_no": 1,
        "round": 1,
        "step_id": "CP1-integ-pack",
        "step_kind": "integration-closeout",
    },
    "post_deltas": {"wound_closed": None, "gates_delta": None, "ledger_delta": None, "artifact_delta": None},
    "action": {
        "diff_hunks": [],
        "recipe_step_ref": "WAVE-ORDER-INTEG-002.md 使命/验收（findings/WAVE-ORDER-INTEG-002.md:4,6）",
        "auth_span": (
            "SETCI-RSI-INTEG-002 CP1 integration-closeout pack. Claim under judgement: the second "
            "cross-home integration wave (9 sibling homes) landed complete per the wave-order "
            "acceptance line - (1) fingerprint-dedup ledger backflow: row fingerprint = md5 of the "
            "normalized nine-field JSON (prov stripped), two-gate dedup (gate1 = live-home 12-row "
            "set, gate2 = in-batch cross-home mutual check); raw 92 sibling rows -> gate1 excluded "
            "78 = exactly 12 clusters (every live-home row copied whole-den, ts zero-drift, zero "
            "field change) -> gate2 zero hits -> M=14 unique -> M'=14 integrated; skirtland-rsi "
            "confirmed as an aggregation den (13 rows = 12 copies + 1 own); live ledger.jsonl now "
            "26 rows = 2 originals + 10 INTEG-001 + 14 INTEG-002 backflow rows, append-only, all "
            "INTEG-002 rows integrated_at=2026-12-19T16:23:53+08:00, 9 of 14 carrying prov, 5 "
            "without (registered as landed); (2) new candidates entered the live candidates/ dir "
            "(7 -> 10 files): cand-prsi-401 finalized (upload-ETIMEDOUT remedy; source = "
            "SETCI-PUSH-RSI-20261219 packcaster seat CP1 draft + oj-prsi judgment seat CP4/CP5 "
            "finalization), cand-prsi-draft (predecessor, kept verbatim), cand-res87-301 (late from "
            "INTEG-001, now integrated); cand-101 stale variant retained in inv119 and registered; "
            "(3) new-class preregistration adjudicated: E12-c upload-channel-etimedout proposed "
            "independently at two sibling sites (push-rsi findings/rsi-doctor.md:31-37 type "
            "upload-channel-audit; uploadfix findings/rsi-doctor.md:74-96 structured type "
            "channel-probe) adjudicated by the registry-int seat into registry class E12 (true-class "
            "standard = upload-step red while every certification step green; case materialized "
            "furnace runs #84/#85), dated append 2026-12-19, batch SETCI-RSI-INTEG-002, classes "
            "E1-E11 untouched; (4) noise refreshed by doc-int (exclusive noise writer) as the "
            "INTEG-002 dated block: all-furnace wall r/m 93.5% (n=10, new member #85 328.1min "
            "upload-red), success-only 21.1% (n=4), gate7 step r/m 50.1% CV(pop) 16.2% (n=9); "
            "6684d20 two fails = startup-death ghost furnaces (zero steps, empty jobs face) and its "
            "one green 50459945154 is a maintenance-family fast pass, not a furnace green - neither "
            "enters the pool; nine home noise faces v1 x4 / v2 x4 / v3 x1 read and adopted; three "
            "freshness readings < 7d fresh (stale-after 2026-12-26); (5) bank distill-2 minted "
            "(distill-integration-20261219b, SETCI-RSI-INTEG-002); (6) handoff package: the wave "
            "order named v3, but a v4 had already landed from the CANON-001 wave, so the version "
            "chain continued honestly v4 -> v5 (v3 never fabricated): snapshot 191 files with "
            "whole-tree md5 equality PASS, anchors 8/8 PASS, README v5 block (head line names 波令名 "
            "v3; the v4 block registers the v3-chain miss fail-loud), QUICKSTART v5 status header, "
            "MANIFEST v5 recompute 194 files. Snapshot discipline: all readings are snapshots of "
            "live faces possibly in flight (remint seat observed the anchors face change 7-pin "
            "drift state -> 8-pin green between its reads; registry.json md5 494af4e9... and "
            "noise.json md5 acc1dac5... pin the states this pack was minted from). keep/discard is "
            "NOT claimed by this pack - per the attach-to-PRM law it belongs to the blind judge / "
            "wave owner; post_deltas stay null so claimed_outcome=no-advance-claimed (mechanical "
            "L0 route)."
        ),
    },
    "pre_state": {"wave": "SETCI-RSI-INTEG-002", "mint_date": "2026-12-19", "set_head_at_mint": "6684d20"},
    "evidence": evidence,
    "evidence_md5": [{"file": k, "md5": VOLS[k][2]} for k in SRC],
    "resolve": {k: SRC[k] for k in SRC},
}

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
raw = open(OUT, "rb").read()
print("evidence entries=%d; volumes pinned=%d" % (len(evidence), len(SRC)))
print("spec bytes=%d md5=%s" % (len(raw), hashlib.md5(raw).hexdigest()))
