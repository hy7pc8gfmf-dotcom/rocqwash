# -*- coding: utf-8 -*-
"""pack1-INTEG-001 spec writer: byte-located verbatim-at-line evidence, zero hand-copy.

Reads ten source volumes (inventory verdict + ledger backflow row + candidate source
field + registry E10/E11 verdicts + noise new-floor verdict + distill head + README v2
revision block + MANIFEST count line + wave-order acceptance line), byte-locates every
evidence line by anchor regex (expected line asserted, mismatch = fail loud), pins every
volume md5, writes data/pack-spec-integ001.json (top-level keys limited to the prm_pack
whitelist: chain/post_deltas/action/pre_state/evidence/evidence_md5/resolve).
Run: python -I data/_writer-pack-spec-integ001.py
Read-only over sources; the only write is the spec json.
"""
import hashlib
import json
import re

BASE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216"
HANDOFF = "D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218"
SRC = {
    "survey_integ": BASE + "/findings/survey-integ.md",
    "inventory": BASE + "/data/integ-inventory-001.json",
    "ledger": BASE + "/ledger.jsonl",
    "cand_skirt": BASE + "/candidates/cand-skirt-201.json",
    "registry": BASE + "/errors/registry.json",
    "noise": BASE + "/noise.json",
    "distill": BASE + "/bank/distill-integration-20261219.md",
    "readme_v2": HANDOFF + "/README-HANDOFF.md",
    "manifest": HANDOFF + "/MANIFEST.md",
    "wave_order": BASE + "/findings/WAVE-ORDER-INTEG-001.md",
}
OUT = BASE + "/data/pack-spec-integ001.json"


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
    return {"file": logical, "line": n, "text": lines[n - 1],
            "byte_offset": offs[n - 1], "note": note}


evidence = []

# -- 1. inventory verdict line (survey-integ.md 判定行) --
n = locate("survey_integ", r"4 家分家实扫确认", 8)
evidence.append(ev("survey_integ", n, "inventory 判定行（survey-integ §判定行·4 家分家实扫·回流清单 10 行·新候选 2·新类预注册 2·零蒸馏零噪声）"))

# -- 2. inventory in-flight snapshot-discipline line (integ-inventory-001.json) --
n = locate("inventory", r"快照非终态", 10)
evidence.append(ev("inventory", n, "inventory 在飞快照纪律行（integ-inventory-001 census_window.in_flight_note·首扫 9 新行→复检 10 新行·skirtfix-init 在飞 04:28:38 追加·清单为快照非终态）"))

# -- 3. ledger backflow row sample (L3·prov 全带首行) --
n = locate("ledger", r"rsi-init-local-20261218", 3)
if '"prov"' not in VOLS["ledger"][0][n - 1]:
    raise SystemExit("fail-loud: ledger L%d lacks prov field" % n)
evidence.append(ev("ledger", n, "ledger 回流行样例（行 3/12·inv119 init 行·9 字段 schema＋prov={source_home, integrated_at} 全带·integrated_at=2026-12-19T04:39:39+08:00·append-only 落账）"))

# -- 4. new-candidate source field line (cand-skirt-201.json) --
n = locate("cand_skirt", r'"source": "SKIRTPREP-20261218', 189)
evidence.append(ev("cand_skirt", n, "新候选 source 字段行（cand-skirt-201 末键 source=SKIRTPREP-20261218 report step·候选带 source 入册＝契约 2026-12-19 修正案落地面）"))

# -- 5. registry E10 verdict line (adjudicated dated append) --
n = locate("registry", r"adjudicated from E10-c", 83)
evidence.append(ev("registry", n, "registry 审判判语行·E10 batch-missing-dependency（registry-int 席 2026-12-19 dated append·真类标准＝有病案＋有可执行 doctor 签名·E10-c 预注册转正）"))

# -- 6. registry E11 verdict line --
n = locate("registry", r"adjudicated from E11-c", 91)
evidence.append(ev("registry", n, "registry 审判判语行·E11 v-statement-face-compile-error（同上 dated append·born shard 8 b84-b88 病案＋statement-scan 签名）"))

# -- 7. noise new-floor verdict line (integ_wave_20261219 block) --
n = locate("noise", r"判定：噪声地板刷新", None)
evidence.append(ev("noise", n, "noise 新地板判定行（doc-int 独占写·integ_wave_20261219 块 verdict_line·全炉 r/m 95.7% n=9／成功炉 21.1% n=4／gate7 步 49.6% CV=16.7% n=8·旧 74.1% append-only 保留·双读 fresh <7d）"))

# -- 8. distill head line --
n = locate("distill", r"# distill-integration-20261219", 1)
evidence.append(ev("distill", n, "distill 头行（bank/distill-integration-20261219.md L1·跨家整合蒸馏·SETCI-RSI-INTEG-001 落盘件）"))

# -- 9. README v2 revision block header + ledger-count revision line --
n = locate("readme_v2", r"修订块（v1 2026-12-18 → v2 2026-12-19）", 3)
evidence.append(ev("readme_v2", n, "README v2 修订块头行（外发包 v2 修订块起始·v1 2026-12-18 → v2 2026-12-19·remint 席重写）"))
n = locate("readme_v2", r"ledger 行数", 8)
evidence.append(ev("readme_v2", n, "README v2 修订块·ledger 行数修订行（2 行→12 行＝2 原＋10 回流 prov 全带·零污染逐字节未动）"))

