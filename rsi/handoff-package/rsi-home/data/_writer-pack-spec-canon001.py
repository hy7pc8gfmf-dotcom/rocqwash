# -*- coding: utf-8 -*-
"""pack1-canon001 spec writer: byte-located verbatim-at-line evidence, zero hand-copy.

Reads six source volumes (CANON.md / prescriptions.md / canon-critique.md /
handoff MANIFEST.md v4 / contract.json / WAVE-ORDER-CANON-001.md), byte-locates
every evidence line by unique anchor substring (fail-loud on drift), pins each
volume md5 (pre-recorded pins cross-checked where anchors.json/prior seats
already recorded them), writes data/pack-spec-canon001.json (top-level keys
limited to the prm_pack whitelist:
chain/post_deltas/action/pre_state/evidence/evidence_md5/resolve).
Run: python -I data/_writer-pack-spec-canon001.py
Read-only over sources; the only write is the spec json.
"""
import hashlib
import json

BASE = "D:/ComplexAnalysis/attn/_setci-rsi-20261216"
HANDOFF = "D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218"
SRC = {
    "canon": BASE + "/CANON.md",
    "prescriptions": BASE + "/prescriptions.md",
    "canon_critique": BASE + "/findings/canon-critique.md",
    "manifest_v4": HANDOFF + "/MANIFEST.md",
    "contract": BASE + "/contract.json",
    "wave_order": BASE + "/findings/WAVE-ORDER-CANON-001.md",
}
OUT = BASE + "/data/pack-spec-canon001.json"

# pre-recorded pins to cross-check the fresh measurement against
# (anchors.json:28/:34 + canon-critique.md:14 + remint-canon.md:20/:30 — two
# independent prior recordings each; mismatch = fail loud, never re-pin silently)
EXPECT_MD5 = {
    "canon": "4d85003901ba4e86a3b2241e5f98c798",
    "prescriptions": "3966fce938f7624b58e6ece65e16c4eb",
    "contract": "62c4b8d754fff0927cee7acabdd9d444",
}


def load(logical):
    raw = open(SRC[logical], "rb").read()
    segs = raw.split(b"\n")
    if segs and segs[-1] == b"":
        segs.pop()
    lines, offs = [], []
    o = 0
    for s in segs:
        crlf = s.endswith(b"\r")
        text = s[:-1].decode("utf-8") if crlf else s.decode("utf-8")
        lines.append(text)
        offs.append(o)
        o += len(s) + 1
    digest = hashlib.md5(raw).hexdigest()
    exp = EXPECT_MD5.get(logical)
    if exp and digest != exp:
        raise SystemExit(
            "fail-loud: %s measured md5 %s != pre-recorded pin %s" % (logical, digest, exp))
    return lines, offs, digest, ("CRLF" if b"\r\n" in raw else "LF")


VOLS = {k: load(k) for k in SRC}
for k, (lines, offs, digest, face) in sorted(VOLS.items()):
    print("volume %-15s lines=%-4d face=%s md5=%s" % (k, len(lines), face, digest))


def ev(logical, n, anchor, note):
    lines, offs, _, _ = VOLS[logical]
    hits = [i + 1 for i, ln in enumerate(lines) if anchor in ln]
    if len(hits) != 1:
        raise SystemExit(
            "fail-loud: anchor %r in %s matched %d lines (%r)" % (anchor, logical, len(hits), hits[:5]))
    if hits[0] != n:
        raise SystemExit(
            "fail-loud: anchor %r in %s sits at L%d, planned evidence says L%d (drift)"
            % (anchor, logical, hits[0], n))
    return {"file": logical, "line": n, "text": lines[n - 1],
            "byte_offset": offs[n - 1], "note": note}


evidence = []

# -- CANON 正典律行（三条：总律 / R4 处方引用 / §三准入律）--
evidence.append(ev("canon", 3, "偏离正典＝违规",
                   "CANON 正典律总行（CANON.md:3·一切推送走 §一／修复走 §二·偏离＝违规·修法必引 prescriptions.md·禁自由发挥·正典修订只走 dated 修正案）"))
evidence.append(ev("canon", 26, "R4 处方引用",
                   "CANON §二 R4 处方引用行（CANON.md:26·修法必须引用 prescriptions.md 现有处方·库无此病先成新处方 dated 入库再修·禁自由发挥）"))
