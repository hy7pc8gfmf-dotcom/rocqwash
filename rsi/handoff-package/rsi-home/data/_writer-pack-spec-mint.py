# -*- coding: utf-8 -*-
"""pack1 (CP1) spec writer for SETCI-RSI-MINT-20261216.

Byte-locates every evidence line by a unique anchor inside its source volume
(never hand-copied), extracts the line verbatim with the same line-loading
convention as tools/prm_pack.py (utf-8 text mode, universal newlines,
splitlines), md5-pins every source file, and emits the pack spec json.
Fail loud: an anchor that matches zero or >1 line aborts with no spec written.
"""
import hashlib
import json
import sys

WAVE = r"D:/ComplexAnalysis/attn/_setci-rsi-20261216"

SOURCES = {
    "wave_order": WAVE + "/findings/WAVE-ORDER.md",
    "contract": WAVE + "/contract.json",
    "pins_live": WAVE + "/data/pins-live.json",
    "registry_verify": WAVE + "/data/registry-verify.json",
    "template_verify": WAVE + "/data/template-verify.json",
    "noise": WAVE + "/noise.json",
    "tmpl2_findings": WAVE + "/findings/tmpl2.md",
    "contract_critique": WAVE + "/findings/contract-critique.md",
}

# (logical, anchor-substring, note) -- anchor must hit exactly one line.
EVIDENCE_PLAN = [
    ("wave_order", "## §1 首闸锚值", "WAVE-ORDER 首闸锚段·段头"),
    ("wave_order", "- Set HEAD＝", "WAVE-ORDER 首闸锚段·锚值行"),
    ("wave_order", "舞步载荷在场", "WAVE-ORDER 首闸锚段·载荷与哨兵行"),
    ("contract", '"prm_dependency": {', "contract.json 依附 PRM 段·段头"),
    ("contract", "attach-to-PRM", "contract.json 依附 PRM 段·law 行"),
    ("contract", '"judge_loop"', "contract.json 依附 PRM 段·判定环行"),
    ("contract", '"admission_loop"', "contract.json 依附 PRM 段·准入环行"),
    ("pins_live", '"overall_verdict": "PASS"', "pins-live.json 判定行"),
    ("registry_verify", '"verdict_line"', "registry-verify.json 判定行"),
    ("template_verify", '"result": "PARSE-OK"', "template-verify.json 解析判定行"),
    ("template_verify", '"declaration": "停在 L2', "template-verify.json 阶梯判定行"),
    ("noise", '"idle_clamp_c"', "noise.json thermal 段·钳位实测行"),
    ("noise", '"temp_line_verdict"', "noise.json thermal 段·温度线裁决行"),
    ("noise", '"deviation_note"', "noise.json thermal 段·fail-loud 裁决注记行"),
    ("tmpl2_findings", "M1〔碎·实况已触发〕", "tmpl2 毛病条 M1"),
    ("contract_critique", "### K1（高）", "contract-critique 首条 K1"),
]


def load_lines(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def locate(lines, anchor, label):
    hits = [i + 1 for i, ln in enumerate(lines) if anchor in ln]
    if len(hits) != 1:
        sys.stderr.write(
            "ANCHOR-RED %s: anchor %r hit %d lines (need exactly 1)\n"
            % (label, anchor, len(hits))
        )
        sys.exit(1)
    n = hits[0]
    return n, lines[n - 1]


def main():
    volumes = {}
    for logical, path in SOURCES.items():
        volumes[logical] = load_lines(path)

    evidence = []
    for logical, anchor, note in EVIDENCE_PLAN:
        n, text = locate(volumes[logical], anchor, note)
        evidence.append({"file": logical, "line": n, "text": text, "note": note})

    evidence_md5 = []
    for logical, path in SOURCES.items():
        with open(path, "rb") as f:
            digest = hashlib.md5(f.read()).hexdigest()
        evidence_md5.append({"file": logical, "md5": digest})

    spec = {
        "chain": {
            "chain_id": "SETCI-RSI-MINT-20261216",
            "chain_type": "setci-rsi-mint-verification",
            "step_no": 1,
            "round": 1,
            "step_id": "CP1-mint-pack",
            "step_kind": "mint-closeout",
        },
        "post_deltas": {
            "wound_closed": None,
            "gates_delta": None,
            "ledger_delta": None,
            "artifact_delta": None,
        },
        "action": {
            "diff_hunks": [],
            "recipe_step_ref": "WAVE-ORDER.md §3 验收绿判（findings/WAVE-ORDER.md:30-33）",
            "auth_span": (
                "SETCI-RSI-MINT-20261216 CP1 mint-closeout pack. Claim under "
                "judgement: the mint verification chain is green - frozen-surface "
                "pins live-MATCH (pins-live overall PASS), registry E1-E7 "
                "signatures 7/7 consistent with expectations, template static "
                "verification parse OK at ladder L2, doctor nStar=4 measured "
                "within the <=8-shot budget, thermal TL98 ruling registered "
                "fail-loud. No RSI iteration advance is claimed by this mint "
                "step (post_deltas all null); candidates/ holds zero cand-*.json "
                "and ledger.jsonl is 0 bytes (unclaimed, judged from evidence)."
            ),
        },
        "pre_state": {
            "wave": "SETCI-RSI-MINT-20261216",
            "mint_date": "2026-12-16",
            "set_head_at_mint": "4297fe2",
        },
        "evidence": evidence,
        "evidence_md5": evidence_md5,
        "resolve": dict(SOURCES),
    }

    out = WAVE + "/data/pack-spec-mint.json"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(spec, f, ensure_ascii=False, indent=1)
        f.write("\n")

    print("spec written:", out)
    print("evidence entries:", len(evidence))
    for item in evidence:
        print("  E %-18s line=%-4d %s" % (item["file"], item["line"], item["note"]))
    for pin in evidence_md5:
        print("  MD5 %-18s %s" % (pin["file"], pin["md5"]))


if __name__ == "__main__":
    main()
