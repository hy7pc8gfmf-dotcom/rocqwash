#!/usr/bin/env python3
# repo_pulse.py -- SETCI-RSI organ: repo pulse generator v0.1
# Zero-compile, local-first, network-off by default. Laws: organ/CHARTER.md (2026-12-27)
#   L1 freshness HEAD-bound; L2 mechanical single-source (no self-report);
#   L3 paths-not-contents (summary + pointers); L4 present-not-judge.
# Volumes are immutable: state/repo_pulse-<head8>-<YYYYMMDD-HHMMSS>.json + latest.txt pointer.
import argparse, collections, glob, json, os, re, subprocess, sys, tempfile, time

GEN_VERSION = "repo_pulse/0.1"


def run(cmd, cwd=None, timeout=60):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, timeout=timeout)
        return r.returncode, (r.stdout or b"").decode("utf-8", "replace"), (r.stderr or b"").decode("utf-8", "replace")
    except Exception as e:
        return -1, "", repr(e)[:200]


def git(repo, args, timeout=60):
    return run(["git", "-C", repo] + args, timeout=timeout)


def count_lines(path):
    try:
        with open(path, "rb") as f:
            return sum(1 for _ in f)
    except Exception:
        return None


def file_facts(path):
    try:
        st = os.stat(path)
        return {"exists": True,
                "mtime": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(st.st_mtime)),
                "bytes": st.st_size}
    except Exception:
        return {"exists": False}


def probe_processes(driver_keys):
    out = {"coqc": 0, "rocqworker": 0, "python_drivers": [],
           "method": "tasklist + powershell Get-CimInstance via temp file (utf-8-sig)"}
    rc, o, e = run(["tasklist", "/FI", "IMAGENAME eq coqc.exe"], timeout=30)
    out["coqc"] = len(re.findall(r"coqc\.exe", o, re.I))
    rc, o, e = run(["tasklist", "/FI", "IMAGENAME eq rocqworker.exe"], timeout=30)
    out["rocqworker"] = len(re.findall(r"rocqworker\.exe", o, re.I))
    fd, tmp = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    try:
        ps = ("Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
              "Select-Object ProcessId,CommandLine | ConvertTo-Json -Depth 2 | "
              "Out-File -FilePath '%s' -Encoding utf8" % tmp.replace("'", "''"))
        run(["powershell", "-NoProfile", "-Command", ps], timeout=90)
        raw = open(tmp, "rb").read().decode("utf-8-sig", "replace").strip()
        procs = json.loads(raw) if raw else []
        if isinstance(procs, dict):
            procs = [procs]
        for p in procs:
            cl = p.get("CommandLine") or ""
            hit = [k for k in driver_keys if k in cl]
            if hit:
                out["python_drivers"].append({"pid": p.get("ProcessId"), "keys": hit, "cmd": cl[:160]})
    except Exception as e:
        out["ps_error"] = repr(e)[:160]
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass
    return out


def probe_anchor(ciset_paths, repo):
    # run ids are monotonic: take the (sha, run) pair with the LARGEST run id
    # across all copies; run id may be wrapped in ** (v1.19 line form).
    a = {"sources": ciset_paths, "anchor": None, "anchor_run": None,
         "anchor_source": None, "delta_commits_since_anchor": None, "note": ""}
    cands = []
    for p in ciset_paths:
        try:
            t = open(p, "rb").read().decode("utf-8", "replace")
            for m in re.finditer(r"\*\*([0-9a-f]{7,40})\*\*\s*[〔[](?:run\s*)?\*{0,2}(\d{6,})", t):
                cands.append((int(m.group(2)), m.group(1), p))
        except Exception as e:
            a["note"] = (a["note"] + " " + repr(e)[:100]).strip()
    if cands:
        run_id, sha, src = max(cands)
        a["anchor"], a["anchor_run"], a["anchor_source"] = sha, str(run_id), src
        rc, o, e = git(repo, ["rev-list", "--count", sha + "..HEAD"])
        if rc == 0:
            a["delta_commits_since_anchor"] = int(o.strip() or -1)
    else:
        a["note"] = (a["note"] + " no (sha,run) pair matched in any copy").strip()
    return a