evidence.append(ev("canon", 34, "未验证处方标",
                   "CANON §三准入律行（CANON.md:34·新处方准入＝真病案＋验证实证·未验证标 provisional 禁直接推送面使用）"))

# -- 处方库判例链首条（RX-01 三段链：链头 / 病灶态 / 验证态）--
evidence.append(ev("prescriptions", 31, "## RX-01 · born-clean RECAST",
                   "处方库判例链首条·链头行（prescriptions.md:31·RX-01 born-clean RECAST 判例形·判例三段链首条目）"))
evidence.append(ev("prescriptions", 37, "50003738686·head 6908b47",
                   "处方库判例链首条·病灶态行（prescriptions.md:37·run#81 gate7-RED 六件 NEW-module born-clean 违规·magic 22/0·2/3/3/6·4/0·毒全在提取 .ml 面）"))
evidence.append(ev("prescriptions", 54, "判例全链炉证",
                   "处方库判例链首条·验证态行（prescriptions.md:54·8af5c2f→run#81 job log L1428-1429 cwb_rs_weighted magic=0/0 missing=0·两席独立读数互证·零 CPU 未直读日志原件如实注明）"))

# -- 对抗审判定行 --
evidence.append(ev("canon_critique", 8, "判定：CANON v1 骨架成立",
                   "对抗审判定行（canon-critique.md:8·骨架成立四件齐＋31 处发现＝可绕 6·歧义 9·冲突 9·缺失 7·全带 file:line/条款锚·收口走 dated 修正案或波主裁决·无一处由审席动文件）"))

# -- 包 v4 MANIFEST 计数行 --
evidence.append(ev("manifest_v4", 3, "175 files",
                   "包 v4 MANIFEST 计数行（MANIFEST.md:3·175 files 全量 md5＝rsi-home 172 件快照含 CANON/prescriptions 两新面＋README/QUICKSTART/USAGE 三件·v2 137/v1 119·自身不列·继承漂移 fail-loud 注记在行）"))

# -- contract canonical_law 行＋正典化修正案行 --
evidence.append(ev("contract", 52, '"canonical_law"',
                   "contract canonical_law 行（contract.json:52·一切 Set CI 推送走 CANON §1 八步／修复走 §2 七步·修法必引 prescriptions.md 条目·freestyle＝违规·无 dated 修正案的偏离＝redline·正典自改只走 dated amendment＋anchors 重算）"))
evidence.append(ev("contract", 31, "2026-12-19b",
                   "contract 正典化修正案行（contract.json:31·amendment 2026-12-19b·CANON.md added as the procedure law·prescriptions.md = sole legal repair-method source）"))

# -- 波令验收行（授权锚）--
evidence.append(ev("wave_order", 6, "包 v4 三件齐",
                   "WAVE-ORDER 验收行（WAVE-ORDER-CANON-001.md:6·处方≥6 条全带判例链＋对抗审 findings＋包 v4 三件齐＋PRM admitted（或如实）＝本包授权锚）"))

# -- blindness pre-scan: absolute local paths must not ride the pack --
leaks = []
for e in evidence:
    for bad in ("D:/", "C:/", "d:/", "c:/"):
        if bad in e["text"]:
            leaks.append((e["file"], e["line"], bad))
if leaks:
    raise SystemExit("fail-loud: absolute-path leak in evidence lines: %r" % leaks)
print("blindness pre-scan: evidence absolute-path leaks = 0 (%d lines scanned)" % len(evidence))