# -- 10. MANIFEST count line (v2 recompute) --
n = locate("manifest", r"137 files \(v1: 119\)", 3)
evidence.append(ev("manifest", n, "MANIFEST 计数行（v2 重算·137 件全量 md5＝rsi-home 134 件活家址现势＋v2 重写 README/QUICKSTART·USAGE 沿 v1）"))

# -- 11. wave-order acceptance line (authorization anchor) --
n = locate("wave_order", r"外发包 v2 三件齐", 7)
evidence.append(ev("wave_order", n, "WAVE-ORDER 验收行（本波验收条款·inventory 齐＋9 行回流＋候选入册＋E10/E11 审判有据＋noise 刷新＋distill 落盘＋外发包 v2 三件齐＋PRM admitted）"))

spec = {
    "chain": {
        "chain_id": "SETCI-RSI-INTEG-001",
        "chain_type": "setci-rsi-integration-closeout",
        "step_no": 1,
        "round": 1,
        "step_id": "CP1-integ-pack",
        "step_kind": "integration-closeout",
    },
    "post_deltas": {"wound_closed": None, "gates_delta": None, "ledger_delta": None, "artifact_delta": None},
    "action": {
        "diff_hunks": [],
        "recipe_step_ref": "WAVE-ORDER-INTEG-001.md 使命/验收（findings/WAVE-ORDER-INTEG-001.md:4,7）",
        "auth_span": (
            "SETCI-RSI-INTEG-001 CP1 integration-closeout pack. Claim under judgement: the cross-home "
            "integration wave landed complete per the wave-order acceptance line - "
            "(1) ledger backflow: live ledger.jsonl now 12 rows = 2 originals (furnace-49815017981 / "
            "furnace-50003738686) byte-untouched + 10 integrated sibling rows (inv119 x4 / skirtprep x4 / "
            "monsterclean x1 / res87 x1), every integrated row carrying the optional prov field "
            "{source_home, integrated_at=2026-12-19T04:39:39+08:00} per the dated contract amendment "
            "2026-12-19, 9-field schema preserved, append-only, zero pollution of the 2 pre-existing rows; "
            "(2) new candidates entered the live candidates/ dir: cand-101-inv119-wound-prescriptions "
            "(wound inventory 3 faces W1/W2/W3 + prescriptions P1-P5) and cand-skirt-201 (born leg 114/137, "
            "7 injury rows + prescriptions P1-P4), each carrying a source field naming its sibling-home "
            "report step; (3) E10-c/E11-c findings-only pre-registrations adjudicated by the registry-int "
            "seat into registry classes E10 batch-missing-dependency and E11 v-statement-face-compile-error "
            "(true-class standard = case materialized + executable doctor signature; dated append "
            "2026-12-19, registry md5 d73f9a56... -> 1d734062...); (4) noise refreshed by doc-int (exclusive "
            "noise writer) as a dated integ_wave_20261219 block: floor_refresh all-furnace wall r/m 95.7% "
            "(n=9, new member #84 403.2min infra-red), success-only 21.1% (n=4), gate7 step 49.6% CV 16.7% "
            "(n=8, new member 9801s longest-ever gate7 step), old 74.1% kept verbatim append-only, both "
            "freshness readings < 7d fresh; (5) bank distill-integration-20261219 minted (4 cross-home "
            "lessons + drift registrations, exp card EXP-20261218-0125); (6) handoff package v2 re-minted: "
            "README-HANDOFF v2 revision block, QUICKSTART v2 status header (gh api read-only: six pieces "
            "rc=0 magic=0/0 at run 50286088272 with GATE7-GREEN modules=1463, failure = two artifact-upload "
            "ETIMEDOUT infra steps), MANIFEST v2 recompute 137 files, rsi-home snapshot 134 files INTEGRITY "
            "PASS. Known drifts ride the pack honestly (fail-loud, no fixes): wave order said 9 new rows, "
            "census counted 10 (skirtfix-init appended in flight at 04:28:38 - snapshot discipline, counted "
            "as found); cand-res87-301 landed after the integration snapshot and is NOT integrated (routed "
            "to the next wave); monsterclean init row lacks the origin reading (distill section 3); "
            "registry anchor drift d73f9a56 -> 1d734062 awaits the wave owner's dated re-anchor before the "
            "next wave init gate (anchors.json untouched by this wave's seats). keep/discard is NOT claimed "
            "by this pack - per the attach-to-PRM law it belongs to the blind judge / wave owner; "
            "post_deltas stay null so claimed_outcome=no-advance-claimed (mechanical L0 route)."
        ),
    },
    "pre_state": {"wave": "SETCI-RSI-INTEG-001", "mint_date": "2026-12-19", "set_head_at_mint": "51c0fce"},
    "evidence": evidence,
    "evidence_md5": [{"file": k, "md5": VOLS[k][2]} for k in SRC],
    "resolve": {k: SRC[k] for k in SRC},
}

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
raw = open(OUT, "rb").read()
print("evidence entries=%d; volumes pinned=%d" % (len(evidence), len(SRC)))
print("spec bytes=%d md5=%s" % (len(raw), hashlib.md5(raw).hexdigest()))
