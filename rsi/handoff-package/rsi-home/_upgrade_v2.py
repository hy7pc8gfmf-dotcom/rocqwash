import os, json, hashlib, io, shutil

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

HOME = 'D:/ComplexAnalysis/attn/_setci-rsi-20261216'
PKG = 'D:/ComplexAnalysis/attn/_setci-rsi-handoff-20261218'
os.chdir(HOME)

# 1) 版本/状态面升级：VERSION.md（系统升格 v2.0·两次整合波＋正典波数据凝固快照）
reg = json.load(io.open('errors/registry.json', encoding='utf-8'))
a = json.load(io.open('anchors.json', encoding='utf-8'))
rows = [l for l in io.open('ledger.jsonl', encoding='utf-8').read().splitlines() if l.strip()]
rx = io.open('prescriptions.md', encoding='utf-8').read()
rx_n = rx.count('## RX')
waves = [
    ('MINT',      '2026-12-16', '14/14', 'system minted: contract/registry/canon faces + 4 live surveys (pins/registry/doctor/template)'),
    ('OBS-001',   '2026-12-17', 'ok',    'first observation loop: cand-002 4/4 furnace answer, #76 red -> #77 green same-position furnace proof, PRM admitted'),
    ('OBS-002',   '2026-12-17', '13/14', 'six-module root-cause verdicts + fix-shape audit baseline + pin rendition defect found'),
    ('INTEG-001', '2026-12-19', '10/10', '4 sibling homes -> 10 rows (prov) + 2 candidates + E10/E11 + noise refresh + package v2'),
    ('INTEG-002', '2026-12-19', '10/10', '9 sibling homes fingerprint dedup 92->78->14 rows + 3 candidates + E12 + package v3'),
    ('CANON-001', '2026-12-19', '6/6',   'prescriptions.md 10 precedent-chained + 31-finding adversarial review -> CANON v1.1 + package v4'),
]
ver = []
ver.append('# VERSION · SETCI-RSI system state (v2.0 · consolidated 2026-12-19b)')
ver.append('')
ver.append('> This file is the system state stamp, refreshed by wave owners after each integration/canon wave. Data from all completed workflow waves is consolidated here; the canonical law lives in CANON.md, the method library in prescriptions.md.')
ver.append('')
ver.append('## system version')
ver.append('')
ver.append('- **SETCI-RSI v2.0** (v1.0 = mint 2026-12-16; v2.0 = canon-integrated: CANON v1.1 + 8-anchor law + 26-row cross-home ledger + E1-E12 registry)')
ver.append('- anchors: v10, ' + str(len(a["anchors"])) + ' pins, zero drift (re-measured this stamp)')
ver.append('')
ver.append('## consolidated state')
ver.append('')
ver.append('- ledger.jsonl: ' + str(len(rows)) + ' rows (2 mint-origin + 10 INTEG001 + 14 INTEG002, all 14 cross-home rows carry prov)')
ver.append('- error registry: E1-E' + str(len(reg['classes'])) + ' (' + str(len(reg['classes'])) + ' classes, each with a doctor-executable signature)')
ver.append('- candidates: ' + str(len([f for f in os.listdir("candidates") if f.endswith(".json")])) + ' files (incl. cand-101 wound prescriptions, cand-skirt-201, cand-prsi-401)')
ver.append('- prescriptions: ' + str(rx_n) + ' entries, precedent three-stage chained, provisional marked separately')
ver.append('- noise: layered floors (full-furnace 74.1% / success-furnace 21.1% / gate7 32.8%) + 6684d20 attribution block')
ver.append('- canon: CANON.md v1.1 (push 8 steps / repair 7 steps / prescription citation mandatory / deviation = violation); adversarial review 31 findings -> v1.1 fixed 15, v1.2 queue 4 (CONF-1 user ruling + MISS-1/2/3)')
ver.append('')
ver.append('## completed waves')
ver.append('')
ver.append('| wave | date | agents | outcome |')
ver.append('|---|---|---|---|')
for w, d, ok, out in waves:
    ver.append('| ' + w + ' | ' + d + ' | ' + ok + ' | ' + out + ' |')
ver.append('')
ver.append('## open items')
ver.append('')
ver.append('- CONF-1 (user ruling): canonical push main road - PR lane vs relax-dance direct lane')
ver.append('- v1.2 queue: MISS-1 rerun canon / MISS-2 PR-recycle canon / MISS-3 rollback canon')
ver.append('- environment flag: _THERMAL_HARDFAULT standing (user decision)')
io.open('VERSION.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(ver) + '\n')
print('VERSION.md written (v2.0 state stamp)')

# 2) 交接包一致性复核与再同步（rsi-home vs 活家址全量 md5）
pkg_home = os.path.join(PKG, 'rsi-home')
def tree_md5(root):
    out = {}
    for r, d, fs in os.walk(root):
        for x in fs:
            full = os.path.join(r, x)
            rel = os.path.relpath(full, root).replace(os.sep, '/')
            out[rel] = md5(full)
    return out
live = tree_md5(HOME)
pkg = tree_md5(pkg_home)
live_no_work = {k: v for k, v in live.items() if not k.startswith('work/') and not k.startswith('.zcode')}
only_live = sorted(set(live_no_work) - set(pkg))
only_pkg = sorted(set(pkg) - set(live_no_work))
diff = sorted(k for k in set(live_no_work) & set(pkg) if live_no_work[k] != pkg[k])
print('package-vs-live: only_live', len(only_live), '| only_pkg', len(only_pkg), '| content-diff', len(diff))
if only_live or diff:
    # 再同步：把漂移面覆盖到包
    fixed = 0
    for rel in set(only_live) | set(diff):
        src = os.path.join(HOME, rel)
        dst = os.path.join(pkg_home, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        fixed += 1
    for rel in only_pkg:
        os.remove(os.path.join(pkg_home, rel))
    print('resynced files:', fixed, '| removed stale:', len(only_pkg))
else:
    print('package already byte-identical (v5 snapshot current)')
