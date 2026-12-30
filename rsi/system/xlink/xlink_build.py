#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xlink_build.py · 文档交联铸造面（builder=xlink_build/1）

正典：vlt:xlink/SHARED-BRIEF-XLINK-20261228.md §4+§8+§9（v2/v3 增补冲突处胜）。
- 扫 scope（pkg/vlt/skl 尾块域）＋经验域节点（knowledge/repo/attnexp·index-only 零触）
- 向量配方＝crc32 特征哈希 TF-IDF 稀疏·dim=2048（禁 python 内建 hash·与 organ census 同源思路）
- 发 INDEX.md/index.json/vectors.json 至 knowledge:xlink/（§8 v2 家址）→尾块注入/置换（scoped only）
- emitted 字节确定性（禁 volatile 时戳）·幂等自证（连跑两次 emitted 全同）·零侵入律断言
- 纯 stdlib·零网络·fail-loud。终行：XLINK-BUILT docs=%d edges=%d seed=%d inferred=%d secs=%.1f
"""
import sys, os, re, json, math, zlib, time
from collections import Counter, defaultdict

BUILDER = "xlink_build/1"
DIM = 2048
TOP_FEATURES = 160            # per-doc kept buckets (deterministic: weight desc, bucket asc)
NOVEC_BYTES = 300 * 1024      # >300KB → novec（§8.3）
INFER_PER_DOC = 3             # L1 推断边 top-3（§3）
BUCKET_POSTING_CAP = 512      # inference window: larger buckets skipped (deterministic rule)
TAIL_MAX_ENTRIES = 5
SEED_KIND_ORDER = {"entry-point": 0, "depends": 1, "lineage": 2, "canon-chain": 3,
                   "source-system": 4, "inferred": 5}
BEGIN = "<!-- xlink:auto-v1 begin · builder=xlink_build/1 · 机械生成·rebuild 置换本块·既有字节零改动 -->"
END = "<!-- xlink:auto-v1 end -->"
CIRC = "①②③④⑤"
HERE = os.path.dirname(os.path.abspath(__file__))
QUERY_CMD = "python -I D:/CI/RSI-SetCI/xlink/xlink_query.py"
QUERY_LINE = ("检索：`%s --search \"<本文档标题词>\"` ｜ 总索引：`knowledge:xlink/INDEX.md`"
              " ｜ 排查树：`%s --tree \"<症状>\"`" % (QUERY_CMD, QUERY_CMD))
DB_FACES = ("INDEX.md", "index.json", "vectors.json")

def fail(msg):
    sys.stderr.write("XLINK-BUILD-FAIL %s\n" % msg)
    sys.exit(2)

def read_text(path):
    # newline=""：字节忠实读入（禁 universal-newline 拍平 CRLF——20261229 修复：
    # 前席实测判例 cw-dispatch-protocol/SKILL.md 被拍平 304 字节即此 bug 所致）
    try:
        with open(path, encoding="utf-8", newline="") as f:
            return f.read()
    except UnicodeDecodeError as exc:
        fail("non-utf-8 scoped/corpus file %s: %s" % (path, exc))

# ---------- roots / coordinates ----------
def load_roots():
    p = os.path.join(HERE, "roots.json")
    if not os.path.isfile(p):
        fail("roots.json missing at %s" % p)
    with open(p, encoding="utf-8") as f:
        return json.load(f)

def resolve(roots, coord):
    alias, sep, rel = coord.partition(":")
    if alias not in roots or not sep or not rel:
        fail("bad coordinate %r (unknown alias or missing relpath)" % coord)
    return os.path.join(roots[alias], *rel.split("/"))

# ---------- scanning ----------
def is_bak(name):
    return ".bak" in name or name.startswith(".")

def scan_docs(roots):
    docs = []

    def add(root_alias, relpath, scope):
        docs.append({"id": "%s:%s" % (root_alias, relpath.replace(os.sep, "/")),
                     "path": os.path.join(roots[root_alias], *relpath.split("/")),
                     "scope": scope, "root": root_alias})

    pkg = roots["pkg"]                                  # §1A：排 dist/ lineage/ *.bak* __pycache__
    for dp, dns, fns in os.walk(pkg):
        dns[:] = [d for d in dns if d not in ("dist", "lineage", "__pycache__") and not is_bak(d)]
        for fn in fns:
            if fn.endswith(".md") and not is_bak(fn):
                add("pkg", os.path.relpath(os.path.join(dp, fn), pkg), "scoped")
    vlt = roots["vlt"]                                  # §1B：排 organ/adversary/ organ/state/ *.bak*
    for dp, dns, fns in os.walk(vlt):
        dns[:] = [d for d in dns if d != "__pycache__" and not is_bak(d)]
        for fn in fns:
            if not fn.endswith(".md") or is_bak(fn):
                continue
            rel = os.path.relpath(os.path.join(dp, fn), vlt).replace(os.sep, "/")
            if rel.startswith("organ/adversary/") or rel.startswith("organ/state/"):
                continue
            add("vlt", rel, "scoped")
    skl = roots["skl"]                                  # §1C：SKILL.md
    for dp, dns, fns in os.walk(skl):
        dns[:] = [d for d in dns if d != "__pycache__" and not is_bak(d)]
        for fn in fns:
            if fn.endswith(".md") and not is_bak(fn):
                add("skl", os.path.relpath(os.path.join(dp, fn), skl), "scoped")
    # 经验域（§8.3·index-only 零触）
    knw = roots["knowledge"]
    cards = os.path.join(knw, "cards")
    if os.path.isdir(cards):
        for fn in os.listdir(cards):
            if fn.endswith(".md") and not is_bak(fn):
                add("knowledge", "cards/" + fn, "exp")
    kdocs = os.path.join(knw, "docs")
    if os.path.isdir(kdocs):
        for fn in os.listdir(kdocs):
            if fn.endswith(".md") and not is_bak(fn):
                add("knowledge", "docs/" + fn, "exp")
    kskills = os.path.join(knw, "skills")
    if os.path.isdir(kskills):
        for dn in sorted(os.listdir(kskills)):
            full = os.path.join(kskills, dn)
            if os.path.isdir(full) and not is_bak(dn):
                if os.path.isfile(os.path.join(full, "SKILL.md")):
                    add("knowledge", "skills/%s/SKILL.md" % dn, "exp")
    for fn in sorted(os.listdir(knw)):
        if fn.endswith(".md") and not is_bak(fn):
            add("knowledge", fn, "exp")
    add("repo", "docs/exp-ledger.jsonl", "exp")         # 单节点·入口边（§8.3）
    axp = roots["attnexp"]
    for dp, dns, fns in os.walk(axp):
        dns[:] = [d for d in dns if d != "__pycache__" and not is_bak(d)]
        for fn in fns:
            if fn.endswith(".md") and not is_bak(fn):
                add("attnexp", os.path.relpath(os.path.join(dp, fn), axp), "exp")
    docs = [d for d in docs if not d["id"].startswith("knowledge:xlink/")]  # DB 面（emitted）不入语料
    docs.sort(key=lambda d: d["id"])
    seen = set()
    for d in docs:
        if d["id"] in seen:
            fail("duplicate doc id %s" % d["id"])
        seen.add(d["id"])
    return docs

# ---------- vectors ----------
TOK = re.compile(r"([A-Za-z0-9_]{2,})|([\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+)")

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

def title_of(text, doc_id):
    for ln in text.split("\n")[:40]:
        s = ln.strip()
        if s.startswith("# "):
            return s[2:].strip()
    return doc_id.rsplit("/", 1)[-1]

def load_registry(roots):
    p = resolve(roots, "knowledge:xlink/registry.jsonl")
    if not os.path.isfile(p):
        fail("registry.jsonl missing at %s" % p)
    edges = []
    with open(p, encoding="utf-8") as f:
        for ln in f:
            ln = ln.strip()
            if not ln:
                continue
            row = json.loads(ln)
            kind = row.get("kind")
            if kind not in SEED_KIND_ORDER or kind == "inferred":
                fail("registry row bad kind: %r" % kind)
            for k in ("ts", "from", "to", "kind", "note"):
                if k not in row:
                    fail("registry row missing %s" % k)
            edges.append({"from": row["from"], "to": row["to"], "kind": kind,
                          "weight": 1.0, "note": row["note"]})
    if len(edges) < 30:
        fail("registry seed edges %d < 30 (§3)" % len(edges))
    return edges

def strip_tail_block(text):
    """剥文档尾部 marker 块（END 后全空白才算尾块）；中部样例不剥。向量化只吃剥块正文——
    尾块不反馈入向量/倒排/图索引，build 即成剥块语料的纯函数（跨次不动点）。"""
    lines = text.split("\n")
    bi = ei = None
    for i, ln in enumerate(lines):
        if ln.strip() == BEGIN:
            bi = i
        elif ln.strip() == END:
            ei = i
    if bi is not None and ei is not None and ei > bi and \
            all(not x.strip() for x in lines[ei + 1:]):
        return "\n".join(lines[:bi] + lines[ei + 1:])
    return text

def build_vectors(docs):
    """crc32 特征哈希 TF-IDF 稀疏 dim=2048。返回 vecs/df/novec/titles/n_vec。"""
    total = len(docs)
    tf_list, titles, novec = [], {}, set()
    for d in docs:
        size = os.path.getsize(d["path"])
        if size > NOVEC_BYTES:
            novec.add(d["id"])
            tf_list.append(None)
            titles[d["id"]] = d["id"].rsplit("/", 1)[-1]
            continue
        text = read_text(d["path"])
        titles[d["id"]] = title_of(text, d["id"])
        tf_list.append(Counter(tokenize(strip_tail_block(text))))
    df_feat = Counter()
    for tf in tf_list:
        if tf:
            for feat in tf:
                df_feat[feat] += 1
    raw = []
    for tf in tf_list:
        if tf is None:
            raw.append(None)
            continue
        bw = defaultdict(float)
        for feat, c in tf.items():
            b = zlib.crc32(feat.encode("utf-8")) % DIM     # 特征哈希= crc32·禁内建 hash
            bw[b] += (1.0 + math.log(c)) * math.log(1.0 + float(total) / float(df_feat[feat]))
        raw.append(bw)
    vecs = {}
    for d, bw in zip(docs, raw):
        if bw is None:
            continue
        norm = math.sqrt(sum(w * w for w in bw.values())) or 1.0
        items = sorted(((b, w / norm) for b, w in bw.items()),
                       key=lambda kv: (-kv[1], kv[0]))[:TOP_FEATURES]
        vecs[d["id"]] = {b: round(w, 6) for b, w in items}
    bucket_df = Counter()
    for v in vecs.values():
        for b in v:
            bucket_df[b] += 1
    return vecs, dict(bucket_df), novec, titles, len(vecs)

# ---------- L1 inferred edges（§3：余弦 top-3·kind=inferred）----------
def infer_edges(docs, vecs):
    ids = [d["id"] for d in docs]
    postings = defaultdict(list)
    for k, d in enumerate(docs):
        v = vecs.get(d["id"])
        if v:
            for b, w in v.items():
                postings[b].append((k, w))
    best = {}
    for k, d in enumerate(docs):
        v = vecs.get(d["id"])
        if not v:
            continue
        acc = defaultdict(float)
        for b, w in v.items():
            pl = postings.get(b)
            if not pl or len(pl) > BUCKET_POSTING_CAP:
                continue
            for (j, wj) in pl:
                if j != k:
                    acc[j] += w * wj
        for j, dot in sorted(acc.items(), key=lambda kv: (-kv[1], ids[kv[0]]))[:INFER_PER_DOC]:
            if dot > 0.01:
                # 无向对去重：端点排序规范化，同一文档对只留最高权重一条推断边
                a, c = sorted((ids[k], ids[j]))
                key = (a, c, "inferred")
                w4 = round(dot, 4)
                if key not in best or w4 > best[key]["weight"]:
                    best[key] = {"from": a, "to": c, "kind": "inferred",
                                 "weight": w4, "note": ""}
    return sorted(best.values(), key=lambda e: (e["from"], e["to"], e["kind"]))

# ---------- tail blocks（§2 格式逐字·§8.2 别名坐标·§9.4 排查树行）----------
def doc_edges(doc_id, seed_edges, inferred_edges):
    """§3 尾块律（20261229 builder 席修正）：只放种子边＋权重最高 1 条推断边。
    种子边按 kind 序排（entry-point>depends>lineage>canon-chain>source-system）·整体 top≤5；
    推断边取权最高一条（并列以坐标序定一）·他端已列于种子条目者去重不重排。"""
    es = [e for e in seed_edges if e["from"] == doc_id or e["to"] == doc_id]
    es.sort(key=lambda e: (SEED_KIND_ORDER[e["kind"]], -e["weight"], e["from"], e["to"]))
    es = es[:TAIL_MAX_ENTRIES]
    if len(es) < TAIL_MAX_ENTRIES:
        listed = {other_end(e, doc_id) for e in es}
        cands = [e for e in inferred_edges
                 if (e["from"] == doc_id or e["to"] == doc_id)
                 and other_end(e, doc_id) not in listed]
        if cands:
            es.append(min(cands, key=lambda e: (-e["weight"], e["from"], e["to"])))
    return es

def render_entries(doc_id, entries):
    if not entries:
        return None
    parts = []
    for i, e in enumerate(entries):
        other = e["to"] if e["from"] == doc_id else e["from"]
        quant = "seed" if e["kind"] != "inferred" else "cos%.2f" % e["weight"]
        parts.append("%s`%s`（%s·%s）" % (CIRC[i], other, e["kind"], quant))
    return "**关联索引（xlink）** " + "".join(parts) + \
           "（top≤5·种子边优先按 kind 序 entry-point>depends>lineage>canon-chain>source-system>inferred）"

def render_block(entries):
    lines = [BEGIN]
    entries_line = render_entries(CUR_DOC[0], entries)
    if entries_line:
        lines.append(entries_line)
    lines.append(QUERY_LINE)
    lines.append(END)
    return "\n".join(lines) + "\n"

CUR_DOC = [""]

def apply_block(original_text, block_lines):
    """返回 (new_text, mode, ok)。零侵入断言内建：前缀逐行相等＋剥块后文本相等。

    既有尾块判定=END 行之后全部为空白行（文档尾部的 marker 块才算既有尾块）；
    文档中部的 marker 行（如正典 §2 的格式样例围栏）不是尾块，一律文末追加。
    """
    lines = original_text.split("\n")
    bi = ei = None
    for i, ln in enumerate(lines):
        if ln.strip() == BEGIN:
            bi = i
        elif ln.strip() == END:
            ei = i
    tail_is_block = (bi is not None and ei is not None and ei > bi
                     and all(not x.strip() for x in lines[ei + 1:]))
    if tail_is_block:
        new_lines = lines[:bi] + block_lines + lines[ei + 1:]
        restored = new_lines[:bi] + lines[bi:ei + 1] + new_lines[bi + len(block_lines):]
        stripped_old = "\n".join(lines[:bi] + lines[ei + 1:])
        stripped_new = "\n".join(new_lines[:bi] + new_lines[bi + len(block_lines):])
        ok = (restored == lines) and (stripped_new == stripped_old)
        return "\n".join(new_lines), "replace", ok
    head = original_text if original_text.endswith("\n") else original_text + "\n"
    new_text = head + "\n".join(block_lines) + "\n"
    ok = new_text.startswith(original_text)          # append 只增不改·前缀=原文字节整体
    return new_text, "append", ok

# ---------- emission ----------
def entry_quant(e):
    return "seed" if e["kind"] != "inferred" else "cos%.2f" % e["weight"]

def other_end(e, doc_id):
    return e["to"] if e["from"] == doc_id else e["from"]

def emit_faces(roots, docs, titles, novec, seed_edges, inferred_edges, vecs, bucket_df, size_of):
    all_edges = sorted(seed_edges + inferred_edges,
                       key=lambda e: (e["from"], e["to"], e["kind"]))
    index = {
        "schema": "xlink-index/1", "builder": BUILDER, "roots": roots,
        "docs": [{"id": d["id"], "root": d["root"], "scope": d["scope"],
                  "title": titles[d["id"]], "bytes": size_of(d),
                  "tail": d["scope"] == "scoped", "novec": d["id"] in novec}
                 for d in docs],
        "edges": all_edges,
        "stats": {"docs": len(docs), "edges": len(all_edges), "seed": len(seed_edges),
                  "inferred": len(inferred_edges), "novec": len(novec),
                  "scoped": sum(1 for d in docs if d["scope"] == "scoped"),
                  "exp_nodes": sum(1 for d in docs if d["scope"] == "exp")},
    }
    index_bytes = json.dumps(index, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8")
    vectors = {
        "schema": "xlink-vectors/1", "builder": BUILDER, "dim": DIM,
        "recipe": "crc32-feature-hash-tfidf-sparse",
        "df": {str(b): bucket_df[b] for b in sorted(bucket_df)},
        "docs": {d["id"]: ({"novec": True} if d["id"] in novec
                           else {"v": {str(b): vecs[d["id"]][b] for b in sorted(vecs[d["id"]])}})
                 for d in docs},
    }
    vectors_bytes = json.dumps(vectors, ensure_ascii=False, sort_keys=True,
                               separators=(",", ":")).encode("utf-8")
    lines = ["# XLINK 总索引 · builder=%s" % BUILDER,
             "> 机械生成·rebuild 置换·字节确定性（零 volatile 时戳）·坐标=roots.json 别名形（§8.2）·解析唯一入口=xlink_query",
             "",
             "统计：docs=%d edges=%d seed=%d inferred=%d novec=%d 尾块域=%d 经验域=%d（index-only 零触）" % (
                 len(docs), len(all_edges), len(seed_edges), len(inferred_edges),
                 len(novec), index["stats"]["scoped"], index["stats"]["exp_nodes"]),
             "", "## scoped（尾块在册·pkg/vlt/skl）", ""]
    for d in docs:
        if d["scope"] != "scoped":
            continue
        es = doc_edges(d["id"], seed_edges, inferred_edges)
        parts = "".join("%s`%s`（%s·%s）" % (CIRC[i], other_end(e, d["id"]), e["kind"],
                                             entry_quant(e)) for i, e in enumerate(es))
        if parts:
            lines.append("- `%s` — %s" % (d["id"], parts))
        else:
            lines.append("- `%s` —（无关联件·块留检索+总索引两行）" % d["id"])
    lines += ["", "## 经验域（index-only·零触·KNW/AEXP 禁写·§8.3）", ""]
    domains = Counter(d["id"].split("/", 1)[0] for d in docs if d["scope"] == "exp")
    lines.append("- " + " · ".join("%s × %d" % (k, v) for k, v in sorted(domains.items())))
    nv = sorted(novec)
    lines.append(("- novec（>300KB 豁免向量）：`%s`" % "` · `".join(nv)) if nv else "- novec：（无）")
    ptree_path = resolve(roots, "knowledge:xlink/ptree.jsonl")
    fam_nodes, fam_open, n_pt = Counter(), Counter(), 0
    if os.path.isfile(ptree_path):
        latest = {}
        with open(ptree_path, encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln:
                    continue
                row = json.loads(ln)
                pid = row["id"]
                if pid not in latest or row["rev"] > latest[pid]["rev"]:
                    latest[pid] = row
        for row in latest.values():
            n_pt += 1
            fam_nodes[row["family"]] += 1
            if row.get("open"):
                fam_open[row["family"]] += 1
    lines += ["", "## 问题树（ptree.jsonl·§9）", "",
              "| family | 节点数 | open 数 |", "|---|---|---|"]
    for fam in sorted(fam_nodes):
        lines.append("| %s | %d | %d |" % (fam, fam_nodes[fam], fam_open.get(fam, 0)))
    lines.append("| 合计 | %d | %d |" % (n_pt, sum(fam_open.values())))
    lines.append("")
    faces = {"index.json": index_bytes, "vectors.json": vectors_bytes,
             "INDEX.md": "\n".join(lines).encode("utf-8")}
    return faces, all_edges

def tail_plans(docs, seed_edges, inferred_edges):
    plans = []
    for d in docs:
        if d["scope"] != "scoped":
            continue
        CUR_DOC[0] = d["id"]
        block = render_block(doc_edges(d["id"], seed_edges, inferred_edges))
        original = read_text(d["path"])
        new, mode, ok = apply_block(original, block.rstrip("\n").split("\n"))
        if not ok:
            fail("zero-intrusion assertion failed for %s" % d["id"])
        plans.append({"id": d["id"], "path": d["path"], "new": new, "mode": mode})
    CUR_DOC[0] = ""
    return plans

def main():
    t0 = time.time()
    roots = load_roots()
    docs = scan_docs(roots)
    seed_edges = load_registry(roots)
    for e in seed_edges:
        for c in (e["from"], e["to"]):
            if c.split(":", 1)[0] not in roots:
                fail("seed edge unknown alias in %r" % c)
    vecs, bucket_df, novec, titles, n_vec = build_vectors(docs)
    inferred_edges = infer_edges(docs, vecs)
    plans1 = tail_plans(docs, seed_edges, inferred_edges)
    # 尺寸=构建后态（scoped=剥前缀＋新块的字节长；余者=盘上现尺寸）→ 迁移态伪差禁绝
    plan_by_id = {p["id"]: p for p in plans1}
    def size_of(d):
        if d["id"] in plan_by_id:
            return len(plan_by_id[d["id"]]["new"].encode("utf-8"))
        return os.path.getsize(d["path"])
    faces1, all_edges1 = emit_faces(roots, docs, titles, novec, seed_edges, inferred_edges, vecs, bucket_df, size_of)
    # 幂等自证（§4）：独立第二遍全量重算，emitted 字节必须全同
    vecs2, bdf2, novec2, titles2, _ = build_vectors(docs)
    inf2 = infer_edges(docs, vecs2)
    plans2 = tail_plans(docs, seed_edges, inf2)
    plan2_by_id = {p["id"]: p for p in plans2}
    def size_of2(d):
        if d["id"] in plan2_by_id:
            return len(plan2_by_id[d["id"]]["new"].encode("utf-8"))
        return os.path.getsize(d["path"])
    faces2, all_edges2 = emit_faces(roots, docs, titles2, novec2, seed_edges, inf2, vecs2, bdf2, size_of2)
    for k in faces1:
        if faces1[k] != faces2[k]:
            fail("idempotency self-proof: face %s differs" % k)
    if all_edges1 != all_edges2 or len(plans1) != len(plans2):
        fail("idempotency self-proof: edge/tail plan differs")
    for p1, p2 in zip(plans1, plans2):
        if p1["new"] != p2["new"]:
            fail("idempotency self-proof: tail %s differs" % p1["id"])
    # 落盘：DB 家址=knowledge:xlink/（§8.1）＋尾块（scoped only）
    db_dir = os.path.join(roots["knowledge"], "xlink")
    if not os.path.isdir(db_dir):
        os.makedirs(db_dir)
    written = set()
    for name in DB_FACES:
        p = os.path.abspath(os.path.join(db_dir, name))
        with open(p, "wb") as f:
            f.write(faces1[name])
        written.add(p)
    modes = Counter()
    scoped_paths = {os.path.abspath(d["path"]) for d in docs if d["scope"] == "scoped"}
    for p in plans1:
        with open(os.path.abspath(p["path"]), "w", encoding="utf-8", newline="") as f:
            f.write(p["new"])
        written.add(os.path.abspath(p["path"]))
        modes[p["mode"]] += 1
    for w in written:   # 写路径白名单断言：scoped 尾块 ∪ knowledge:xlink 三面，绝无他处
        if w in scoped_paths:
            continue
        if os.path.dirname(w) == os.path.abspath(db_dir) and os.path.basename(w) in DB_FACES:
            continue
        fail("write outside whitelist: %s" % w)
    print("ZERO-INTRUSION prefix assertion docs=%d (replace=%d append=%d)" %
          (len(plans1), modes.get("replace", 0), modes.get("append", 0)))
    print("IDEMPOTENT double-pass emitted bytes identical (faces=3 tails=%d)" % len(plans1))
    print("VECTORIZED crc32-tfidf dim=%d docs=%d novec=%d" % (DIM, n_vec, len(novec)))
    print("XLINK-BUILT docs=%d edges=%d seed=%d inferred=%d secs=%.1f" % (
        len(docs), len(all_edges1), len(seed_edges), len(inferred_edges), time.time() - t0))

if __name__ == "__main__":
    main()
