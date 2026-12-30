#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xlink_query.py · 文档交联查询面（解析唯一入口·读 roots.json）

正典：vlt:xlink/SHARED-BRIEF-XLINK-20261228.md §4（查询合同）+§8.2（别名坐标）+§9.3（--tree）。
- --search "<terms>" | --related <doc> | --backlinks <doc> | --hotspots <doc>
- --tree "<症状文本或判定行>"（无命中→OPEN-REGISTERED <suggested-id>）·--register "<text>"
- --fill <id>（--rx/--docs/--cmds/--note·§9.2 fill 形=新 rev 行补 answer+filled+sig·存量不回改 append-only）
- --out <file>（UTF-8 全量落文件·控制台只出 ASCII 摘要首行）
- 20261229 P1 GBK 三层补丁：L1 main() 顶置 sys.stdout.reconfigure(errors='replace') 防崩降级·L2 --out·L3 新 fill 增 ASCII sig 伴随键
- --tree-selftest ≥5 断言并入总 selftest；--selftest 各命令≥1 断言
- 首行 XLINK-HEAD builder=xlink_build/1 docs=<n>；终行 XLINK-SELFTEST pass=%d fail=%d（selftest 形）
- exit0 ⟺ fail=0。纯 stdlib·零网络·fail-loud。坐标一律 alias:relpath（禁硬地址）。
"""
import sys, os, re, json, math, zlib, tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone

BUILDER = "xlink_build/1"
HERE = os.path.dirname(os.path.abspath(__file__))
TOK = re.compile(r"([A-Za-z0-9_]{2,})|([\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+)")
ALIAS_RE = re.compile(r"^[a-z]+:.+$")

def fail(msg, code=2):
    sys.stderr.write("XLINK-QUERY-FAIL %s\n" % msg)
    sys.exit(code)

def emit(lines, out_path):
    """L2：--out 给定=全量 UTF-8 落文件·控制台只出 ASCII 摘要首行；未给定=逐行 print（行为不变）。"""
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            for ln in lines:
                f.write(ln + "\n")
        print(lines[0] if lines else "XLINK-OUT-EMPTY")
    else:
        for ln in lines:
            print(ln)

# ---------- data loading ----------
def load_all():
    rp = os.path.join(HERE, "roots.json")
    if not os.path.isfile(rp):
        fail("roots.json missing")
    roots = json.load(open(rp, encoding="utf-8"))
    db = os.path.join(roots.get("knowledge", ""), "xlink")
    ipath = os.path.join(db, "index.json")
    vpath = os.path.join(db, "vectors.json")
    if not os.path.isfile(ipath):
        fail("index.json missing at %s (run xlink_build.py first)" % ipath)
    index = json.load(open(ipath, encoding="utf-8"))
    vectors = json.load(open(vpath, encoding="utf-8")) if os.path.isfile(vpath) else None
    ptree = load_ptree(os.path.join(db, "ptree.jsonl")) if os.path.isfile(os.path.join(db, "ptree.jsonl")) else {}
    return roots, index, vectors, ptree, db

def resolve(roots, coord):
    alias, sep, rel = coord.partition(":")
    if alias not in roots or not sep or not rel:
        fail("bad coordinate %r (unknown alias — roots.json governs)" % coord)
    return os.path.join(roots[alias], *rel.split("/"))

def load_ptree(path):
    latest = {}
    with open(path, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            row = json.loads(ln)
            pid = row["id"]
            if pid not in latest or row["rev"] > latest[pid]["rev"]:
                latest[pid] = row
    return latest

# ---------- tokenizer / query vector（与 build 同配方）----------
def tokenize(text):
    feats = []
    for m in TOK.finditer(text):
        a, c = m.group(1), m.group(2)
        if a:
            feats.append(a.lower())
        elif len(c) == 1:
            feats.append(c)
        else:
            for i in range(len(c) - 1):
                feats.append(c[i:i + 2])
    return feats

def query_vector(text, vectors):
    df = vectors.get("df", {})
    n_docs = max(1, sum(1 for v in vectors["docs"].values() if "v" in v))
    tf = Counter(tokenize(text))
    bw = defaultdict(float)
    for feat, c in tf.items():
        b = zlib.crc32(feat.encode("utf-8")) % int(vectors.get("dim", 2048))
        d = df.get(str(b), 0)
        bw[b] += (1.0 + math.log(c)) * math.log(1.0 + float(n_docs) / float(d if d else 1))
    norm = math.sqrt(sum(w * w for w in bw.values())) or 1.0
    return {b: w / norm for b, w in bw.items()}

# ---------- commands ----------
def head_line(index):
    return "XLINK-HEAD builder=%s docs=%d" % (index.get("builder", BUILDER),
                                              index.get("stats", {}).get("docs", len(index.get("docs", []))))

def doc_titles(index):
    return {d["id"]: d.get("title", d["id"]) for d in index["docs"]}

def cmd_search(roots, index, vectors, terms, top=10):
    if not vectors:
        fail("vectors.json missing")
    qv = query_vector(terms, vectors)
    postings = defaultdict(list)
    n = 0
    for did, entry in vectors["docs"].items():
        if "v" not in entry:
            continue
        n += 1
        for b, w in entry["v"].items():
            postings[int(b)].append((did, w))
    acc = defaultdict(float)
    for b, w in qv.items():
        pl = postings.get(b)
        if not pl or len(pl) > 512:
            continue
        for (did, w2) in pl:
            acc[did] += w * w2
    hits = sorted(acc.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    titles = doc_titles(index)
    lines = [head_line(index)]
    for rank, (did, dot) in enumerate(hits, 1):
        lines.append("HIT %d cos=%.4f %s — %s" % (rank, dot, did, titles.get(did, "")))
    if not hits:
        lines.append("NO-HIT (query vector empty or no shared buckets)")
    return lines

def _doc_edges(index, doc_id):
    return [e for e in index["edges"] if e["from"] == doc_id or e["to"] == doc_id]

def _fmt_edge(e, doc_id):
    arrow = "→" if e["from"] == doc_id else "←"
    other = e["to"] if e["from"] == doc_id else e["from"]
    quant = "seed" if e["kind"] != "inferred" else "cos%.2f" % e["weight"]
    return "EDGE %s %s（%s·%s）" % (arrow, other, e["kind"], quant)

def _known_coords(index):
    known = {d["id"] for d in index["docs"]}
    for e in index["edges"]:
        known.add(e["from"])
        known.add(e["to"])
    return known

def cmd_related(roots, index, doc_id):
    if doc_id not in _known_coords(index):
        fail("unknown doc %r (not in index)" % doc_id)
    es = sorted(_doc_edges(index, doc_id),
                key=lambda e: ({"entry-point": 0, "depends": 1, "lineage": 2, "canon-chain": 3,
                                "source-system": 4, "inferred": 5}[e["kind"]],
                               -e["weight"], e["from"], e["to"]))
    lines = [head_line(index)]
    lines += [_fmt_edge(e, doc_id) for e in es] or ["NO-EDGE"]
    return lines

def cmd_backlinks(roots, index, doc_id):
    if doc_id not in _known_coords(index):
        fail("unknown doc %r (not in index)" % doc_id)
    es = sorted((e for e in index["edges"] if e["to"] == doc_id),
                key=lambda e: (e["kind"], -e["weight"], e["from"]))
    lines = [head_line(index)]
    lines += ["EDGE ← %s（%s·%s）" % (e["from"], e["kind"],
                                      "seed" if e["kind"] != "inferred" else "cos%.2f" % e["weight"])
              for e in es] or ["NO-BACKLINK"]
    return lines

def cmd_hotspots(roots, index, doc_id):
    if doc_id not in _known_coords(index):
        fail("unknown doc %r (not in index)" % doc_id)
    es = _doc_edges(index, doc_id)
    deg_in = sum(1 for e in es if e["to"] == doc_id)
    deg_out = sum(1 for e in es if e["from"] == doc_id)
    lines = [head_line(index), "HOTSPOT %s in=%d out=%d" % (doc_id, deg_in, deg_out)]
    ranked = sorted(es, key=lambda e: (-e["weight"], e["kind"], other(e, doc_id)))
    for i, e in enumerate(ranked[:5], 1):
        arrow = "→" if e["from"] == doc_id else "←"
        quant = "seed" if e["kind"] != "inferred" else "cos%.2f" % e["weight"]
        lines.append("HOT %d w=%.2f %s %s（%s·%s）" % (i, e["weight"], arrow, other(e, doc_id),
                                                       e["kind"], quant))
    return lines

def other(e, doc_id):
    return e["to"] if e["from"] == doc_id else e["from"]

# ---------- ptree（§9.3）----------
def node_hit(node, text):
    tl = text.lower()
    return any(t.lower() in tl for t in node.get("match", {}).get("any", []))

def tree_query(text, ptree):
    roots_n = [r for r in ptree.values() if r.get("parent") is None]
    roots_n.sort(key=lambda r: r["id"])
    paths = []
    def dfs(node, chain):
        chain.append(node)
        kids = [ptree[c] for c in node.get("children", []) if c in ptree]
        hit_kids = [k for k in kids if node_hit(k, text)]
        hit_kids.sort(key=lambda k: k["id"])
        if hit_kids:
            for k in hit_kids:
                dfs(k, chain)
        else:
            ans = None
            for nd in reversed(chain):
                if nd.get("answer"):
                    ans = nd
                    break
            paths.append((list(chain), ans, chain[-1]))
        chain.pop()
    for r in roots_n:
        if node_hit(r, text):
            dfs(r, [])
    return paths

def suggested_id(ptree):
    mx = 0
    for pid in ptree:
        m = re.match(r"^PT-(\d+)$", pid)
        if m:
            mx = max(mx, int(m.group(1)))
    return "PT-%03d" % (mx + 1)

def cmd_tree(roots, index, ptree, text):
    paths = tree_query(text, ptree)
    lines = [head_line(index)]
    if not paths:
        sid = suggested_id(ptree)
        lines.append("OPEN-REGISTERED %s (no node matched; --register \"%s\" appends an open slot)"
                     % (sid, text))
        return lines
    answered = 0
    for chain, ans, terminal in paths[:8]:
        lines.append("TREE-PATH " + " → ".join("%s(%s)" % (nd["id"], nd["family"]) for nd in chain))
        if ans:
            answered += 1
            a = ans["answer"]
            lines.append("TREE-ANSWER rx=%s | docs=%s | cmds=%s | note=%s" % (
                ",".join(a.get("rx", [])) or "-",
                ",".join(a.get("docs", [])) or "-",
                ",".join(a.get("cmds", [])) or "-",
                a.get("note", "")))
        else:
            lines.append("OPEN-UNFILLED %s (matched open slot — answer null)" % terminal["id"])
    if not answered:
        lines.append("NO-ANSWER (paths matched but none carries a preset answer)")
    return lines

def cmd_register(roots, db, ptree, text):
    sid = suggested_id(ptree)
    feats = []
    for f in tokenize(text):
        if f not in feats:
            feats.append(f)
    row = {"id": sid, "rev": 1, "parent": None, "family": "查询", "q": text[:120],
           "match": {"any": feats[:12]}, "answer": None, "children": [], "open": True}
    path = os.path.join(db, "ptree.jsonl")
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return ["XLINK-HEAD builder=%s docs=?" % BUILDER,
            "REGISTERED %s (open slot appended to knowledge:xlink/ptree.jsonl)" % sid]

# ---------- ptree fill（§9.2 fill 形·L3 新 fill 增 ASCII sig 伴随键·存量不回改）----------
def make_sig(node_id, rev, answer):
    """L3 ASCII sig 伴随键：fill:<id>:rev<n>:crc32:<%08x>（crc32 特征哈希·确定性·ASCII-only）。"""
    canon = json.dumps(answer, ensure_ascii=True, sort_keys=True).encode("ascii")
    return "fill:%s:rev%d:crc32:%08x" % (node_id, rev, zlib.crc32(canon))

def fill_row(latest, rx, docs, cmds, note, ts):
    """新 rev fill 行（纯函数·不动入参行）：继承 id/family/parent/q/match/children·answer+filled+sig·open=false。"""
    rev = int(latest.get("rev", 1)) + 1
    answer = {"rx": list(rx), "docs": list(docs), "cmds": list(cmds), "note": note}
    row = dict(latest)
    row["rev"] = rev
    row["answer"] = answer
    row["filled"] = ts
    row["sig"] = make_sig(row["id"], rev, answer)
    row["open"] = False
    return row

def cmd_fill(roots, db, ptree, node_id, rx, docs, cmds, note):
    if node_id not in ptree:
        fail("unknown node %r (not in ptree)" % node_id)
    latest = ptree[node_id]
    if not latest.get("open") or latest.get("answer"):
        fail("node %s not an open slot (open=%s answer=%s)"
             % (node_id, latest.get("open"), "set" if latest.get("answer") else "null"))
    for c in docs:
        if not ALIAS_RE.match(c):
            fail("docs coordinate %r violates alias:relpath form (roots.json governs)" % c)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = fill_row(latest, rx, docs, cmds, note, ts)
    path = os.path.join(db, "ptree.jsonl")
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return ["FILLED %s rev=%d sig=%s (appended to knowledge:xlink/ptree.jsonl)"
            % (node_id, row["rev"], row["sig"])]

def opt_list(args, flag):
    if flag not in args:
        return []
    vi = args.index(flag)
    if vi + 1 >= len(args) or args[vi + 1].startswith("--"):
        fail("%s requires a value" % flag)
    return [x for x in args[vi + 1].split(",") if x]

def opt_str(args, flag):
    if flag not in args:
        return ""
    vi = args.index(flag)
    if vi + 1 >= len(args):
        fail("%s requires a value" % flag)
    return args[vi + 1]

# ---------- selftests ----------
def tree_probe_text(ptree):
    """动态取材：取首个有 match.any 的 family 根＋其首个有词面子女，拼探针文本（合同断言不绑死 id）。"""
    r = sorted((n for n in ptree.values()
                if n.get("parent") is None and n.get("match", {}).get("any")
                and n.get("children")), key=lambda n: n["id"])
    if not r:
        return None, None
    root = r[0]
    kids = [ptree[c] for c in root["children"] if c in ptree
            and ptree[c].get("match", {}).get("any")]
    if not kids:
        return root, " ".join(root["match"]["any"][:2])
    kid = kids[0]
    return root, " ".join(root["match"]["any"][:2] + kid["match"]["any"][:2])

def tree_selftest(roots, ptree, db):
    """§9.3 ≥5 断言：family 命中/叶答案束/open 登记/rev 最新生效/坐标别名形（对活树动态断言）。"""
    passed, failed, notes = 0, 0, []

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            notes.append("FAIL " + name)

    # ① family 命中：探针文本命中某 family 根（parent=null）为路径首节
    root, probe = tree_probe_text(ptree)
    check("tree-probe-available", root is not None)
    paths = tree_query(probe or "", ptree)
    hit_family = bool(paths) and any(
        ptree.get(chain[0]["id"], {}).get("parent") is None for chain, _, _ in paths)
    check("tree-family-hit", hit_family)
    # ② 叶答案束：某命中路径携带预置答案（rx/docs/cmds 至少一非空·docs 坐标别名形）
    ans = next((a for _, a, _ in paths if a), None)
    ok_bundle = False
    if ans:
        a = ans["answer"]
        ok_bundle = bool(a.get("rx") or a.get("docs") or a.get("cmds"))
        ok_bundle = ok_bundle and all(ALIAS_RE.match(c) for c in a.get("docs", []))
    check("tree-leaf-answer-bundle", ok_bundle)
    # ③ open 登记（temp 副本零触真盘）
    with tempfile.TemporaryDirectory() as td:
        tpath = os.path.join(td, "ptree.jsonl")
        with open(tpath, "w", encoding="utf-8", newline="\n") as f:
            for pid in sorted(ptree):
                f.write(json.dumps(ptree[pid], ensure_ascii=False, sort_keys=True) + "\n")
        tmp_tree = load_ptree(tpath)
        before = len(tmp_tree)
        sid = suggested_id(tmp_tree)
        row = {"id": sid, "rev": 1, "parent": None, "family": "查询", "q": "selftest 未知症状 xyzzy",
               "match": {"any": ["xyzzy"]}, "answer": None, "children": [], "open": True}
        with open(tpath, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
        after = load_ptree(tpath)
        check("tree-open-register appends+open+null-answer",
              len(after) == before + 1 and after[sid]["open"] is True
              and after[sid]["answer"] is None)
    # ④ rev 最新生效：同 id 两 rev → 取最高 rev
    with tempfile.TemporaryDirectory() as td:
        tpath = os.path.join(td, "ptree.jsonl")
        r1 = dict(ptree.get("PT-001", {"id": "PT-001", "family": "X"}))
        r1a = dict(r1); r1a["rev"] = 1; r1a["q"] = "rev-one"
        r1b = dict(r1); r1b["rev"] = 2; r1b["q"] = "rev-two-latest"
        with open(tpath, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(r1a, ensure_ascii=False) + "\n")
            f.write(json.dumps(r1b, ensure_ascii=False) + "\n")
        latest = load_ptree(tpath)
        check("tree-rev-latest-wins", latest["PT-001"]["q"] == "rev-two-latest"
              and latest["PT-001"]["rev"] == 2)
    # ⑤ 坐标别名形：全树 answer.docs 坐标必合 alias:relpath
    all_alias = True
    for row in ptree.values():
        a = row.get("answer") or {}
        for c in a.get("docs", []):
            if not ALIAS_RE.match(c):
                all_alias = False
    check("tree-coords-alias-form", all_alias)
    # ⑥⑦⑧ 新 fill（L3）：temp 副本零触真盘·新 rev 行补 answer+filled+ASCII sig·append-only 前缀保全·存量不回改
    with tempfile.TemporaryDirectory() as td:
        tpath = os.path.join(td, "ptree.jsonl")
        with open(tpath, "w", encoding="utf-8", newline="\n") as f:
            for pid in sorted(ptree):
                f.write(json.dumps(ptree[pid], ensure_ascii=False, sort_keys=True) + "\n")
        tmp_tree = load_ptree(tpath)
        open_id = next((i for i in sorted(tmp_tree)
                        if tmp_tree[i].get("open") and not tmp_tree[i].get("answer")), None)
        check("tree-fill-open-slot-available", open_id is not None)
        if open_id:
            with open(tpath, "rb") as f:
                before_bytes = f.read()
            lines_f = cmd_fill(roots, td, tmp_tree, open_id, ["RX-18"],
                               ["vlt:docs/USAGE.md"], ["python -I xlink_query.py --tree x"],
                               "selftest fill")
            with open(tpath, "rb") as f:
                after_bytes = f.read()
            frow = load_ptree(tpath)[open_id]
            check("tree-fill-append-only-prefix-preserved",
                  after_bytes.startswith(before_bytes) and len(after_bytes) > len(before_bytes))
            check("tree-fill-sig-ascii-companion",
                  "sig" in frow and frow.get("filled") and frow["open"] is False
                  and all(ord(ch) < 128 for ch in frow["sig"])
                  and frow["rev"] == tmp_tree[open_id]["rev"] + 1
                  and frow["answer"]["rx"] == ["RX-18"]
                  and all(ALIAS_RE.match(c) for c in frow["answer"]["docs"]))
            check("tree-fill-stock-unbackfilled",
                  tmp_tree[open_id]["answer"] is None and "sig" not in tmp_tree[open_id]
                  and all("sig" not in r for pid2, r in tmp_tree.items() if pid2 != open_id)
                  and any(l.startswith("FILLED ") for l in lines_f))
    return passed, failed, notes

def selftest(roots, index, vectors, ptree, db):
    passed, failed, notes = 0, 0, []

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            notes.append("FAIL " + name)

    # search（≥1 断言）
    ls = cmd_search(roots, index, vectors, "PRM 白皮书 faces")
    check("search-head-line", ls[0].startswith("XLINK-HEAD builder=xlink_build/1"))
    check("search-hits-nonempty", any(l.startswith("HIT ") for l in ls))
    check("search-coords-alias", all(ALIAS_RE.match(l.split(" ", 3)[3].split(" — ")[0])
                                     for l in ls if l.startswith("HIT ")))
    # related（≥1 断言）
    lr = cmd_related(roots, index, "vlt:docs/USAGE.md")
    check("related-nonempty", any(l.startswith("EDGE ") for l in lr))
    check("related-alias-form", all(ALIAS_RE.match(l.split()[2]) for l in lr if l.startswith("EDGE ")))
    # backlinks（≥1 断言）
    lb = cmd_backlinks(roots, index, "pkg:faces/prm_pack.py")
    check("backlinks-nonempty", any(l.startswith("EDGE ← ") for l in lb))
    # hotspots（≥1 断言）
    lh = cmd_hotspots(roots, index, "vlt:xlink/SHARED-BRIEF-XLINK-20261228.md")
    check("hotspots-degree-line", any(l.startswith("HOTSPOT ") for l in lh))
    check("hotspots-ranked", any(l.startswith("HOT ") for l in lh))
    # tree（≥5 断言并入总 selftest·§9.3）
    tp, tf_, tn = tree_selftest(roots, ptree, db)
    passed += tp
    failed += tf_
    notes += tn
    # tree 命令形（路径渲染·动态探针）
    _proot, probe = tree_probe_text(ptree)
    lt = cmd_tree(roots, index, ptree, probe or "")
    check("tree-path-rendered", any(l.startswith("TREE-PATH ") for l in lt))
    check("tree-answer-rendered", any(l.startswith("TREE-ANSWER ") for l in lt))
    # 无命中→OPEN-REGISTERED
    lo = cmd_tree(roots, index, ptree, "zzzqqq 完全不在册的词面 xyznonexistent")
    check("tree-open-registered", any(l.startswith("OPEN-REGISTERED PT-") for l in lo))
    return passed, failed, notes

# ---------- main ----------
def main(argv):
    sys.stdout.reconfigure(errors='replace')
    roots, index, vectors, ptree, db = load_all()
    args = list(argv)
    out = None
    out_path = None
    if "--out" in args:
        oi = args.index("--out")
        if oi + 1 >= len(args) or args[oi + 1].startswith("--"):
            fail("--out requires a <file> argument")
        out_path = args[oi + 1]
        del args[oi:oi + 2]
    if "--selftest" in args:
        p, f_, notes = selftest(roots, index, vectors, ptree, db)
        emit(notes + ["XLINK-SELFTEST pass=%d fail=%d" % (p, f_)], out_path)
        sys.exit(0 if f_ == 0 else 1)
    if "--tree-selftest" in args:
        p, f_, notes = tree_selftest(roots, ptree, db)
        emit(notes + ["XLINK-SELFTEST pass=%d fail=%d" % (p, f_)], out_path)
        sys.exit(0 if f_ == 0 else 1)
    if "--search" in args:
        terms = args[args.index("--search") + 1]
        out = cmd_search(roots, index, vectors, terms)
    elif "--related" in args:
        out = cmd_related(roots, index, args[args.index("--related") + 1])
    elif "--backlinks" in args:
        out = cmd_backlinks(roots, index, args[args.index("--backlinks") + 1])
    elif "--hotspots" in args:
        out = cmd_hotspots(roots, index, args[args.index("--hotspots") + 1])
    elif "--tree" in args:
        out = cmd_tree(roots, index, ptree, args[args.index("--tree") + 1])
    elif "--register" in args:
        text = args[args.index("--register") + 1]
        out = cmd_register(roots, db, ptree, text)[1:]
        out = ["XLINK-HEAD builder=%s docs=%d" % (BUILDER, index["stats"]["docs"])] + out
    elif "--fill" in args:
        fi = args.index("--fill")
        if fi + 1 >= len(args) or args[fi + 1].startswith("--"):
            fail("--fill requires a <node-id> argument")
        node_id = args[fi + 1]
        out = cmd_fill(roots, db, ptree, node_id,
                       opt_list(args, "--rx"), opt_list(args, "--docs"),
                       opt_list(args, "--cmds"), opt_str(args, "--note"))
        out = ["XLINK-HEAD builder=%s docs=%d" % (BUILDER, index["stats"]["docs"])] + out
    else:
        fail("no command; use --search/--related/--backlinks/--hotspots/--tree/--register/--fill/--selftest/--tree-selftest")
    emit(out, out_path)
    sys.exit(0)

if __name__ == "__main__":
    main(sys.argv[1:])
