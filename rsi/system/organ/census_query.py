#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""census_query.py -- repo-census 普查库查询器 (SETCI-RSI-ORGAN-001 P4/P5 追加相位 · 普查席 · 2026-12-27)

正典唯一内容源 (逐字遵守·禁自造):
  D:/CI/RSI-SetCI/organ/SHARED-BRIEF-CENSUS-20261227.md  (§4 query 合同 · §5 向量算法)
  D:/CI/RSI-SetCI/organ/SHARED-BRIEF-ORGAN-20261227.md   (纪律全文承)

合同 (正典 §4 逐字):
  argv: census_query.py --census <dir> [--k 8] <cmd> ...
  命令: info <stem> | deps <stem> [--closure] | rdeps <stem> [--closure]
        | impact <stem>        # 下游闭包计数 + 样例<=50
        | search <term...>     # 倒排并集, 按 df 升序排
        | family <prefix>      # 同族词头桶 (family=stem 首段, 精确桶匹配)
        | vector <stem|文本>   # cosine top-k (arg 在库=stem -> 库向量; 否则按文本走 §5 管线;
                               #   引号经 shell 剥离后无从辨认, 故以"是否命中 records"机械判别)
        | stats                # 全库卷: 透明度/分级/认证覆盖 vo newer/族谱/无头件数
        | --selftest           # 每命令各>=1 机械断言; 终行 QUERY-SELFTEST; exit 0 当且仅当 fail=0
  首行: 每次调用首行 `CENSUS-HEAD <sha8> fresh=<true|false>` (vs live HEAD; stale 披露不阻查询)

live HEAD 解析序 (正典未钉实现位; 机械公开, 禁编值):
  1) argv 可选 --repo <path>  (organ 面惯例: check_organ.py / repo_pulse.py 均带 --repo;
     只增可选旗标, 不改 §4 必选合同面);
  2) census-meta.json 附加字段 "repo" (正典 §0 开放 schema 加法演化·消费端忽略未知字段;
     此处只读该已知附加字段, 不依赖其在场);
  3) 皆缺或 git 不可用 -> live HEAD 不可证 -> fresh=false (未证新鲜=按不新鲜披露, 不阻查询)。
  首行 sha8 恒取 census_head 前 8 字符 (库所知之头); census_head 非 40-hex -> fail-loud exit 2。

输出格式 (首行之外自由面·全确定序·只呈事实计数·判词禁输出):
  info   -> record JSON (ensure_ascii=False, indent=2); stem 不在库 -> stderr MISS, exit 2
  deps   -> "DEPS <stem> closure=<0|1> count=<n>" + n 行 "DEP <stem>"   (边方向: [a,b]=a requires b)
  rdeps  -> "RDEPS <stem> closure=<0|1> count=<n>" + n 行 "RDEP <stem>" (required_by 方向)
  impact -> "IMPACT <stem> count=<n>" + min(n,50) 行 "SAMPLE <stem>"   (下游闭包 = rdeps 方向闭包)
  search -> "SEARCH terms=<逗连串> hits=<n>" + n 行 "HIT df=<df> <stem>"
            (df 由 vectors.idf 精确反解 df=round((N+1)*exp(-(idf-1))-1), N=meta.modules;
             并集内 stem 取各匹配项 min df; 按 (df, stem) 升序; 无帖词项 stderr SKIP-TERM 不计)
  family -> "FAMILY <prefix> count=<n>" + n 行 "MEMBER <stem>" (records[*].family 精确桶匹配)
  vector -> "VECTOR query=<arg> mode=<stem|text> k=<k>" + top-k 行 "MATCH <score round4> <stem>"
            (score 降序, stem 升序破平; 负内积截 0 (正典 §5·5), 分数∈[0,1])
  stats  -> "STATS <key>=<int>" 行组: modules/transparency_qed/transparency_defined/
            grade_C/grade_M/grade_T/grade_unmarked/vo_exists/vo_newer/families/headless (各计数>=0)
  selftest 断言集 (正典点名五项逐字 + 按"每命令各>=1"补齐三命令):
            info:   任命中件 record 携 requires 字段
            deps:   出度>=1 件, 直接依赖计数>=1
            rdeps:  入度>=1 件, 直接被依赖计数>=1
            impact: required_by>=1 件, 下游闭包计数>=1           (正典点名)
            search: 词 wall 命中>=1                               (正典点名)
            family: 任件所属族桶计数>=1
            vector: 查询返回 k 条带分数且分数∈[0,1]               (正典点名)
            stats:  各计数>=0                                     (正典点名)
            终行 QUERY-SELFTEST pass=%d fail=%d; exit 0 当且仅当 fail=0;
            断言全部走实命令计算函数 (非复写实现)。

