#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_organ.py -- organ 透明定理约束层验证器 (v0.2 · 约束席 · 2026-12-27)

正典唯一内容源: D:/CI/RSI-SetCI/organ/SHARED-BRIEF-ORGAN-20261227.md §3.3 (逐字·禁自造 schema)。
追加正典: D:/CI/RSI-SetCI/organ/SHARED-BRIEF-CENSUS-20261227.md §6
  (OC-08..11 dated 追加 2026-12-27·禁改 OC-01..07 现役形)。
透明定理架构: constraints.json 每条 OC = 定理陈述; 本脚本 = 证明验证器;
organ/proof-receipt-<tag>.json = 证明收据; 透明 = 陈述 + 检查式 + 证据全公开可审计。

合同 (正典 §3.3 逐字·§6 修订):
  argv:  --organ <dir> --repo <repo> --run <tag>
  落盘:  <organ>/proof-receipt-<tag>.json
         = {"oc-01":{"verdict":"PASS|FAIL|PENDING|STALE(census 类专用)","evidence":"<一行证据>"}, ...}
  stdout 终行: CONSTRAINTS pass=%d fail=%d pend=%d stale=%d
  exit 0 当且仅当 fail=0 (STALE 不计入 fail)
  PENDING = 依赖文件缺席 (并行时序容忍) 不判 FAIL; OC-01 无卷时 = PENDING。

判定规则 (逐条·透明):
  依赖文件缺席 -> PENDING (证据写明缺什么);
  依赖在而数据违约 -> FAIL (证据写明违反哪条);
  检查式成立 -> PASS (证据给计数/等式)。
  checker 内部异常 -> PENDING + "checker internal error" (不冒充 PASS/FAIL)。

git 计数与 weights 席同 regex 同法 (正典 §3.2 逐字, 禁变体):
  regex `Rx:\\s*(RX-\\d+|E\\d+)` 作用于 `git -C <repo> log --format=%B` 全行。

