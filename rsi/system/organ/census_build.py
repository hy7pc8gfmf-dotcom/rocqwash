#!/usr/bin/env python3
# census_build.py -- repo-census five-face builder for the RSI-SetCI organ.
# Canon: D:/CI/RSI-SetCI/organ/SHARED-BRIEF-CENSUS-20261227.md (SS3 contract verbatim,
# SS5 vector algorithm verbatim). Zero compile (no coqc/rocqworker): the dependency
# face is the local Require regex + self-computed Kahn layers, never coqdep.
# The Set repo is read-only here; every write goes to --out (organ/census/, data face,
# five JSON files, not in the vault MANIFEST per SS8). Pure python stdlib.
#
# argv (SS3 verbatim): census_build.py --repo <repo> --live <live> --out <census_dir> [--incremental]
#   --repo  Set repo root: git rev-parse HEAD, git log walk; base for record.path (repo-relative).
#   --live  live tree to census = the registration-universe face (ConstructiveWorld_Live;
#           mirrors repo_pulse.py --live). order.txt rows and the .v scan live here.
#   --out   census dir receiving the five JSON faces.
#
# Mechanical definitions for fields the canon leaves open (deterministic, disclosed):
#   registered        : the file has a row in <live>/order.txt (rows look like
#                       "<name>.v#R27-7b42a9e8"; matched on the part before '#').
#                       order_row is kept verbatim regardless, so an untracked-but-
#                       ordered file shows both facts side by side.
#   vo.sidecar        : any adjacent <stem>.glob / .vos / .vok exists.
#   vo.newer_than_src : adjacent <stem>.vo mtime strictly greater than src mtime.
#   grade.unmarked    : (thm_like + def_like + inductive) - (C + M + T), raw counts.
#   header.lines_total: span of the leading block comment (first non-blank line starts
#                       with "(*") up to and including the line whose text closes with
#                       "*)"; 0 when the file does not open with a block comment.
#   inverted map      : SS3 wording is "每 term cap 50 · 按 df 升序截断"; inside one
#                       posting list all stems share the term's df, so df-ascending is
#                       applied at map level (keys ordered df asc, then term asc) and
#                       each posting list is alphabetical ascending truncated to 50.
#                       idf/vectors ride the full (pre-truncation) df.
#   graph layers      : Kahn peel on resolved Require edges, leaves first (build
#                       order): layer 0 = stems with zero resolved out-edges; a stem
#                       enters layer i once all its out-neighbors sit in earlier
#                       layers. Stems caught in a require cycle stay unlayered
#                       (omitted with a stderr note, never fabricated).
#   identifiers       : first 40 in file order. SS5 tokenization rides this stored
#                       (capped) list + the family segment, so --incremental record
#                       reuse and a fresh parse embed identically.
#   incremental reuse : SS3 "record 原样复用" is honored verbatim EXCEPT required_by,
#                       which is re-derived every round together with the rebuilt
#                       graph (OC-10 edge symmetry is a record-level invariant).
# Final stdout line (mechanical credential): CENSUS-BUILT modules=%d edges=%d terms=%d secs=%.1f
import argparse, hashlib, json, math, os, re, subprocess, sys, time, zlib
from collections import Counter, defaultdict
from datetime import datetime, timezone

GEN_VERSION = "census_build/1"
SCHEMA = "repo-census/1"
EMB_KIND = "crc32-feature-hash-tfidf/2"
EMB_DIM = 4096
IDENT_CAP = 40
POST_CAP = 50
DIMS = ["identity", "status", "deps", "statements", "transparency", "grade",
        "header", "identifiers", "git", "family"]
STOP = {"require", "import", "theorem", "lemma", "definition", "proof", "qed",
        "section", "module", "from", "export", "end", "the", "and", "for", "with"}
# kind/2 enrichment (dated 2026-12-27, OC-11 first-fire fix): whole-file word scan
# filters + guaranteed-nonempty token set for statement-less interface/driver files.
RX_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_']{2,}")
VERNAC = {"corollary", "proposition", "example", "fixpoint", "function", "instance",
          "inductive", "record", "notation", "context", "variables", "reserved",
          "delimit", "open", "local", "global", "separate", "extraction", "print",
          "assumptions", "check", "compute", "arguments", "hint", "apply", "rewrite",
          "intros", "reflexivity", "exact", "assert", "match", "return", "exists",
          "forall", "true", "false", "type", "prop", "set", "unit", "nat", "bool"}