def probe_registration(live):
    reg = {"order_lines": None, "coprj_entries": None, "tree_v_count": None, "three_way_spread": None}
    reg["order_lines"] = count_lines(os.path.join(live, "order.txt"))
    try:
        t = open(os.path.join(live, "_CoqProject"), "rb").read().decode("utf-8", "replace")
        reg["coprj_entries"] = sum(1 for ln in t.splitlines() if ln.strip())
    except Exception:
        pass
    try:
        reg["tree_v_count"] = len(glob.glob(os.path.join(live, "*.v")))
    except Exception:
        pass
    vals = [reg["order_lines"], reg["coprj_entries"], reg["tree_v_count"]]
    if all(v is not None for v in vals):
        reg["three_way_spread"] = max(vals) - min(vals)
    return reg


def probe_tree(repo, live):
    t = {"status_classes": {}, "untracked_v": 0, "untracked_v_buckets": {}, "untracked_v_sample": []}
    rc, o, e = git(repo, ["status", "--porcelain"], timeout=120)
    if rc == 0:
        stems = []
        for ln in o.splitlines():
            code = ln[:2]
            path = ln[3:].strip().strip('"')
            if "R" in code:
                key = "rename"
            elif code == "??":
                key = "untracked"
            elif "M" in code:
                key = "modified"
            elif "A" in code:
                key = "added"
            elif "D" in code:
                key = "deleted"
            else:
                key = "other"
            t["status_classes"][key] = t["status_classes"].get(key, 0) + 1
            if code == "??" and path.endswith(".v"):
                stem = os.path.basename(path)[:-2]
                stems.append(stem)
                b = stem.split("_", 1)[0]
                t["untracked_v_buckets"][b] = t["untracked_v_buckets"].get(b, 0) + 1
        t["untracked_v"] = len(stems)
        t["untracked_v_sample"] = sorted(stems)[:80]
    else:
        t["status_error"] = e[:160]
    return t


def probe_rx(repo):
    r = {"commits_scanned": None, "citations_total": 0, "top": {}}
    rc, o, e = git(repo, ["rev-list", "--count", "HEAD"])
    if rc == 0:
        r["commits_scanned"] = int(o.strip() or -1)
    rc, o, e = git(repo, ["log", "--format=%B"], timeout=180)
    if rc == 0:
        toks = re.findall(r"Rx:\s*(RX-\d+|E\d+)", o)
        c = collections.Counter(toks)
        r["citations_total"] = sum(c.values())
        r["top"] = dict(c.most_common(12))
    else:
        r["error"] = e[:160]
    return r


def load_registry(organ, name):
    p = os.path.join(organ, name)
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return {"exists": False, "path": p}


def rx_index_facts(organ):
    # act v0.2 (SHARED-BRIEF-ORGAN-20261227 §3.4): facts of the two rx JSON DB
    # files; graceful degradation when either is absent (missing:true) so the
    # organ still runs on an empty DB. top_by_weight rides only when both
    # files are on disk. Existing-but-unparsable weights = fail-loud note,
    # never a fabricated ranking.
    idx = file_facts(os.path.join(organ, "rx-signature-index.json"))
    wgt = file_facts(os.path.join(organ, "rx-usage-weights.json"))
    f = {"index": idx, "weights": wgt,
         "missing": not (idx.get("exists") and wgt.get("exists"))}
    if not f["missing"]:
        try:
            w = json.load(open(os.path.join(organ, "rx-usage-weights.json"),
                               encoding="utf-8"))
            rows = [(k, float(v.get("weight", 0.0)))
                    for k, v in (w.get("weights") or {}).items()]
            f["top_by_weight"] = [{"rx": k, "weight": v}
                                  for k, v in sorted(
                                      rows, key=lambda kv: (-kv[1], kv[0]))[:5]]
        except Exception as e:
            f["weights_parse_error"] = repr(e)[:160]
    return f