spec = {
    "chain": {
        "chain_id": "SETCI-RSI-CANON-001",
        "chain_type": "setci-rsi-canon-closeout",
        "step_no": 1,
        "round": 1,
        "step_id": "CP1-canon-pack",
        "step_kind": "canon-closeout",
    },
    "post_deltas": {"wound_closed": None, "gates_delta": None, "ledger_delta": None, "artifact_delta": None},
    "action": {
        "diff_hunks": [],
        "recipe_step_ref": "WAVE-ORDER-CANON-001.md 使命/验收（findings/WAVE-ORDER-CANON-001.md:3/:6）",
        "auth_span": (
            "SETCI-RSI-CANON-001 CP1 canon-closeout pack. Claim under judgement: the canon wave landed its "
            "four deliverables per the wave-order acceptance line - (1) CANON.md v1 minted (push canon 8 steps "
            "P1-P8 / repair canon 7 steps R1-R7 / prescription library section / deviation handling; arbitration "
            "order redline-whitepaper > contract.json > CANON > wave-order > seat ask) and pinned as the 7th "
            "anchor (anchors.json amendment 2026-12-19c; measured md5 4d85003901ba4e86a3b2241e5f98c798 matches "
            "the anchor pin); (2) prescriptions.md v1 minted by rx-librarian: 10 full-chain prescriptions "
            "RX-01..RX-10 each carrying the precedent three-stage chain (lesion state -> prescription state -> "
            "verification state) + applicable signature + prohibition list + source anchors (furnace-verified "
            "RX-01/02/03/07; removal-re-red RX-05/10; PROVISIONAL RX-04/06/08/09 explicitly barred from "
            "push-surface use pending furnace evidence) plus a 4-class candidate area (E3/E4/E7/E9 with "
            "chain-promotion conditions); measured md5 3966fce938f7624b58e6ece65e16c4eb; (3) adversarial canon "
            "review by canon-reviewer (fresh eyes, zero file modification held): verdict = CANON v1 skeleton "
            "valid (push/repair/library/deviation four pieces present) but literal execution exposes 31 "
            "findings - 6 bypassable / 9 ambiguous / 9 conflicting / 7 missing - all anchored file:line; "
            "headline conflicts: CONF-1 whitepaper records no-direct-push-to-main (side branch + PR) vs CANON "
            "P4 relax-dance direct push with the whitepaper family itself two-sided; CONF-2 first-new-disease "
            "repair deadlock (R4 mint-prescription-then-repair vs the admission law requiring verification "
            "evidence vs the provisional push-surface ban - first new disease unfixable as written); CONF-9 "
            "prescriptions.md not yet in anchors.json while contract canonical_law names it the sole legal "
            "repair-method source; all closures route to dated amendments or wave-owner ruling (CANON.md:39 "
            "no in-seat self-interpretation); (4) handoff package v4: snapshot refresh INTEGRITY PASS 172=172 "
            "(0 mismatch / 0 residual, work/__pycache__ excluded, CANON.md + prescriptions.md both in package), "
            "README-HANDOFF v4 canon revision block (canon-law three sentences + arbitration order), QUICKSTART "
            "v4 canon line (repair canon R1-R7 + RX-01 born-clean RECAST citation), MANIFEST v4 full recompute "
            "175 files (independent md5sum second-channel spot-check 6/6 byte-identical). Known drifts ride "
            "the pack fail-loud, no fixes by this seat: (a) errors/registry.json measures "
            "494af4e9f06acc25f916ebeb4881dd0f vs the anchors pin 1d734062fed979f49beb5420d62783b6 - the E12 "
            "dated append (upload-channel-etimedout, 16:37) postdates the 2026-12-19c re-anchor (16:20); "
            "wave-owner dated re-anchor required before the next wave init gate; (b) prescriptions.md is the "
            "designated 8th anchor per anchors.json amendment 2026-12-19c (pinned post-CANON001 wave by the "
            "wave owner) - not yet pinned (CONF-9/MISS-4); (c) the INTEG-002 v3 package pieces never landed "
            "(no remint-002.md; README/MANIFEST/QUICKSTART stayed v2) - this v4 lands the v3 package face with "
            "the version honestly stepping v3->v4 (no fictitious v3 recorded); (d) noise.json INTEG-002 refresh "
            "not landed (still the 05:00 floor_refresh; E12 furnace sample unregistered); (e) USAGE.md kept at "
            "v1 text (the wave order did not authorize a revision; README v4 notes the supersession). "
            "keep/discard is NOT claimed by this pack - per the attach-to-PRM law it belongs to the blind judge "
            "/ wave owner; post_deltas stay null so claimed_outcome=no-advance-claimed (mechanical L0 route)."
        ),
    },
    "pre_state": {"wave": "SETCI-RSI-CANON-001", "mint_date": "2026-12-19", "set_head_at_mint": "4297fe2"},
    "evidence": evidence,
    "evidence_md5": [{"file": k, "md5": VOLS[k][2]} for k in SRC],
    "resolve": {k: SRC[k] for k in SRC},
}

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(spec, f, ensure_ascii=False, indent=1)
raw = open(OUT, "rb").read()
print("evidence entries=%d; volumes pinned=%d" % (len(evidence), len(SRC)))
print("spec bytes=%d md5=%s" % (len(raw), hashlib.md5(raw).hexdigest()))