# SS3 parse regexes, verbatim, shared with every seat reading this canon.
RX_REQUIRE = re.compile(r"^\s*(?:From\s+([\w.]+)\s+)?Require(?:\s+Import|\s+Export)?\s+(.+?)\.?\s*$")
RX_THM = re.compile(r"^\s*(?:Theorem|Lemma|Corollary|Proposition|Example)\s")
RX_DEF = re.compile(r"^\s*(?:Definition|Fixpoint|Function|Instance)\s")
RX_IND = re.compile(r"^\s*(?:Inductive|Record)\s")
RX_QED = re.compile(r"^\s*Qed\.")
RX_DEFD = re.compile(r"^\s*Defined\.")
RX_GRADE = re.compile(r"GRADE:\s*([CMT])")
RX_IDENT = re.compile(r"^\s*(?:Theorem|Lemma|Definition|Fixpoint|Corollary|Proposition|Instance|Record|Inductive|Function|Example)\s+([A-Za-z_][A-Za-z0-9_']*)")
RX_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
HDR_FIELDS = [re.compile(p) for p in
              (r"Mission\s*\.", r"Dependencies\s*\.", r"Constructivity\s*\.",
               r"Build\s*\.", r"References\s*\.")]


def die(msg):
    sys.stderr.write("CENSUS-ERROR %s\n" % msg)
    sys.exit(2)


def iso(ts=None):
    dt = datetime.fromtimestamp(ts, timezone.utc) if ts is not None else datetime.now(timezone.utc)
    return dt.isoformat(timespec="seconds")