def census_facts(organ, head):
    # census face (SHARED-BRIEF-CENSUS-20261227 §7): meta file_facts + modules
    # from census-meta.json + freshness (meta census_head == live HEAD);
    # graceful degradation when the census library is absent (modules:null,
    # fresh:false) so the organ still runs on an empty census. Unparsable meta
    # = fail-loud note, never a fabricated count.
    p = os.path.join(organ, "census", "census-meta.json")
    meta = file_facts(p)
    f = {"meta": meta, "modules": None, "fresh": False}
    if meta.get("exists"):
        try:
            m = json.load(open(p, encoding="utf-8"))
            mods = m.get("modules")
            if isinstance(mods, int) and not isinstance(mods, bool):
                f["modules"] = mods
            f["fresh"] = (head is not None and m.get("census_head") == head)
        except Exception as e:
            f["meta_parse_error"] = repr(e)[:160]
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="D:/ComplexAnalysis/ConstructiveWorld-Set")
    ap.add_argument("--live", default="D:/ComplexAnalysis/ConstructiveWorld-Set/ConstructiveWorld_Live")
    ap.add_argument("--organ", default="D:/CI/RSI-SetCI/organ")
    ap.add_argument("--ciset", default="D:/CI/CI_Set.md,D:/CI/docs/CI_Set.md")
    ap.add_argument("--thermal", default="D:/ComplexAnalysis/新算法实践/attn/_THERMAL_LEVEL")
    a = ap.parse_args()
    organ = a.organ
    state = os.path.join(organ, "state")
    os.makedirs(state, exist_ok=True)

    pulse = {"schema": "repo-pulse/0.1", "gen": GEN_VERSION,
             "ts": time.strftime("%Y-%m-%d %H:%M:%S"), "repo": a.repo}

    # L1 stamp: freshness HEAD-bound
    rc, o, e = git(a.repo, ["rev-parse", "HEAD"])
    head = o.strip() if rc == 0 else None
    pulse["stamp"] = {"head": head, "head8": head[:8] if head else None,
                      "freshness_law": "consume only if stamp.head == git rev-parse HEAD at read time; else stale -> re-run generator"}
    pulse["anchor"] = probe_anchor(a.ciset.split(","), a.repo)
    pulse["registration"] = probe_registration(a.live)
    pulse["tree"] = probe_tree(a.repo, a.live)
    pulse["flight_mechanical"] = probe_processes(
        ["joint-build", "landing_push", "pr105", "wash-repair", "red47"])
    pulse["ambient"] = {"thermal": dict(file_facts(a.thermal), path=a.thermal),
                        "net": {"default": "off; probe faces: net_probe/net_diag (rocqwash MCP)"}}
    try:
        raw = open(a.thermal, "rb").read().decode("utf-8-sig", "replace").strip()
        pulse["ambient"]["thermal"]["content"] = raw[:24]
    except Exception:
        pass
    pulse["flights"] = load_registry(organ, "flights.json")
    art = load_registry(organ, "artifacts.json")
    if isinstance(art.get("artifacts"), dict):
        art["facts"] = {k: file_facts(v) for k, v in art["artifacts"].items()}
    pulse["artifacts"] = art
    pulse["act"] = {"rx": probe_rx(a.repo),
                    "rx_index": "D:/CI/RSI-SetCI/system-core/prescriptions.md section 00 index",
                    "weights_join": "pending: exp-ledger join (act v1, CHARTER pending-1)",
                    "rx_index_facts": rx_index_facts(organ),
                    "census_facts": census_facts(organ, head)}
    pulse["boundaries"] = {"present_not_judge": True,
                           "gates": "untouched; certification chain independent",
                           "frozen_surface": "contract.json untouched"}

    head8 = pulse["stamp"]["head8"] or "nohead"
    fname = "repo_pulse-%s-%s.json" % (head8, time.strftime("%Y%m%d-%H%M%S"))
    out = os.path.join(state, fname)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(pulse, f, ensure_ascii=False, indent=1)
    with open(os.path.join(state, "latest.txt"), "w", encoding="utf-8") as f:
        f.write(out + "\n")
    d = pulse["flight_mechanical"]
    print("PULSE head=%s anchor=%s(anchor_run=%s delta=%s) order=%s coprj=%s tree_v=%s spread=%s untracked_v=%s drivers=%d coqc=%d worker=%d rx_cites=%d" % (
        pulse["stamp"]["head8"], pulse["anchor"]["anchor"], pulse["anchor"]["anchor_run"],
        pulse["anchor"]["delta_commits_since_anchor"],
        pulse["registration"]["order_lines"], pulse["registration"]["coprj_entries"],
        pulse["registration"]["tree_v_count"], pulse["registration"]["three_way_spread"],
        pulse["tree"]["untracked_v"], len(d["python_drivers"]), d["coqc"], d["rocqworker"],
        pulse["act"]["rx"]["citations_total"]))
    print("VOLUME " + out)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass
    main()