检查式细则 (对 §3.3 陈述的机械实现, 全部公开):
  OC-01: state/latest.txt 指针 -> 卷 JSON stamp.head 逐字等于 `git -C repo rev-parse HEAD`。
  OC-02: rx-signature-index.json["rx"] 每个 id 在 prescriptions.md 有 `^## <id>` 标题行
         (id 后非数字, 故 `## RX-27 扩条` 算 RX-27 的标题); prescriptions.md 路径 =
         index["source"] 相对 organ 父目录解析 (正典 §3.1 源)。
  OC-03: weights 每条 citations/exp_mentions 为 int>=0 (bool 不算 int), 0<=weight<=1。
  OC-04: 权重 citations 对 git 重数逐 id |差|<=2 (双向); union(weights ids, 重数 ids) 迭代。
  OC-05: flights.json 与 artifacts.json 各携非空字符串 source+updated
         (现役 v0.1 册形 = 文件级行注记, CHARTER §三)。
  OC-06: state/*.json 文件名在 NFC 归一 + casefold 下全唯一 (Windows 大小写/Unicode
         等价形可共存于 NTFS, 此层真实可 FAIL, 非恒真)。
  OC-07: 扫卷体全部字符串叶 (dict 键与值) 命中判词动词表即违约;
         "指针串" = 含 '/' 或 '\\' 的串 (指针豁免, 对键值同规则)。
  OC-08 (census 正典 §6): organ/census/census-meta.json 的 census_head 须为
         全 40-hex sha 且 `git cat-file -e <sha>^{commit}` 在史; census_head ==
         当下 HEAD -> PASS; 在史但不等 -> STALE (披露态非违约态, 非 FAIL);
         非 40-hex 或不在史 -> FAIL; meta 缺席/git 不可用 -> PENDING。
  OC-09 (census 正典 §6): census-records.json keys == live 树 *.v stems
         (双向零 delta: census-only 与 live-only 均违约·样本 cap 8) 且
         meta.modules == len(records); 文件缺席/树走读失败 -> PENDING。
  OC-10 (census 正典 §6): graph.edges 每边 [a,b]: b ∈ records[a].requires 的
         name 集 -> 必有 a ∈ records[b].required_by (陈述方向逐字); 边表重算
         out/in 度与 graph.out_degree/in_degree 全等; 端点无记录/缺字段 -> FAIL。
  OC-11 (census 正典 §6): 每条向量 bucket 均为 int 且 < meta.embedding.dim;
         L2 范数 |‖v‖-1| <= 0.05; embedding.kind 一致 = vectors 若自带
         embedding.kind 声明须与 meta 声明相等 (开放 schema 加法演化, 消费端
         忽略未知字段), meta.embedding.kind 缺席/空 = 违约; 文件缺席 -> PENDING。

零编译 (禁 coqc/rocqworker) · 零网络 · 纯 stdlib · Set 仓只读 (仅 rev-parse/log)。
本文件不改 stamp/probe_anchor/四律现役形 (§3.4 冻结)。

硬化 dated 追加 (正典=SHARED-BRIEF-ADVERSARY-20261227 §6 · 批=SETCI-RSI-ORGAN-002 · 2026-12-27):
  #3 OC-11 有限性收紧: 值全项有限非 bool 数 (新违例类 non-numeric-entry/non-finite),
     桶全量界 [0,dim), PASS 证据携 finite 保证 (blue-AT-04)。
  #4 OC-02 语料钉扎: index['source'] 在场时须 == 正典常量 system-core/prescriptions.md,
     偏离=新增违约类 FAIL (blue-AT-08 P1)。
  #9 OC-08 时间耦合: commit_time(census_head) <= meta.built, 违反=STALE 披露 (blue-AT-01 P1)。
  #5 OC-14 新增 pointer-sanity: 自指禁令 + 卷名 8-hex 段 ∈ git 全史前缀集 + 分级判词
     (缺失∧∈史=PENDING 容差; 缺失∧∉史=FAIL 伪造指针) (blue-AT-09)。
  OC-01..11 既有判词语义零改动; 判词词表与 exit-0 语义一字不改。
"""

import argparse
import datetime
import json
import math
import os
import re
import subprocess
import sys
import unicodedata

# ---- 正典 §3.2 逐字常量 (禁变体) -------------------------------------------

RX_TAIL_REGEX = r'Rx:\s*(RX-\d+|E\d+)'
RX_TAIL_RE = re.compile(RX_TAIL_REGEX)

# OC-07 判词动词 min set (§3.3 逐字)
JUDGMENT_VERBS = ('应推', '应修', '应并', '判绿', '判红')

# OC-02 标题行: `## RX-18 · ...` / `## RX-27 扩条(...)`; id 后禁再接数字
HEADING_RE = re.compile(r'^##\s+((?:RX|E)-\d+)(?!\d)', re.M)

# constraints.json 缺席/损坏时的内建回退表
# (§3.3 七条逐字 + census 正典 §6 四条逐字 dated 追加 2026-12-27; OC-01..07 原形未动)
BUILTIN_CONSTRAINTS = [
    {"id": "OC-01", "name": "freshness-head-bound", "kind": "volume",
     "statement": "latest volume stamp.head == git rev-parse HEAD of --repo at check time"},
    {"id": "OC-02", "name": "rx-index-integrity", "kind": "db",
     "statement": "every RX id in rx-signature-index.json has a '## RX-<id>' heading in prescriptions.md; amended 2026-12-27 (hardening #4 SETCI-RSI-ORGAN-002): index source, when present, must equal canonical system-core/prescriptions.md"},
    {"id": "OC-03", "name": "weights-bounds", "kind": "db",
     "statement": "citations int>=0; exp_mentions int>=0; 0<=weight<=1"},
    {"id": "OC-04", "name": "weights-citation-consistency", "kind": "db",
     "statement": "weights rx citations == recount from git log at check time with regex Rx:\\s*(RX-\\d+|E\\d+); tolerance <=2 both directions"},
    {"id": "OC-05", "name": "registry-source-required", "kind": "registry",
     "statement": "flights.json and artifacts.json rows carry non-empty source and updated"},
    {"id": "OC-06", "name": "volume-immutable", "kind": "volume",
     "statement": "state/*.json filenames all unique (append-only; no overwrite)"},
    {"id": "OC-07", "name": "present-not-judge", "kind": "volume",
     "statement": "latest volume JSON contains no judgment verbs (min set: 应推/应修/应并/判绿/判红) outside pointer strings"},
    # ---- census 正典 §6 逐字四条 (2026-12-27 dated 追加·OC-01..07 原形未动) ----
    {"id": "OC-08", "name": "census-head-recorded", "kind": "census",
     "statement": "census-meta.json census_head is a full 40-hex sha equal to a commit in repo history; amended 2026-12-27 (hardening #9 SETCI-RSI-ORGAN-002): commit time of census_head must not exceed meta.built (violation discloses STALE)"},
    {"id": "OC-09", "name": "census-coverage", "kind": "census",
     "statement": "records keys == live tree *.v stems (both directions zero delta) and modules count matches"},
    {"id": "OC-10", "name": "census-edge-symmetry", "kind": "census",
     "statement": "graph edges consistent: b in records[a].requires implies a in records[b].required_by, and out/in degrees match edge list"},
    {"id": "OC-11", "name": "census-vector-form", "kind": "census",
     "statement": "all vector buckets < meta.embedding.dim, L2 norms within 0.05 of 1, embedding.kind == meta declared; amended 2026-12-27 (hardening #3 SETCI-RSI-ORGAN-002): every vector value entry is a finite non-bool number and every bucket lies in [0, dim)"},
    # ---- adversary 波硬化 dated 追加 2026-12-27 (backlog #5, blue-AT-09) ----
    {"id": "OC-14", "name": "pointer-sanity", "kind": "volume",
     "statement": "state/latest.txt pointer sane: no self-reference; volume name carries an 8-hex segment that is a prefix of a git-history commit; missing volume with out-of-history sha8 = FAIL, in-history = PENDING tolerance"},
]

# ---- 通用小件 ---------------------------------------------------------------


def _git(repo, args):
    """Read-only git call; None = unavailable (PENDING-grade), never fabricated."""
    try:
        p = subprocess.run(['git', '--no-pager', '-C', repo] + args,
                           capture_output=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if p.returncode != 0:
        return None
    return p.stdout.decode('utf-8', 'replace')


def _load_json(path):
    """(data, None) | (None, 'absent') | (None, 'unparsable: <why>')."""
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f), None
    except FileNotFoundError:
        return None, 'absent'
    except (OSError, UnicodeDecodeError, ValueError) as e:
        return None, 'unparsable: %s: %s' % (type(e).__name__, e)


def _one_line(s):
    return re.sub(r'\s+', ' ', str(s)).strip()


def _is_nonneg_int(v):
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def latest_volume(organ):
    """(path, None) | (None, reason)。latest.txt 只是指针非数据 (CHARTER 第一律)。"""
    ptr = os.path.join(organ, 'state', 'latest.txt')
    if not os.path.isfile(ptr):
        return None, 'state/latest.txt absent'
    try:
        with open(ptr, encoding='utf-8') as f:
            line = f.readline().strip()
    except (OSError, UnicodeDecodeError):
        return None, 'state/latest.txt unreadable'
    if not line:
        return None, 'state/latest.txt empty'
    name = os.path.basename(line.replace('\\', '/'))
    vol = os.path.join(organ, 'state', name)
    if not os.path.isfile(vol):
        return None, 'latest.txt points to missing volume %s' % name
    return vol, None


def _iter_strings(obj, path=''):
    """Yield (json-path, string) for every dict key AND string leaf."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            kp = '%s.%s' % (path, k)
            if isinstance(k, str):
                yield kp, k
            for got in _iter_strings(v, kp):
                yield got
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            for got in _iter_strings(v, '%s[%d]' % (path, i)):
                yield got
    elif isinstance(obj, str):
        yield path, obj


# ---- 七条 OC 检查式 ---------------------------------------------------------


def oc01_freshness_head_bound(organ, repo):
    vol, why = latest_volume(organ)
    if vol is None:
        return 'PENDING', 'OC-01 no volume: %s (parallel-timing tolerance)' % why
    data, err = _load_json(vol)
    if err or not isinstance(data, dict):
        return 'FAIL', 'OC-01 volume %s unparsable/malformed: %s' % (
            os.path.basename(vol), err or 'not-an-object')
    stamp = data.get('stamp')
    head = stamp.get('head') if isinstance(stamp, dict) else None
    if not isinstance(head, str) or not head:
        return 'FAIL', 'OC-01 volume %s has no stamp.head' % os.path.basename(vol)
    git_head = _git(repo, ['rev-parse', 'HEAD'])
    if git_head is None or not git_head.strip():
        return 'PENDING', 'OC-01 git rev-parse unavailable on --repo'
    git_head = git_head.strip()
    if head == git_head:
        return 'PASS', 'OC-01 %s stamp.head == git HEAD %s' % (
            os.path.basename(vol), git_head[:12])
    return 'FAIL', 'OC-01 stale volume: stamp.head=%s != git HEAD=%s' % (
        head[:12], git_head[:12])


def oc02_rx_index_integrity(organ, repo):
    data, err = _load_json(os.path.join(organ, 'rx-signature-index.json'))
    if err == 'absent':
        return 'PENDING', 'OC-02 rx-signature-index.json absent (canonical seat parallel casting)'
    if err:
        return 'FAIL', 'OC-02 rx-signature-index.json %s' % err
    if not isinstance(data, dict) or not isinstance(data.get('rx'), dict):
        return 'FAIL', 'OC-02 index missing rx{} object'
    # dated 2026-12-27 (hardening SETCI-RSI-ORGAN-002 backlog #4, blue-AT-08 P1):
    # corpus pinning -- the corpus-under-test path is not self-declared:
    # index['source'], when present, must equal the canonical constant below
    # (dual-face: constraints.json OC-02 statement carries the same constant);
    # any redirection of the corpus to itself is a new violation-class FAIL.
    # Incumbent falsy-default bridge and all other oc02 verdict paths verbatim.
    if data.get('source') is not None and data.get('source') != 'system-core/prescriptions.md':
        return 'FAIL', 'OC-02 corpus pin violation: index.source=%r != canonical %r' % (
            data.get('source'), 'system-core/prescriptions.md')
    src_rel = data.get('source') or 'system-core/prescriptions.md'
    # dated 2026-12-27 (adversary control-gate catch, SETCI-RSI-ORGAN-002):
    # base = vault root anchored at this checker's own location, NOT the --organ
    # parent -- sandbox --organ roots (adversary/<tag>) resolved src to
    # adversary/system-core/prescriptions.md = PENDING false-red on every clean
    # sandbox copy. Vault root = checker file's grandparent; sandbox-stable.
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pres = src_rel if os.path.isabs(src_rel) else os.path.join(base, src_rel)
    if not os.path.isfile(pres):
        return 'PENDING', 'OC-02 prescriptions.md absent at %s' % pres
    try:
        with open(pres, encoding='utf-8') as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        return 'PENDING', 'OC-02 prescriptions.md unreadable: %r' % (_one_line(e),)
    headings = set(HEADING_RE.findall(text))
    ids = list(data['rx'].keys())
    missing = sorted(i for i in ids if i not in headings)
    if missing:
        return 'FAIL', 'OC-02 rx ids without ## heading in %s: %s' % (
            src_rel, ','.join(missing))
    note = ' (vacuous: 0 rx ids)' if not ids else ''
    return 'PASS', 'OC-02 %d rx ids all carry ## headings in %s%s' % (
        len(ids), src_rel, note)


def oc03_weights_bounds(organ, repo):
    data, err = _load_json(os.path.join(organ, 'rx-usage-weights.json'))
    if err == 'absent':
        return 'PENDING', 'OC-03 rx-usage-weights.json absent (weights seat parallel casting)'
    if err:
        return 'FAIL', 'OC-03 rx-usage-weights.json %s' % err
    ws = data.get('weights') if isinstance(data, dict) else None
    if not isinstance(ws, dict):
        return 'FAIL', 'OC-03 weights file missing weights{} object'
    bad = []
    for rid in sorted(ws):
        e = ws[rid]
        if not isinstance(e, dict):
            bad.append('%s:not-an-object' % rid)
            continue
        c, m, w = e.get('citations'), e.get('exp_mentions'), e.get('weight')
        if not _is_nonneg_int(c):
            bad.append('%s:citations=%r' % (rid, c))
        if not _is_nonneg_int(m):
            bad.append('%s:exp_mentions=%r' % (rid, m))
        if isinstance(w, bool) or not isinstance(w, (int, float)) or not (0 <= w <= 1):
            bad.append('%s:weight=%r' % (rid, w))
    if bad:
        return 'FAIL', 'OC-03 bounds violations: %s' % ';'.join(bad[:8])
    note = ' (vacuous: 0 entries)' if not ws else ''
    return 'PASS', 'OC-03 %d weight entries within bounds (citations/exp_mentions int>=0, 0<=weight<=1)%s' % (
        len(ws), note)


def oc04_weights_citation_consistency(organ, repo):
    data, err = _load_json(os.path.join(organ, 'rx-usage-weights.json'))
    if err == 'absent':
        return 'PENDING', 'OC-04 rx-usage-weights.json absent (weights seat parallel casting)'
    if err:
        return 'FAIL', 'OC-04 rx-usage-weights.json %s' % err
    ws = data.get('weights') if isinstance(data, dict) else None
    if not isinstance(ws, dict):
        return 'FAIL', 'OC-04 weights file missing weights{} object'
    bodies = _git(repo, ['log', '--format=%B'])
    if bodies is None:
        return 'PENDING', 'OC-04 git log unavailable on --repo'
    counts = {}
    for m in RX_TAIL_RE.finditer(bodies):
        counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    diffs, worst, checked = [], 0, 0
    for rid in sorted(set(ws) | set(counts)):
        e = ws.get(rid)
        c = e.get('citations') if isinstance(e, dict) else None
        if not _is_nonneg_int(c):
            diffs.append('%s:citations missing/invalid' % rid)
            continue
        r = counts.get(rid, 0)
        d = abs(c - r)
        checked += 1
        worst = max(worst, d)
        if d > 2:
            diffs.append('%s:citations=%d recount=%d diff=%d' % (rid, c, r, d))
    if diffs:
        return 'FAIL', 'OC-04 citation drift beyond tolerance<=2: %s' % ';'.join(diffs[:8])
    note = ' (vacuous: 0 ids)' if checked == 0 else ''
    return 'PASS', 'OC-04 %d rx ids within tolerance<=2, regex %s, max|diff|=%d%s' % (
        checked, RX_TAIL_REGEX, worst, note)


def oc05_registry_source_required(organ, repo):
    pend, bad = [], []
    for fname in ('flights.json', 'artifacts.json'):
        data, err = _load_json(os.path.join(organ, fname))
        if err == 'absent':
            pend.append('%s absent' % fname)
            continue
        if err:
            bad.append('%s %s' % (fname, err))
            continue
        if not isinstance(data, dict):
            bad.append('%s not-an-object' % fname)
            continue
        for k in ('source', 'updated'):
            v = data.get(k)
            if not isinstance(v, str) or not v.strip():
                bad.append('%s: %s empty/missing' % (fname, k))
    if bad:
        return 'FAIL', 'OC-05 registry violations: %s' % ';'.join(bad)
    if pend:
        return 'PENDING', 'OC-05 registry dependency absent: %s' % ';'.join(pend)
    return 'PASS', 'OC-05 flights.json + artifacts.json carry non-empty source+updated'


def _volume_names_unique(names):
    """Pure core of OC-06: [] | list of dup-pair strings."""
    canon = {}
    for n in names:
        key = unicodedata.normalize('NFC', n).casefold()
        canon.setdefault(key, []).append(n)
    out = []
    for key in sorted(canon):
        v = canon[key]
        if len(v) > 1:
            out.append('%s~%s' % (v[0], v[1]))
    return out


def oc06_volume_immutable(organ, repo):
    state = os.path.join(organ, 'state')
    if not os.path.isdir(state):
        return 'PENDING', 'OC-06 state/ dir absent (no volumes yet)'
    names = sorted(n for n in os.listdir(state) if n.lower().endswith('.json'))
    dups = _volume_names_unique(names)
    if dups:
        return 'FAIL', 'OC-06 duplicate volume filenames (append-only violated): %s' % ';'.join(dups[:8])
    note = ' (vacuous: 0 volumes)' if not names else ''
    return 'PASS', 'OC-06 %d state/*.json filenames all unique (NFC+casefold)%s' % (
        len(names), note)


def oc07_present_not_judge(organ, repo):
    vol, why = latest_volume(organ)
    if vol is None:
        return 'PENDING', 'OC-07 no volume: %s' % why
    data, err = _load_json(vol)
    if err or not isinstance(data, dict):
        return 'FAIL', 'OC-07 volume %s unparsable/malformed: %s' % (
            os.path.basename(vol), err or 'not-an-object')
    hits = []
    for path, s in _iter_strings(data):
        if '/' in s or '\\' in s:
            continue  # 指针串豁免 (透明规则: 含路径分隔符即指针)
        for verb in JUDGMENT_VERBS:
            if verb in s:
                hits.append('%s:%s' % (path, verb))
                break
    if hits:
        return 'FAIL', 'OC-07 judgment verbs in latest volume content: %s' % ';'.join(hits[:8])
    return 'PASS', 'OC-07 no judgment verbs (min set %s) outside pointer strings in %s' % (
        '/'.join(JUDGMENT_VERBS), os.path.basename(vol))


# ---- census 正典 §6 四条检查式 (2026-12-27 dated 追加) -----------------------

# OC-08: 全 40-hex sha 判定 (census_head 判词用)
SHA40_RE = re.compile(r'^[0-9a-f]{40}$')

# OC-08..11 依赖面路径 (census 正典 §3/§8: organ/census/ 五件一炉)
CENSUS_META = os.path.join('census', 'census-meta.json')
CENSUS_RECORDS = os.path.join('census', 'census-records.json')
CENSUS_GRAPH = os.path.join('census', 'census-graph.json')
CENSUS_VECTORS = os.path.join('census', 'census-vectors.json')


def _census_path(organ, rel):
    return os.path.join(organ, rel)


def _built_epoch(raw):
    """Deterministic epoch of meta.built; None = absent/unparsable (PENDING-grade).
    dated 2026-12-27 (hardening SETCI-RSI-ORGAN-002 backlog #9): aware ISO uses
    its own offset (exact, machine-independent); naive ISO is read as UTC
    (declared deterministic convention, never locale-dependent)."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        dt = datetime.datetime.fromisoformat(raw.strip())
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone.utc)
    return int(dt.timestamp())


def oc08_census_head_recorded(organ, repo):
    data, err = _load_json(_census_path(organ, CENSUS_META))
    if err == 'absent':
        return 'PENDING', 'OC-08 census/census-meta.json absent (census seat parallel casting)'
    if err or not isinstance(data, dict):
        return 'FAIL', 'OC-08 census-meta.json %s' % (err or 'not-an-object')
    head = data.get('census_head')
    if not isinstance(head, str) or not SHA40_RE.fullmatch(head):
        return 'FAIL', 'OC-08 census_head not a full 40-hex sha: %r' % (head,)
    live = _git(repo, ['rev-parse', 'HEAD'])
    if live is None or not live.strip():
        return 'PENDING', 'OC-08 git rev-parse unavailable on --repo'
    live = live.strip()
    if _git(repo, ['cat-file', '-e', head + '^{commit}']) is None:
        # rev-parse 已证 git 本身可用, cat-file 失败 = 该 sha 不在史 (陈述违约)
        return 'FAIL', 'OC-08 census_head %s is NOT a commit in repo history' % head[:12]
    # dated 2026-12-27 (hardening SETCI-RSI-ORGAN-002 backlog #9, blue-AT-01 P1):
    # time-coupling predicate -- a census cannot claim a built moment earlier
    # than its anchored head commit: commit_time(census_head) <= meta.built
    # (same _git channel as the in-history check). Violation => STALE
    # (disclosure face; verdict vocabulary and exit-0 semantics byte-identical).
    ct = _git(repo, ['log', '-1', '--format=%ct', head])
    if ct is None or not ct.strip():
        return 'PENDING', 'OC-08 commit time unavailable for %s' % head[:12]
    try:
        ct_epoch = int(ct.strip())
    except ValueError:
        return 'PENDING', 'OC-08 commit time unparsable: %r' % ct.strip()
    built_epoch = _built_epoch(data.get('built'))
    if built_epoch is None:
        return 'PENDING', 'OC-08 meta.built absent/unparsable: %r' % (data.get('built'),)
    if ct_epoch > built_epoch:
        return 'STALE', 'OC-08 time coupling violated: commit_time(census_head %s)=%d > meta.built=%d (forged freshness; stale=disclosure, not a breach)' % (
            head[:12], ct_epoch, built_epoch)
    if head == live:
        return 'PASS', 'OC-08 census_head %s == live HEAD (40-hex, commit in history)' % head[:12]
    # census 正典 §6: census_head==当下 HEAD 不等 -> STALE (披露态非违约态, 非 FAIL)
    return 'STALE', 'OC-08 census_head %s is a history commit but != live HEAD %s (stale=disclosure, not a breach)' % (
        head[:12], live[:12])


def _live_v_stems(repo):
    """Live 树 *.v stem 集 (.git 跳过); None = walk 失败 (PENDING 级)。
    dated 2026-12-27: walk 根=Live 树非仓根——首轮 checker#3 假 FAIL 根因=
    仓根杂散 .v（releases/_mc2_close/base_probe/CW219probe.v、_gate7_work/*.v
    等）被扫入 live-only；builder 域=--live，checker 对账域必须同域。"""
    stems = set()
    live = os.path.join(repo, "ConstructiveWorld_Live")
    try:
        for root, dirs, files in os.walk(live):
            dirs[:] = [d for d in dirs if d != '.git']
            for f in files:
                if f.endswith('.v'):
                    stems.add(f[:-2])
    except OSError:
        return None
    return stems


def oc09_census_coverage(organ, repo):
    meta, err = _load_json(_census_path(organ, CENSUS_META))
    if err == 'absent':
        return 'PENDING', 'OC-09 census/census-meta.json absent (census seat parallel casting)'
    if err or not isinstance(meta, dict):
        return 'FAIL', 'OC-09 census-meta.json %s' % (err or 'not-an-object')
    recs, err2 = _load_json(_census_path(organ, CENSUS_RECORDS))
    if err2 == 'absent':
        return 'PENDING', 'OC-09 census/census-records.json absent (census seat parallel casting)'
    if err2 or not isinstance(recs, dict):
        return 'FAIL', 'OC-09 census-records.json %s' % (err2 or 'not-an-object')
    stems = _live_v_stems(repo)
    if stems is None:
        return 'PENDING', 'OC-09 live tree walk failed on --repo'
    keys = set(recs.keys())
    only_census = sorted(keys - stems)
    only_live = sorted(stems - keys)
    if only_census or only_live:
        return 'FAIL', 'OC-09 coverage delta: census-only=%s live-only=%s (cap 8)' % (
            ','.join(only_census[:8]), ','.join(only_live[:8]))
    mods = meta.get('modules')
    if mods != len(keys):
        return 'FAIL', 'OC-09 modules count mismatch: meta.modules=%r != records=%d' % (
            mods, len(keys))
    note = ' (vacuous: 0 stems)' if not keys else ''
    return 'PASS', 'OC-09 records keys == live tree *.v stems, zero delta both directions, modules=%d matches%s' % (
        len(keys), note)


def oc10_census_edge_symmetry(organ, repo):
    recs, err = _load_json(_census_path(organ, CENSUS_RECORDS))
    if err == 'absent':
        return 'PENDING', 'OC-10 census/census-records.json absent (census seat parallel casting)'
    if err or not isinstance(recs, dict):
        return 'FAIL', 'OC-10 census-records.json %s' % (err or 'not-an-object')
    graph, err2 = _load_json(_census_path(organ, CENSUS_GRAPH))
    if err2 == 'absent':
        return 'PENDING', 'OC-10 census/census-graph.json absent (census seat parallel casting)'
    if err2 or not isinstance(graph, dict) or not isinstance(graph.get('edges'), list):
        return 'FAIL', 'OC-10 census-graph.json missing edges[] list'
    bad, out_cnt, in_cnt = [], {}, {}
    for e in graph['edges']:
        if (not isinstance(e, list) or len(e) != 2
                or not all(isinstance(x, str) for x in e)):
            bad.append('malformed-edge:%r' % (e,))
            continue
        a, b = e
        out_cnt[a] = out_cnt.get(a, 0) + 1
        in_cnt[b] = in_cnt.get(b, 0) + 1
        ra, rb = recs.get(a), recs.get(b)
        if not isinstance(ra, dict):
            bad.append('edge %s->%s: record %s missing' % (a, b, a))
            continue
        req_names = {r.get('name') for r in ra.get('requires', [])} if isinstance(
            ra.get('requires'), list) else set()
        if b not in req_names:
            bad.append('edge %s->%s: %s not in requires' % (a, b, b))
        if not isinstance(rb, dict):
            bad.append('edge %s->%s: record %s missing' % (a, b, b))
        elif not isinstance(rb.get('required_by'), list) or a not in rb['required_by']:
            bad.append('edge %s->%s: %s not in required_by' % (a, b, a))
    for label, recount, declared in (('out', out_cnt, graph.get('out_degree')),
                                     ('in', in_cnt, graph.get('in_degree'))):
        if not isinstance(declared, dict):
            bad.append('%s_degree not-an-object' % label)
            continue
        for stem in sorted(set(recount) | set(declared)):
            if recount.get(stem, 0) != declared.get(stem, 0):
                bad.append('%s_degree[%s]: edge-recount=%d graph=%r' % (
                    label, stem, recount.get(stem, 0), declared.get(stem, 0)))
    if bad:
        return 'FAIL', 'OC-10 edge symmetry violations: %s (cap 8)' % ';'.join(bad[:8])
    note = ' (vacuous: 0 edges)' if not graph['edges'] else ''
    return 'PASS', 'OC-10 %d edges: requires->required_by implication holds, out/in degrees match edge list%s' % (
        len(graph['edges']), note)


def oc11_census_vector_form(organ, repo):
    meta, err = _load_json(_census_path(organ, CENSUS_META))
    if err == 'absent':
        return 'PENDING', 'OC-11 census/census-meta.json absent (census seat parallel casting)'
    if err or not isinstance(meta, dict):
        return 'FAIL', 'OC-11 census-meta.json %s' % (err or 'not-an-object')
    emb = meta.get('embedding')
    if not isinstance(emb, dict) or not isinstance(emb.get('dim'), int) or isinstance(emb.get('dim'), bool) or emb['dim'] <= 0:
        return 'FAIL', 'OC-11 meta.embedding.dim missing/invalid: %r' % (
            emb.get('dim') if isinstance(emb, dict) else emb,)
    kind = emb.get('kind')
    if not isinstance(kind, str) or not kind:
        return 'FAIL', 'OC-11 meta.embedding.kind missing/empty: %r' % (kind,)
    vec_data, err2 = _load_json(_census_path(organ, CENSUS_VECTORS))
    if err2 == 'absent':
        return 'PENDING', 'OC-11 census/census-vectors.json absent (census seat parallel casting)'
    if err2 or not isinstance(vec_data, dict):
        return 'FAIL', 'OC-11 census-vectors.json %s' % (err2 or 'not-an-object')
    declared = vec_data.get('embedding')
    if isinstance(declared, dict) and declared.get('kind') != kind:
        return 'FAIL', 'OC-11 embedding.kind mismatch: vectors=%r meta=%r' % (
            declared.get('kind'), kind)
    vectors = vec_data.get('vectors')
    if not isinstance(vectors, dict):
        return 'FAIL', 'OC-11 census-vectors.json missing vectors{} object'
    dim = emb['dim']
    bad, worst = [], 0.0
    for stem in sorted(vectors):
        v = vectors[stem]
        if not isinstance(v, dict) or not isinstance(v.get('i'), list) or not isinstance(v.get('v'), list):
            bad.append('%s:malformed-vector' % stem)
            continue
        if len(v['i']) != len(v['v']):
            bad.append('%s:i/v length %d/%d' % (stem, len(v['i']), len(v['v'])))
            continue
        # dated 2026-12-27 (hardening SETCI-RSI-ORGAN-002 backlog #3, blue-AT-04
        # a/b/c): finiteness tightening -- (a) full bucket range 0 <= b < dim
        # (incumbent checked only the max), (b) every value entry a finite
        # non-bool number; silent filtering of non-numerics replaced by the
        # typed 'non-numeric-entry' / 'non-finite' violation classes, (c) PASS
        # evidence worst-deviation carries the finite guarantee (no NaN-swallowed
        # worst). Clean incumbent data keeps verdict PASS; incumbent FAIL faces
        # (malformed-vector / i-v length / L2 dev) byte-unchanged.
        nb = 0
        for _bi, _b in enumerate(v['i']):
            if isinstance(_b, bool) or not isinstance(_b, int):
                bad.append('%s:i[%d]:non-integer-bucket=%r' % (stem, _bi, _b)); nb += 1
            elif _b < 0 or _b >= dim:
                bad.append('%s:i[%d]:bucket=%d outside [0,%d)' % (stem, _bi, _b, dim)); nb += 1
        if nb:
            continue
        nb = 0
        for _vi, _x in enumerate(v['v']):
            if isinstance(_x, bool) or not isinstance(_x, (int, float)):
                bad.append('%s:v[%d]:non-numeric-entry=%r' % (stem, _vi, _x)); nb += 1
            elif not math.isfinite(_x):
                bad.append('%s:v[%d]:non-finite=%r' % (stem, _vi, _x)); nb += 1
        if nb:
            continue
        norm = sum(x * x for x in v['v']) ** 0.5
        dev = abs(norm - 1.0)
        worst = max(worst, dev)
        if dev > 0.05:
            bad.append('%s:L2=%.4f dev>0.05' % (stem, norm))
    if bad:
        return 'FAIL', 'OC-11 vector-form violations: %s (cap 8)' % ';'.join(bad[:8])
    note = ' (vacuous: 0 vectors)' if not vectors else ''
    # dated 2026-12-27 (hardening #3): PASS evidence carries the finite guarantee
    return 'PASS', 'OC-11 %d vectors: buckets in [0,%d), L2 norms within 0.05 of 1 (worst dev %.4f, all entries finite), kind %s consistent%s' % (
        len(vectors), dim, worst, kind, note)


# ---- adversary 波硬化 dated 追加 2026-12-27 (backlog #5, blue-AT-09) ---------
# OC-14 pointer-sanity: pure addition; OC-01/OC-07 incumbent faces untouched.
# G-09: the no-volume family had zero FAIL channels (all PENDING), so a forged
# pointer blinded oc-01+oc-07 with exit 0 intact; OC-14 adds the graded faces:
# (a) self-reference ban, (b) volume-name 8-hex segment must be a prefix of a
# git-history commit (incumbent _git channel), (c) missing volume grades by
# in-history-ness: in-history => PENDING (parallel-timing tolerance kept),
# out-of-history => FAIL (forged pointer). Direction: prefer over-reporting.

POINTER_SHA8_RE = re.compile(r'[0-9a-fA-F]{8}')


def _history_sha8_prefixes(repo):
    """Full-history 8-hex prefix set via the incumbent _git channel; None = unavailable."""
    hist = _git(repo, ['log', '--format=%H'])
    if hist is None:
        return None
    return {h.strip()[:8].lower() for h in hist.splitlines() if len(h.strip()) >= 8}


def oc14_pointer_sanity(organ, repo):
    vol_dir = os.path.join(organ, 'state')
    ptr = os.path.join(vol_dir, 'latest.txt')
    if not os.path.isfile(ptr):
        return 'PENDING', 'OC-14 state/latest.txt absent (no pointer yet)'
    try:
        with open(ptr, encoding='utf-8') as f:
            line = f.readline().strip()
    except (OSError, UnicodeDecodeError):
        return 'PENDING', 'OC-14 state/latest.txt unreadable'
    if not line:
        return 'PENDING', 'OC-14 state/latest.txt empty'
    name = os.path.basename(line.replace('\\', '/'))
    if name == 'latest.txt':
        return 'FAIL', 'OC-14 self-referential pointer: latest.txt points at itself'
    prefixes = _history_sha8_prefixes(repo)
    if prefixes is None:
        return 'PENDING', 'OC-14 git log unavailable on --repo'
    runs = sorted({r.lower() for r in POINTER_SHA8_RE.findall(name)})
    in_history = [r for r in runs if r in prefixes]
    if os.path.isfile(os.path.join(vol_dir, name)):
        if not in_history:
            return 'FAIL', 'OC-14 volume %r sha8 segment(s) %s not in git history (forged name shape)' % (
                name, ','.join(runs[:4]) or 'none')
        return 'PASS', 'OC-14 pointer -> %s: no self-reference, sha8 %s in git history' % (
            name, ','.join(in_history[:4]))
    if not in_history:
        return 'FAIL', 'OC-14 pointer -> missing volume %r (sha8 %s NOT in git history: forged pointer)' % (
            name, ','.join(runs[:4]) or 'none')
    return 'PENDING', 'OC-14 pointer -> missing volume %s (sha8 %s in git history: parallel-timing tolerance)' % (
        name, ','.join(in_history[:4]))


IMPLS = {
    'OC-01': oc01_freshness_head_bound,
    'OC-02': oc02_rx_index_integrity,
    'OC-03': oc03_weights_bounds,
    'OC-04': oc04_weights_citation_consistency,
    'OC-05': oc05_registry_source_required,
    'OC-06': oc06_volume_immutable,
    'OC-07': oc07_present_not_judge,
    'OC-08': oc08_census_head_recorded,
    'OC-09': oc09_census_coverage,
    'OC-10': oc10_census_edge_symmetry,
    'OC-11': oc11_census_vector_form,
    # dated 2026-12-27 (hardening #5): OC-14 pure addition (blue-AT-09)
    'OC-14': oc14_pointer_sanity,
}

# ---- 主流程 -----------------------------------------------------------------


def main(argv=None):
    ap = argparse.ArgumentParser(
        description='organ transparent-theorem constraint checker (canon SHARED-BRIEF-ORGAN-20261227 §3.3)')
    ap.add_argument('--organ', required=True, help='organ dir (holds constraints.json, state/, registries)')
    ap.add_argument('--repo', required=True, help='Set repo for read-only git rev-parse/log')
    ap.add_argument('--run', required=True, help='receipt tag; canonical selftest form: --run selftest')
    a = ap.parse_args(argv)

    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

    if not re.fullmatch(r'[A-Za-z0-9._-]+', a.run):
        print('check_organ: illegal --run tag (must match [A-Za-z0-9._-]+)', file=sys.stderr)
        return 2

    organ = os.path.abspath(a.organ)
    cdata, cerr = _load_json(os.path.join(organ, 'constraints.json'))
    if isinstance(cdata, dict) and isinstance(cdata.get('constraints'), list):
        entries = cdata['constraints']
        csrc = 'constraints.json'
    else:
        entries = BUILTIN_CONSTRAINTS
        csrc = 'builtin fallback (constraints.json %s)' % (cerr or 'malformed')

    receipt = {}
    counts = {'PASS': 0, 'FAIL': 0, 'PENDING': 0, 'STALE': 0}
    for e in entries:
        cid = e.get('id') if isinstance(e, dict) else None
        fn = IMPLS.get(cid)
        if fn is None:
            v, ev = 'PENDING', 'OC checker has no implementation for %r (implementation absent, never fabricated)' % cid
        else:
            try:
                v, ev = fn(organ, a.repo)
            except Exception as ex:  # fail-loud but non-claiming
                v, ev = 'PENDING', 'OC checker internal error: %r' % (ex,)
        v = v if v in counts else 'PENDING'
        if v == 'STALE' and (not isinstance(e, dict) or e.get('kind') != 'census'):
            # census 正典 §6: STALE 第四判词仅 census 类, 非 census 类不可冒领
            v, ev = 'PENDING', 'STALE verdict from non-census kind demoted to PENDING: %r' % cid
        counts[v] += 1
        receipt[str(cid).lower()] = {'verdict': v, 'evidence': _one_line(ev)}

    receipt_path = os.path.join(organ, 'proof-receipt-%s.json' % a.run)
    print('check_organ run=%s organ=%s repo=%s constraints=%s' % (a.run, organ, a.repo, csrc))
    for cid in receipt:
        print('%s %s %s' % (cid, receipt[cid]['verdict'], receipt[cid]['evidence']))
    print('CONSTRAINTS pass=%d fail=%d pend=%d stale=%d' % (
        counts['PASS'], counts['FAIL'], counts['PENDING'], counts['STALE']))
    try:
        with open(receipt_path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(receipt, f, ensure_ascii=False, indent=2)
            f.write('\n')
    except OSError as ex:
        print('check_organ: FAIL-LOUD receipt unwritable at %s: %r' % (receipt_path, ex), file=sys.stderr)
        return 2
    return 0 if counts['FAIL'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