def run_git(repo, args, timeout=300):
    p = subprocess.run(["git", "-C", repo] + args, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def header_block(lines):
    i, n = 0, len(lines)
    while i < n and lines[i].strip() == "":
        i += 1
    if i >= n or not lines[i].lstrip().startswith("(*"):
        return 0
    j = i
    while j < n and j < 30:
        if "*)" in lines[j]:
            return j - i + 1
        j += 1
    return min(j, 30) - i


def parse_source(fp):
    raw = open(fp, "rb").read()
    text = raw.decode("utf-8", "replace")
    lines = text.splitlines()
    thm = deff = ind = qed = defd = 0
    requires = []
    idents = []
    for ln in lines:
        if RX_THM.match(ln):
            thm += 1
        if RX_DEF.match(ln):
            deff += 1
        if RX_IND.match(ln):
            ind += 1
        if RX_QED.match(ln):
            qed += 1
        if RX_DEFD.match(ln):
            defd += 1
        m = RX_REQUIRE.match(ln)
        if m:
            frm = m.group(1)
            for nm in m.group(2).split():
                requires.append({"name": nm, "from": frm})
        m2 = RX_IDENT.match(ln)
        if m2 and len(idents) < IDENT_CAP:
            idents.append(m2.group(1))
    gr = Counter(RX_GRADE.findall(text))
    five = sum(1 for rx in HDR_FIELDS if any(rx.search(ln) for ln in lines[:30]))
    return {"md5": hashlib.md5(raw).hexdigest(),
            "requires": requires, "identifiers": idents,
            "statements": {"thm_like": thm, "def_like": deff, "inductive": ind},
            "transparency": {"qed_lines": qed, "defined_lines": defd},
            "grade": gr,
            "header": {"five_field": five, "lines_total": header_block(lines)}}


def git_history(repo):
    rc, o, e = run_git(repo, ["log", "--format=%H%x1f%s", "--name-only", "--no-renames"])
    if rc != 0:
        die("git log failed: %s" % e.strip()[:200])
    birth, last, subj = {}, {}, {}
    cur = None
    for ln in o.splitlines():
        if "\x1f" in ln:
            h, s = ln.split("\x1f", 1)
            cur = (h, s)
        elif ln.strip() and cur:
            p = ln.strip().strip('"')
            if p not in last:
                last[p] = cur[0]
                subj[p] = cur[1]
            birth[p] = cur[0]  # newest->oldest walk: final value = oldest touch
    return birth, last, subj


def build_record(fp, stem, rel, parsed, order_row, birth, last, subj):
    st = os.stat(fp)
    vo_p = fp[:-2] + ".vo"
    vo_exists = os.path.isfile(vo_p)
    vo_m = iso(os.stat(vo_p).st_mtime) if vo_exists else None
    newer = bool(vo_exists and os.stat(vo_p).st_mtime > st.st_mtime)
    side = any(os.path.isfile(fp[:-2] + ext) for ext in (".glob", ".vos", ".vok"))
    gr = parsed["grade"]
    unmarked = (parsed["statements"]["thm_like"] + parsed["statements"]["def_like"]
                + parsed["statements"]["inductive"]) - gr.get("C", 0) - gr.get("M", 0) - gr.get("T", 0)
    b, l = birth.get(rel), last.get(rel)
    return {"stem": stem, "path": rel,
            "registered": order_row is not None,
            "order_row": order_row,
            "family": stem.split("_", 1)[0],
            "bytes": st.st_size, "mtime": iso(st.st_mtime), "src_md5": parsed["md5"],
            "vo": {"exists": vo_exists, "mtime": vo_m, "newer_than_src": newer, "sidecar": side},
            "requires": parsed["requires"], "required_by": [],
            "statements": parsed["statements"],
            "transparency": parsed["transparency"],
            "grade": {"C": gr.get("C", 0), "M": gr.get("M", 0), "T": gr.get("T", 0),
                      "unmarked": unmarked},
            "header": parsed["header"],
            "identifiers": parsed["identifiers"],
            "git": {"birth": b[:8] if b else None, "last": l[:8] if l else None,
                    "last_subj": (subj.get(rel) or "")[:90] or None}}


def main():
    t0 = time.time()
    ap = argparse.ArgumentParser(prog="census_build.py")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--live", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--incremental", action="store_true")
    a = ap.parse_args()
    repo, live, outd = os.path.abspath(a.repo), os.path.abspath(a.live), os.path.abspath(a.out)
    if not os.path.isdir(repo):
        die("repo dir missing: %s" % repo)
    if not os.path.isdir(live):
        die("live dir missing: %s" % live)

    rc, o, e = run_git(repo, ["rev-parse", "HEAD"])
    if rc != 0:
        die("git rev-parse HEAD failed: %s" % e.strip()[:200])
    head = o.strip()

    order_map = {}
    op = os.path.join(live, "order.txt")
    if os.path.isfile(op):
        for ln in open(op, "rb").read().decode("utf-8", "replace").splitlines():
            ln = ln.strip()
            if not ln:
                continue
            order_map.setdefault(ln.split("#", 1)[0], ln)

    birth, last, subj = git_history(repo)

    prev_md5_map, prev_records = {}, None
    if a.incremental:
        try:
            pm = json.load(open(os.path.join(outd, "census-meta.json"), encoding="utf-8"))
            prev_md5_map = pm.get("prev_md5") or {}
        except Exception as ex:
            sys.stderr.write("CENSUS-NOTE incremental meta unavailable (%s); full parse\n" % repr(ex)[:120])
        try:
            prev_records = json.load(open(os.path.join(outd, "census-records.json"), encoding="utf-8"))
        except Exception as ex:
            prev_records = None
            sys.stderr.write("CENSUS-NOTE incremental records unavailable (%s); full parse\n" % repr(ex)[:120])

    files = []
    for root, dirs, fns in os.walk(live):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for fn in fns:
            if fn.endswith(".v"):
                files.append(os.path.join(root, fn))
    files.sort()

    records = {}
    reused = 0
    for fp in files:
        stem = os.path.basename(fp)[:-2]
        rel = os.path.relpath(fp, repo).replace("\\", "/")
        src_md5, parsed = hashlib.md5(open(fp, "rb").read()).hexdigest(), None
        rec = None
        if prev_records is not None and prev_md5_map.get(stem) == src_md5:
            cand = prev_records.get(stem)
            if isinstance(cand, dict) and cand.get("src_md5") == src_md5:
                rec = cand
                reused += 1
        if rec is None:
            parsed = parse_source(fp)
            rec = build_record(fp, stem, rel, parsed, order_map.get(os.path.basename(fp)),
                               birth, last, subj)
        records[stem] = rec

    # graph face: resolve requires to stems, edges deduped, self-edges dropped
    stem_set = set(records)
    edges = set()
    for st, rec in records.items():
        for rq in rec.get("requires") or []:
            nm = rq.get("name") or ""
            tgt = nm if nm in stem_set else (nm[:-2] if nm.endswith(".v") and nm[:-2] in stem_set else None)
            if tgt and tgt != st:
                edges.add((st, tgt))
    out_d, in_d = Counter(), Counter()
    req_by = defaultdict(set)
    for (aa, bb) in edges:
        out_d[aa] += 1
        in_d[bb] += 1
        req_by[bb].add(aa)
    for st, rec in records.items():
        rec["required_by"] = sorted(req_by.get(st, ()))
    outmap = defaultdict(set)
    for (aa, bb) in edges:
        outmap[aa].add(bb)
    placed, layers = set(), []
    while True:
        this = sorted(st for st in records
                      if st not in placed and not (outmap.get(st, set()) - placed))
        if not this:
            break
        layers.append(this)
        placed.update(this)
    leftover = sorted(st for st in records if st not in placed)
    if leftover:
        sys.stderr.write("CENSUS-NOTE %d stem(s) in a require cycle left unlayered: %s...\n"
                         % (len(leftover), ", ".join(leftover[:5])))
    graph = {"edges": [[aa, bb] for aa, bb in sorted(edges)],
             "out_degree": {k: out_d[k] for k in sorted(out_d)},
             "in_degree": {k: in_d[k] for k in sorted(in_d)},
             "layers": layers}

    # inverted + vectors (SS5 verbatim; tokens = family + capped identifier segments)
    N = len(records)
    tok_count, df = {}, Counter()
    for st in sorted(records):
        rec = records[st]
        c = Counter()
        for w in [rec.get("family") or st.split("_", 1)[0]] + list(rec.get("identifiers") or []):
            for part in w.split("_"):
                for seg in RX_CAMEL.split(part):
                    s = seg.lower()
                    if len(s) >= 3 and s not in STOP:
                        c[s] += 1
        # kind/2: whole-file identifier scan -- statement-less interface/driver
        # files (GaC*_Iface_*, _drv_* etc.) must still yield a usable vector (OC-11).
        fpr = os.path.join(repo, rec.get("path") or "")
        try:
            txt = open(fpr, "r", encoding="utf-8", errors="ignore").read()
            words = Counter(m.group(0).lower() for m in RX_WORD.finditer(txt))
            for w, _n in words.most_common(30):
                for part in w.split("_"):
                    for seg in RX_CAMEL.split(part):
                        s = seg.lower()
                        if len(s) >= 3 and s not in STOP and s not in VERNAC:
                            c[s] += 1
        except OSError:
            pass
        # stem-part fallback + last resort: the token set is never empty.
        for part in st.split("_"):
            for seg in RX_CAMEL.split(part):
                s = seg.lower()
                if len(s) >= 3 and s not in STOP:
                    c[s] += 1
        if not c:
            c[st.lower()] = 1
        tok_count[st] = c
        for t in c:
            df[t] += 1
    idf = {t: math.log((N + 1) / (dfv + 1)) + 1 for t, dfv in df.items()}
    postings = defaultdict(list)
    for st in sorted(records):
        for t in tok_count[st]:
            postings[t].append(st)
    inv = {}
    for t in sorted(postings, key=lambda t: (df[t], t)):
        inv[t] = postings[t][:POST_CAP]
    vecs, norms, nz = {}, {}, 0
    for st in sorted(records):
        acc = defaultdict(float)
        for t, tf in tok_count[st].items():
            h = zlib.crc32(t.encode("utf-8"))
            b = h % EMB_DIM
            sign = 1.0 if ((h >> 31) & 1) == 0 else -1.0
            acc[b] += sign * tf * idf[t]
        nrm = math.sqrt(sum(v * v for v in acc.values()))
        items = []
        for b in sorted(acc):
            val = round(acc[b] / nrm, 4) if nrm > 0 else 0.0
            if val != 0.0:
                items.append((b, val))
        norms[st] = round(math.sqrt(sum(x * x for _, x in items)), 4)
        vecs[st] = {"i": [b for b, _ in items], "v": [x for _, x in items]}
        nz += len(items)
    vectors = {"idf": {t: round(idf[t], 4) for t in sorted(idf)},
               "norm": {k: norms[k] for k in sorted(norms)},
               "vectors": {k: vecs[k] for k in sorted(vecs)}}

    meta = {"schema": SCHEMA, "census_head": head, "built": iso(), "modules": N,
            "repo": os.path.abspath(repo),
            "embedding": {"kind": EMB_KIND, "dim": EMB_DIM,
                          "avg_nonzero": round(nz / N, 2) if N else 0.0},
            "dims": DIMS,
            "prev_md5": {st: records[st]["src_md5"] for st in sorted(records)}}

    os.makedirs(outd, exist_ok=True)
    for name, obj in (("census-meta.json", meta), ("census-records.json", records),
                      ("census-graph.json", graph), ("census-inverted.json", inv),
                      ("census-vectors.json", vectors)):
        with open(os.path.join(outd, name), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=1)
    if a.incremental:
        sys.stderr.write("CENSUS-NOTE incremental: %d/%d record(s) reused verbatim by src_md5\n"
                         % (reused, N))
    print("CENSUS-BUILT modules=%d edges=%d terms=%d secs=%.1f"
          % (N, len(edges), len(inv), time.time() - t0))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
        sys.stderr.reconfigure(errors="replace")
    except Exception:
        pass
    main()