纪律: 零编译 (禁 coqc/rocqworker) · 零网络 · 纯 stdlib · Set 仓只读 (仅 rev-parse)。
"""

import json
import math
import re
import subprocess
import sys
import zlib
from collections import deque
from pathlib import Path

STOPWORDS = frozenset({
    "require", "import", "theorem", "lemma", "definition", "proof", "qed",
    "section", "module", "from", "export", "end", "the", "and", "for", "with",
})
_CAMEL_SPLIT = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_HEX40 = re.compile(r"^[0-9a-fA-F]{40}$")
CENSUS_FILES = (
    "census-meta.json", "census-records.json", "census-graph.json",
    "census-inverted.json", "census-vectors.json",
)
IMPACT_SAMPLE_CAP = 50
EMBED_DIM = 4096
USAGE = (
    "usage: census_query.py --census <dir> [--k 8] [--repo <path>] <cmd> ...\n"
    "  cmd: info <stem> | deps <stem> [--closure] | rdeps <stem> [--closure]\n"
    "       | impact <stem> | search <term...> | family <prefix>\n"
    "       | vector <stem|text> | stats | --selftest"
)


def eprint(*a):
    try:
        sys.stdout.flush()
    except Exception:
        pass
    print(*a, file=sys.stderr)


def die(msg, code=2):
    eprint(f"QUERY-ERROR {msg}")
    sys.exit(code)


# ---------------------------------------------------------------- §5 原语 --

def tokenize(text):
    """正典 §5·1 逐字: 词段切分 + camel 边界切分 -> lower -> len>=3 -> 停用词剔除。
    词段分隔 = 空白+下划线 (§5·1 词段切分意图在文本查询面的忠实实现:
    标识符面 '_' 分隔, 自由文本面空白分隔; 单词标识符两形等价)。"""
    out = []
    for seg in re.split(r"[\s_]+", text):
        for piece in _CAMEL_SPLIT.split(seg):
            tok = piece.lower()
            if len(tok) >= 3 and tok not in STOPWORDS:
                out.append(tok)
    return out


def feature(token):
    """正典 §5·3 逐字: h=zlib.crc32(token utf-8); bucket=h%4096;
    sign=+1 if ((h>>31)&1)==0 else -1 (禁 python 内建 hash)。"""
    h = zlib.crc32(token.encode("utf-8"))
    return h % EMBED_DIM, (1 if ((h >> 31) & 1) == 0 else -1)


def text_query_vector(text, idf_map):
    """正典 §5·5 逐字: 查询文本同管线 (tf=1 · 未见词丢弃) -> 稀疏 L2 归一。"""
    tf = {}
    for tok in tokenize(text):
        tf[tok] = 1  # 正典: tf=1
    vec = {}
    for tok in tf:
        idf = idf_map.get(tok)
        if idf is None:
            continue  # 未见词丢弃
        bucket, sign = feature(tok)
        vec[bucket] = vec.get(bucket, 0.0) + sign * tf[tok] * idf
    nrm = math.sqrt(sum(x * x for x in vec.values()))
    if nrm <= 0.0:
        return {}
    return {b: x / nrm for b, x in vec.items()}


def df_from_idf(idf_val, n_modules):
    """idf=ln((N+1)/(df+1))+1 (正典 §5·2) 的精确反解; 不可解时返回 None。"""
    if idf_val is None or not isinstance(n_modules, int) or n_modules <= 0:
        return None
    df = (n_modules + 1) * math.exp(-(idf_val - 1.0)) - 1.0
    return max(0, int(round(df)))


# ---------------------------------------------------------------- 装载 ----

def load_census(census_dir):
    d = Path(census_dir)
    if not d.is_dir():
        die(f"census dir absent: {d}")
    data = {}
    for name in CENSUS_FILES:
        p = d / name
        if not p.is_file():
            die(f"census file absent: {p}")
        try:
            data[name] = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            die(f"census file unreadable: {p}: {exc}")
    head = data["census-meta.json"].get("census_head")
    if not isinstance(head, str) or not _HEX40.match(head):
        die(f"census_head malformed (expect 40-hex sha): {head!r}")
    if not isinstance(data["census-meta.json"].get("modules"), int):
        die("census-meta.json modules not an int")
    return data


def live_head(repo):
    """git -C <repo> rev-parse HEAD; 不可证时返回 None (fresh=false, 不编值)。"""
    if not repo:
        return None
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    out = proc.stdout.decode("utf-8", "replace").strip()
    return out if _HEX40.match(out) else None


def adjacencies(graph):
    """边方向合同: edge [a,b] = a requires b。out_adj[a]={b}; in_adj[b]={a}。"""
    out_adj, in_adj = {}, {}
    for edge in graph.get("edges", []):
        a, b = edge[0], edge[1]
        out_adj.setdefault(a, set()).add(b)
        in_adj.setdefault(b, set()).add(a)
    return out_adj, in_adj


def closure(adj, start):
    """start 沿 adj 可达集 (不含 start 自身, 除非经环自然可达)。"""
    seen = set()
    dq = deque(adj.get(start, ()))
    while dq:
        cur = dq.popleft()
        if cur in seen:
            continue
        seen.add(cur)
        for nxt in adj.get(cur, ()):
            if nxt not in seen:
                dq.append(nxt)
    return seen


# ------------------------------------------------------- 命令计算函数 ------
# (selftest 与命令行共用同一路径, 非复写实现)

def cmd_info(records, stem):
    return records.get(stem)  # None = MISS


def cmd_deps(records, out_adj, stem, want_closure):
    if stem not in records:
        return None
    items = closure(out_adj, stem) if want_closure else out_adj.get(stem, set())
    return sorted(items)


def cmd_rdeps(records, in_adj, stem, want_closure):
    if stem not in records:
        return None
    items = closure(in_adj, stem) if want_closure else in_adj.get(stem, set())
    return sorted(items)


def cmd_impact(records, in_adj, stem):
    """下游闭包 (required_by 方向) — impact <stem> 的计数面。"""
    if stem not in records:
        return None
    return sorted(closure(in_adj, stem))


def cmd_search(records, inverted, idf_map, n_modules, terms):
    """倒排并集, 按 df 升序排 (stem 升序破平)。返回 ([(stem, df)...], skipped_terms)。"""
    union = {}
    skipped = []
    for term in terms:
        posting = inverted.get(term)
        if posting is None:
            skipped.append(term)
            continue
        df = df_from_idf(idf_map.get(term), n_modules)
        if df is None:
            df = len(posting)  # idf 缺表时的诚实下界 (posting 有 cap 50)
        for stem in posting:
            cur = union.get(stem)
            if cur is None or df < cur:
                union[stem] = df
    ordered = sorted(union.items(), key=lambda kv: (kv[1], kv[0]))
    return ordered, skipped


def cmd_family(records, prefix):
    return sorted(s for s, r in records.items() if r.get("family") == prefix)


def sparse_from_store(store):
    return {int(b): float(v) for b, v in zip(store.get("i", []), store.get("v", []))}


def cmd_vector(records, vectors, arg, k):
    """arg 在库=stem (用库向量); 否则按文本走 §5 查询管线。
    返回 (mode, [(score, stem)...] top-k, score 降序·stem 升序破平, 负内积截 0)。"""
    vecs = vectors.get("vectors", {})
    idf_map = vectors.get("idf", {})
    norms = vectors.get("norm", {})
    if arg in records and arg in vecs:
        mode = "stem"
        qv = sparse_from_store(vecs[arg])
        qnorm = float(norms.get(arg, 1.0)) or 1.0
    else:
        mode = "text"
        qv = text_query_vector(arg, idf_map)
        qnorm = 1.0  # 查询向量已 L2 归一
    if not qv:
        return mode, []
    scored = []
    for stem, store in vecs.items():
        if stem == arg:
            continue
        sv = sparse_from_store(store)
        snorm = float(norms.get(stem, 1.0)) or 1.0
        dot = sum(v * sv[i] for i, v in qv.items() if i in sv)
        scored.append((max(0.0, dot) / (qnorm * snorm), stem))  # 负内积截 0
    scored.sort(key=lambda t: (-t[0], t[1]))
    return mode, scored[:k]


def cmd_stats(records):
    def sec(r, name, key):
        val = (r.get(name) or {}).get(key, 0)
        return val if isinstance(val, int) and not isinstance(val, bool) else 0

    return {
        "modules": len(records),
        "transparency_qed": sum(sec(r, "transparency", "qed_lines") for r in records.values()),
        "transparency_defined": sum(sec(r, "transparency", "defined_lines") for r in records.values()),
        "grade_C": sum(sec(r, "grade", "C") for r in records.values()),
        "grade_M": sum(sec(r, "grade", "M") for r in records.values()),
        "grade_T": sum(sec(r, "grade", "T") for r in records.values()),
        "grade_unmarked": sum(sec(r, "grade", "unmarked") for r in records.values()),
        "vo_exists": sum(1 for r in records.values() if (r.get("vo") or {}).get("exists") is True),
        "vo_newer": sum(1 for r in records.values() if (r.get("vo") or {}).get("newer_than_src") is True),
        "families": len({r.get("family") for r in records.values() if r.get("family")}),
        "headless": sum(1 for r in records.values() if sec(r, "header", "five_field") == 0),
    }


# ---------------------------------------------------------------- selftest -

def run_selftest(records, out_adj, in_adj, inverted, vectors, n_modules, k):
    stems = sorted(records)
    checks = []  # (name, ok, evidence)

    def add(name, ok, ev):
        checks.append((name, bool(ok), ev))

    # info (正典点名): 命中件有 requires 字段
    s0 = stems[0] if stems else None
    rec0 = records.get(s0) if s0 else None
    add("info", isinstance(rec0, dict) and isinstance(rec0.get("requires"), list),
        f"{s0} requires={len(rec0.get('requires') or [])}" if rec0 else "records empty")

    # deps: 出度>=1 件, 直接依赖计数>=1
    d_stem = next((s for s in stems if out_adj.get(s)), None)
    deps = cmd_deps(records, out_adj, d_stem, False) if d_stem else None
    add("deps", bool(deps), f"{d_stem} direct_deps={len(deps or [])}")

    # rdeps: 入度>=1 件, 直接被依赖计数>=1
    r_stem = next((s for s in stems if in_adj.get(s)), None)
    rdeps = cmd_rdeps(records, in_adj, r_stem, False) if r_stem else None
    add("rdeps", bool(rdeps), f"{r_stem} direct_rdeps={len(rdeps or [])}")

    # impact (正典点名): required_by>=1 件, 下游闭包计数>=1
    impact = cmd_impact(records, in_adj, r_stem) if r_stem else None
    add("impact", bool(impact), f"{r_stem} impact_count={len(impact or [])}")

    # search (正典点名): 词 wall 命中>=1
    hits, skipped = cmd_search(records, inverted, vectors.get("idf", {}), n_modules, ["wall"])
    add("search", len(hits) >= 1, f"term=wall hits={len(hits)} skipped={skipped}")

    # family: 任件所属族桶计数>=1
    fam0 = (rec0 or {}).get("family") if rec0 else None
    fam = cmd_family(records, fam0) if fam0 else None
    add("family", bool(fam), f"family={fam0} count={len(fam or [])}")

    # vector (正典点名): 返回 k 条带分数且分数∈[0,1]
    vecs = vectors.get("vectors", {})
    v_stem = next((s for s in stems if s in vecs), None)
    if v_stem:
        mode, scored = cmd_vector(records, vectors, v_stem, k)
        expect = min(k, len(vecs) - 1)
        in_range = all(0.0 <= round(sc, 4) <= 1.0 for sc, _ in scored)
        add("vector", mode == "stem" and len(scored) == expect and in_range,
            f"stem={v_stem} rows={len(scored)} expect={expect} scores_in_[0,1]={in_range}")
    else:
        add("vector", False, "no stored vectors")

    # stats (正典点名): 各计数>=0
    counts = cmd_stats(records)
    add("stats", bool(counts) and all(isinstance(v, int) and v >= 0 for v in counts.values()),
        " ".join(f"{kk}={vv}" for kk, vv in sorted(counts.items())))

    for name, ok, ev in checks:
        print(f"SELFTEST {name} {'PASS' if ok else 'FAIL'} {ev}")
    npass = sum(1 for _, ok, _ in checks if ok)
    nfail = len(checks) - npass
    print(f"QUERY-SELFTEST pass={npass} fail={nfail}")
    return nfail


# ---------------------------------------------------------------- main -----

def parse_argv(argv):
    census = None
    k = 8
    repo = None
    rest = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--census":
            if i + 1 >= len(argv):
                die("missing value for --census")
            census = argv[i + 1]
            i += 2
        elif a == "--k":
            if i + 1 >= len(argv):
                die("missing value for --k")
            try:
                k = int(argv[i + 1])
            except ValueError:
                die(f"--k not an int: {argv[i + 1]}")
            if k < 1:
                die(f"--k must be >=1: {k}")
            i += 2
        elif a == "--repo":
            if i + 1 >= len(argv):
                die("missing value for --repo")
            repo = argv[i + 1]
            i += 2
        elif a == "--":
            rest.extend(argv[i + 1:])
            break
        else:
            rest.append(a)
            i += 1
    return census, k, repo, rest


def one_arg(cmd, cargs):
    if len(cargs) != 1:
        die(f"cmd {cmd} expects exactly 1 argument, got {cargs}\n{USAGE}")
    return cargs[0]


def stem_arg(cmd, cargs):
    want_closure = False
    pos = []
    for a in cargs:
        if a == "--closure":
            want_closure = True
        else:
            pos.append(a)
    if len(pos) != 1:
        die(f"cmd {cmd} expects exactly 1 stem (+optional --closure), got {cargs}\n{USAGE}")
    return pos[0], want_closure


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    census, k, repo, rest = parse_argv(argv)
    if census is None:
        die(f"--census <dir> required\n{USAGE}")
    if not rest:
        die(f"no cmd\n{USAGE}")
    cmd, cargs = rest[0], rest[1:]
    known = {"info", "deps", "rdeps", "impact", "search", "family", "vector", "stats"}
    if cmd != "--selftest" and cmd not in known:
        die(f"unknown cmd: {cmd}\n{USAGE}")

    data = load_census(census)
    meta = data["census-meta.json"]
    records = data["census-records.json"]
    graph = data["census-graph.json"]
    inverted = data["census-inverted.json"]
    vectors = data["census-vectors.json"]
    out_adj, in_adj = adjacencies(graph)
    n_modules = meta["modules"]

    # 首行 (正典 §4): CENSUS-HEAD <sha8> fresh=<true|false>
    head = meta["census_head"]
    lh = live_head(repo or meta.get("repo"))
    fresh = lh is not None and lh == head
    print(f"CENSUS-HEAD {head[:8]} fresh={'true' if fresh else 'false'}")

    if cmd == "--selftest":
        nfail = run_selftest(records, out_adj, in_adj, inverted, vectors, n_modules, k)
        sys.exit(0 if nfail == 0 else 1)

    if cmd == "info":
        stem = one_arg(cmd, cargs)
        rec = cmd_info(records, stem)
        if rec is None:
            eprint(f"MISS {stem}")
            sys.exit(2)
        print(json.dumps(rec, ensure_ascii=False, indent=2))

    elif cmd in ("deps", "rdeps"):
        stem, want_closure = stem_arg(cmd, cargs)
        adj = out_adj if cmd == "deps" else in_adj
        items = (cmd_deps if cmd == "deps" else cmd_rdeps)(records, adj, stem, want_closure)
        if items is None:
            eprint(f"MISS {stem}")
            sys.exit(2)
        tag = cmd.upper()  # DEPS / RDEPS
        print(f"{tag} {stem} closure={1 if want_closure else 0} count={len(items)}")
        for s in items:
            print(f"{tag[:-1]} {s}")

    elif cmd == "impact":
        stem = one_arg(cmd, cargs)
        items = cmd_impact(records, in_adj, stem)
        if items is None:
            eprint(f"MISS {stem}")
            sys.exit(2)
        print(f"IMPACT {stem} count={len(items)}")
        for s in items[:IMPACT_SAMPLE_CAP]:  # 正典: 样例<=50
            print(f"SAMPLE {s}")

    elif cmd == "search":
        if not cargs:
            die(f"search expects >=1 term\n{USAGE}")
        hits, skipped = cmd_search(records, inverted, vectors.get("idf", {}), n_modules, cargs)
        for term in skipped:
            eprint(f"SKIP-TERM {term} (no postings)")
        print(f"SEARCH terms={','.join(cargs)} hits={len(hits)}")
        for stem, df in hits:
            print(f"HIT df={df} {stem}")

    elif cmd == "family":
        prefix = one_arg(cmd, cargs)
        members = cmd_family(records, prefix)
        print(f"FAMILY {prefix} count={len(members)}")
        for s in members:
            print(f"MEMBER {s}")

    elif cmd == "vector":
        arg = one_arg(cmd, cargs)
        mode, scored = cmd_vector(records, vectors, arg, k)
        print(f"VECTOR query={arg} mode={mode} k={k} hits={len(scored)}")
        for score, stem in scored:
            print(f"MATCH {round(score, 4):.4f} {stem}")

    elif cmd == "stats":
        counts = cmd_stats(records)
        for key in sorted(counts):
            print(f"STATS {key}={counts[key]}")

    sys.exit(0)


if __name__ == "__main__":
    main(sys.argv[1:])
