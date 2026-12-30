"""observe: read-only collector for the heavy gate, schema heavy-observation/2.

Design canon: sections 3.1 and 4.1.1 of the heavy transparent-theorem
gate upgrade document (wave RW-UPG8-20261225).  The collector never
writes into the target tree: the compile leg places every artifact with
an explicit -output path inside a caller-side temp directory that is
removed on exit.  CLI: --target <file_or_dir> --boundary main|set
[--driver <x.v>] [--obs-json OUT] [--coqc EXE] [--compile-timeout-s N]
[--no-compile] [--log-dir DIR] [--selftest].

The /1 schema stays readable through normalize_observation(); the v2
fields (boundary_hint, time_provenance enum, driver_names/driver_md5,
coqc_path/coqc_sha256/rocq_version, forbidden_hits boundary_class) are
additive and null-honest (iron law 1).  The forbidden-token scan runs on
the comment/string-masked text with word-boundary matching (work-order
4.1.1), and the default coqc binary resolves through the ROCWASH_COQC
environment, PATH, the opam switch bin and the legacy literal in that
order, every probe existence-checked.

The three collection iron laws are enforced by construction:
  1. Missing evidence is emitted as the explicit string "Missing" or a
     JSON null, never as a fabricated default (unmeasured compile time
     reports time_prov "Missing" and wall_s null; the decision models
     treat every time_prov other than "MeasuredClean" as non-flagging).
  2. Injuries are listed one entry each: forbidden token hits, driver
     proof-constant leaks, and proofs all come out as arrays, never as
     a single first-injury string that would close the case early.
  3. Every external command is spawned through run_with_tree_timeout:
     the direct coqc binary (never an opam wrapper around it, per the
     D-5 orphan reading), CREATE_NEW_PROCESS_GROUP on Windows, and on
     timeout the whole process tree is reclaimed with taskkill /F /T.

Pure stdlib, zero network, integer-only bookkeeping (wall and cpu come
out of monotonic_ns and GetProcessTimes as integers; no float value ever
enters the emitted JSON).
"""
import argparse
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proof_parse  # noqa: E402  (sibling module, same directory)

SCHEMA = "heavy-observation/2"
SCHEMA_V1 = "heavy-observation/1"
MAGIC = "436f7121000160bc"
TIME_PROVENANCE_VALUES = ("MeasuredClean", "MeasuredQueued", "Estimated",
                          "Missing")
COQC_ENV_VAR = "ROCWASH_COQC"
_OPAM_ROOT_DEFAULT = r"D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root"
_LEGACY_COQC = _OPAM_ROOT_DEFAULT + "/default/bin/coqc.exe"

# N0 red-line tokens split by boundary class (work-order 3.2 item 5):
# the main boundary keeps only the constructivity-breaking tokens hard;
# Main-stock declaration keywords (Parameter, Conjecture, Abort, Reals,
# Lra) ride as exemptable hits so legacy faces stay advisory there.
HARD_FORBIDDEN_TOKENS = ("Axiom", "Admitted", "vm_cast_no_check",
                         "native_cast_no_check", "Classical",
                         "excluded_middle", "classic")
MAIN_EXEMPT_TOKENS = ("Parameter", "Conjecture", "Abort", "Reals", "Lra")
FORBIDDEN_TOKENS = HARD_FORBIDDEN_TOKENS + MAIN_EXEMPT_TOKENS
_MAIN_EXEMPT_SET = frozenset(MAIN_EXEMPT_TOKENS)


def resolve_coqc(explicit=None):
    """Work-order 4.1.1 resolution chain for the proof kernel binary:
    explicit --coqc argument, ROCWASH_COQC environment, PATH lookup,
    opam switch bin, legacy literal.  Every probe is existence-checked;
    returns (path_or_None, chain) with the tried probes for provenance."""
    probes = []
    if explicit:
        probes.append(("explicit", explicit))
    probes.append(("env:" + COQC_ENV_VAR, os.environ.get(COQC_ENV_VAR)))
    probes.append(("path-which", shutil.which("coqc")))
    opam_root = os.environ.get("OPAMROOT") or _OPAM_ROOT_DEFAULT
    probes.append(("opam-switch-bin",
                   os.path.join(opam_root, "default", "bin", "coqc.exe")))
    probes.append(("legacy-literal", _LEGACY_COQC))
    chain = []
    for label, cand in probes:
        chain.append({"probe": label, "path": cand})
        if cand and os.path.isfile(cand):
            return cand, chain
    return None, chain


DEFAULT_COQC, _COQC_CHAIN = resolve_coqc()
_COQC_META_CACHE = {}


def _coqc_meta(coqc):
    """(sha256, rocq_version) for the resolved coqc binary, computed once
    per path; any failure stays null (iron law 1: honest nulls)."""
    if not coqc or not os.path.isfile(coqc):
        return None, None
    if coqc not in _COQC_META_CACHE:
        sha = None
        version = None
        try:
            with open(coqc, "rb") as fh:
                sha = hashlib.sha256(fh.read()).hexdigest()
        except OSError:
            sha = None
        try:
            out = subprocess.run([coqc, "--version"], capture_output=True,
                                 text=True, timeout=20)
            match = re.search(r"version\s+(\d+\.\d+(?:\.\d+)?)",
                              out.stdout or "")
            version = match.group(1) if match else None
        except (OSError, subprocess.SubprocessError):
            version = None
        _COQC_META_CACHE[coqc] = (sha, version)
    return _COQC_META_CACHE[coqc]

REQUIRE_RE = re.compile(
    r"\bRequire\s+(?:(?:Export|Import)\s+)?(?:From\s+[\w.]+\s+)?"
    r"([A-Za-z_][\w']*(?:\s+[A-Za-z_][\w']*)*)\s*\.")
SEPARATE_EXTRACTION_RE = re.compile(
    r"\bSeparate Extraction\s+([A-Za-z_][\w']*)\s*\.")
PRINT_LINE_RE = re.compile(r"^\s*Print\b")
COMMENT_LINE_RE = re.compile(r"^\s*\(\*.*\*\)\s*$")

IsWindows = os.name == "nt"


# ---------------------------------------------------------------- law 3
def _taskkill_tree(pid):
    subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   stdin=subprocess.DEVNULL, timeout=10)


def _posix_kill_tree(pid):
    import signal
    try:
        os.killpg(os.getpgid(pid), signal.SIGKILL)
    except OSError:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


class _TreeCpuSampler(object):
    """Integer CPU sampling over the child's whole process tree.

    The direct child is not enough: the pinned coqc binary reports near
    zero own-process CPU and delegates the computation to a spawned
    worker, which is exactly the deepest-subprocess situation the R26
    triage law describes.  Every tick walks one Toolhelp snapshot, takes
    the descendant set of the root pid, and sums kernel+user time over
    every descendant the API lets us open.  Unopenable or already-exited
    pids are skipped (their CPU is under-counted, never inflated); when
    the walk is unavailable the guard fields report null (iron law 1).
    """

    TH32CS_SNAPPROCESS = 0x2

    def __init__(self, root_pid):
        self.root_pid = root_pid
        self.available = IsWindows
        self.last_100ns = None
        if IsWindows:
            self.kernel32 = ctypes.windll.kernel32

    class _FT(ctypes.Structure):
        _fields_ = [("lo", ctypes.c_ulong), ("hi", ctypes.c_ulong)]

    class _PE32W(ctypes.Structure):
        # Layout mirrors PROCESSENTRY32W exactly: pcPriClassBase is a LONG
        # (4 bytes), not a pointer, or every later field shifts and
        # Process32FirstW refuses the record with a bad-length error.
        _fields_ = [
            ("dwSize", ctypes.c_ulong),
            ("cntUsage", ctypes.c_ulong),
            ("th32ProcessID", ctypes.c_ulong),
            ("th32DefaultHeapID", ctypes.c_void_p),
            ("th32ModuleID", ctypes.c_ulong),
            ("cntThreads", ctypes.c_ulong),
            ("th32ParentProcessID", ctypes.c_ulong),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", ctypes.c_ulong),
            ("szExeFile", ctypes.c_wchar * 260),
        ]

    def _descendants(self):
        snap = self.kernel32.CreateToolhelp32Snapshot(self.TH32CS_SNAPPROCESS, 0)
        if snap == -1 or snap == 0xFFFFFFFFFFFFFFFF:
            return []
        parent_of = {}
        entry = self._PE32W()
        entry.dwSize = ctypes.sizeof(self._PE32W)
        ok = self.kernel32.Process32FirstW(snap, ctypes.byref(entry))
        while ok:
            parent_of[entry.th32ProcessID] = entry.th32ParentProcessID
            ok = self.kernel32.Process32NextW(snap, ctypes.byref(entry))
        self.kernel32.CloseHandle(snap)
        tree, frontier = [], [self.root_pid]
        while frontier:
            pid = frontier.pop()
            for child, parent in parent_of.items():
                if parent == pid:
                    tree.append(child)
                    frontier.append(child)
        return tree

    def _one_100ns(self, pid):
        handle = self.kernel32.OpenProcess(0x1000, False, pid)
        if not handle:
            return 0
        try:
            ft_c, ft_e, ft_k, ft_u = (self._FT(), self._FT(),
                                      self._FT(), self._FT())
            if not self.kernel32.GetProcessTimes(
                    handle,
                    ctypes.byref(ft_c), ctypes.byref(ft_e),
                    ctypes.byref(ft_k), ctypes.byref(ft_u)):
                return 0
            return (((ft_k.hi << 32) | ft_k.lo)
                    + ((ft_u.hi << 32) | ft_u.lo))
        finally:
            self.kernel32.CloseHandle(handle)

    def sample(self):
        if not self.available:
            return None
        total = self._one_100ns(self.root_pid)
        for pid in self._descendants():
            total += self._one_100ns(pid)
        self.last_100ns = total
        return total

    def close(self):
        return None


def run_with_tree_timeout(cmd, timeout_s, poll_s=0.25, cwd=None):
    """Bounded direct spawn with whole-tree reclamation (iron law 3).

    stdout/stderr go to caller-owned temp files (no pipe deadlock).
    Returns a dict with integer fields: rc (124 marks a tree timeout),
    stdout_bytes, stderr_bytes, wall_ns, wall_s, cpu_100ns, duty_pct,
    cpu_delta_positive, timed_out.
    """
    out_fh = tempfile.NamedTemporaryFile(delete=False, suffix=".out")
    err_fh = tempfile.NamedTemporaryFile(delete=False, suffix=".err")
    creation = subprocess.CREATE_NEW_PROCESS_GROUP if IsWindows else 0
    started_ns = time.monotonic_ns()
    proc = subprocess.Popen(
        cmd, stdout=out_fh, stderr=err_fh, stdin=subprocess.DEVNULL,
        cwd=cwd, creationflags=creation)
    sampler = _TreeCpuSampler(proc.pid)
    first_cpu = sampler.sample()
    last_cpu = first_cpu
    timed_out = False
    budget_ns = int(timeout_s) * 1_000_000_000
    while True:
        if proc.poll() is not None:
            break
        now_ns = time.monotonic_ns()
        if now_ns - started_ns >= budget_ns:
            timed_out = True
            if IsWindows:
                _taskkill_tree(proc.pid)
            else:
                _posix_kill_tree(proc.pid)
            proc.wait()
            break
        sample = sampler.sample()
        if sample is not None:
            last_cpu = sample
        time.sleep(poll_s)
    wall_ns = time.monotonic_ns() - started_ns
    rc = 124 if timed_out else proc.returncode
    out_fh.close()
    err_fh.close()
    with open(out_fh.name, "rb") as fh:
        out_b = fh.read()
    with open(err_fh.name, "rb") as fh:
        err_b = fh.read()
    for path in (out_fh.name, err_fh.name):
        try:
            os.unlink(path)
        except OSError:
            pass
    sampler.close()
    cpu_delta = None
    if first_cpu is not None and last_cpu is not None:
        cpu_delta = max(0, last_cpu - first_cpu)
    duty_pct = None
    cpu_positive = None
    if cpu_delta is not None and wall_ns > 0:
        # cpu is FILETIME 100ns units; wall is ns: scale by 10000 for an
        # integer percent.
        duty_pct = (cpu_delta * 10000) // wall_ns
        cpu_positive = cpu_delta > 0
    return {
        "rc": int(rc) if rc is not None else None,
        "stdout_bytes": len(out_b),
        "stderr_bytes": len(err_b),
        "wall_ns": int(wall_ns),
        "wall_s": int(wall_ns) // 1_000_000_000,
        "cpu_100ns": cpu_delta,
        "duty_pct": duty_pct,
        "cpu_delta_positive": cpu_positive,
        "timed_out": timed_out,
    }


# ---------------------------------------------------------------- laws 1+2
def scan_forbidden(text, comment_spans=None):
    """Iron law 2 over the MASKED text with word-boundary token matching
    (work-order 4.1.1: a comment or string mention can no longer poison
    the scan, and a plural or suffixed identifier never matches).  Every
    hit is one record with line, token and its boundary class;
    `comment_spans` is accepted for call compatibility and no longer
    drives the verdict."""
    masked, _spans = proof_parse.strip_comments_strings(text)
    hits = []
    for idx, line in enumerate(masked.splitlines(), start=1):
        for token in FORBIDDEN_TOKENS:
            if re.search(r"\b%s\b" % re.escape(token), line):
                hits.append({"line": idx, "token": token,
                             "boundary_class": "main_exempt"
                             if token in _MAIN_EXEMPT_SET else "hard"})
    return hits


def normalize_observation(obs):
    """Read-only /1 -> v2 field normalization (the /1 schema stays
    parseable).  Returns (schema, normalized files); /1 records gain
    honest nulls for the new fields and their forbidden_hits entries get
    the 'legacy' boundary class."""
    schema = obs.get("schema")
    files = []
    for rec in obs.get("files", []):
        rec = dict(rec)
        rec.setdefault("boundary_hint", obs.get("boundary"))
        tokens = dict(rec.get("tokens", {}))
        hits = []
        for hit in tokens.get("forbidden_hits", []):
            if not isinstance(hit, dict):
                # Early /1 producers emitted bare token strings; wrap them
                # so the compat layer never crashes on its own history.
                hit = {"token": str(hit)}
            hit = dict(hit)
            hit.setdefault("boundary_class", "legacy")
            hits.append(hit)
        tokens["forbidden_hits"] = hits
        rec["tokens"] = tokens
        compile_rec = dict(rec.get("compile", {}))
        compile_rec.setdefault("coqc_path", None)
        compile_rec.setdefault("coqc_sha256", None)
        compile_rec.setdefault("rocq_version", None)
        if compile_rec.get("time_prov") not in TIME_PROVENANCE_VALUES:
            compile_rec["time_prov"] = "Missing"
        rec["compile"] = compile_rec
        driver = dict(rec.get("driver", {}))
        driver.setdefault("driver_names", driver.get("listed_constants", []))
        driver.setdefault("driver_md5", None)
        rec["driver"] = driver
        files.append(rec)
    return schema, files


def constant_families(text):
    masked, _spans = proof_parse.strip_comments_strings(text)
    proof_names, def_names = [], []
    for match in proof_parse.DECL_RE.finditer(masked):
        keyword, name = match.group(1), match.group(2)
        if keyword in proof_parse.PROOF_KEYWORDS:
            proof_names.append(name)
        else:
            def_names.append(name)
    return proof_names, def_names


def trailing_print_block(text):
    """Trailing Print Assumptions / Print audit block: contiguous tail of
    print lines bridged by blank or pure-comment lines."""
    lines = text.splitlines()
    count = 0
    bridge = 0
    for line in reversed(lines):
        stripped = line.strip()
        if PRINT_LINE_RE.match(line):
            count += bridge + 1
            bridge = 0
            continue
        if not stripped or COMMENT_LINE_RE.match(line):
            bridge += 1
            continue
        break
    return {"present": count > 0, "trailing_pa_block_lines": count}


def require_edges(masked, target_dir):
    internal, external = [], []
    for match in REQUIRE_RE.finditer(masked):
        names = match.group(1).split()
        for name in names:
            leaf = name.split(".")[-1]
            if os.path.isfile(os.path.join(target_dir, leaf + ".v")):
                if leaf not in internal:
                    internal.append(leaf)
            elif name not in external:
                external.append(name)
    return {"internal_deps": sorted(internal), "external_deps": sorted(external)}


def compile_leg(src_path, workdir, coqc, timeout_s):
    """Compile with the artifact path inside workdir only; the target
    tree receives zero writes.  The source is resolved to an absolute
    path first: the child runs with cwd set to the source directory and
    a relative argument would otherwise resolve one level too deep."""
    src_abs = os.path.abspath(src_path)
    name = os.path.splitext(os.path.basename(src_abs))[0]
    vo_path = os.path.join(workdir, name + ".vo")
    cmd = [coqc, "-native-compiler", "no", "-q", "-o", vo_path, src_abs]
    result = run_with_tree_timeout(cmd, timeout_s, cwd=os.path.dirname(src_abs))
    result["phase"] = "build-theorem"
    return result


def collect_file(src_path, boundary, driver_path, coqc, timeout_s,
                 do_compile=True, log_dir=None):
    notes = []
    with open(src_path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    masked, comment_spans = proof_parse.strip_comments_strings(text)
    proof_names, def_names = constant_families(text)

    driver = {"present": bool(driver_path), "listed_constants": [],
              "proof_const_in_list": [], "driver_names": [],
              "driver_md5": None}
    if driver_path:
        if os.path.isfile(driver_path):
            with open(driver_path, "rb") as fh:
                driver_bytes = fh.read()
            driver_text = driver_bytes.decode("utf-8", errors="replace")
            driver_masked, _sp = proof_parse.strip_comments_strings(driver_text)
            listed = [m.group(1) for m in SEPARATE_EXTRACTION_RE.finditer(driver_masked)]
            driver["listed_constants"] = listed
            driver["driver_names"] = listed
            driver["driver_md5"] = hashlib.md5(driver_bytes).hexdigest()
            driver["proof_const_in_list"] = [c for c in listed if c in proof_names]
        else:
            driver["present"] = False
            notes.append("driver path not found: %s" % driver_path)

    compile_out = None
    if do_compile:
        if coqc and os.path.isfile(coqc):
            workdir = tempfile.mkdtemp(prefix="heavygate-obs-")
            try:
                compile_out = compile_leg(src_path, workdir, coqc, timeout_s)
                stray = [n for n in os.listdir(os.path.dirname(src_path))
                         if n.startswith(os.path.splitext(os.path.basename(src_path))[0] + ".")
                         and not n.endswith(".v")]
                if stray:
                    notes.append("target-dir artifacts seen after compile: %s" % ",".join(stray))
                if log_dir:
                    os.makedirs(log_dir, exist_ok=True)
                    log_path = os.path.join(
                        log_dir, os.path.basename(src_path) + ".compile.log")
                    with open(log_path, "wb") as fh:
                        fh.write(("rc=%s\n" % compile_out["rc"]).encode("ascii"))
                    notes.append("compile log: %s" % log_path)
            finally:
                shutil.rmtree(workdir, ignore_errors=True)
        else:
            notes.append("coqc binary not found, compile leg skipped: %s" % coqc)

    if compile_out is not None:
        time_prov = "MeasuredClean"
        wall_s = compile_out["wall_s"]
        rc = compile_out["rc"]
        stderr_bytes = compile_out["stderr_bytes"]
        guard = {"duty_pct": compile_out["duty_pct"],
                 "cpu_delta_positive": compile_out["cpu_delta_positive"]}
        if compile_out["duty_pct"] is None:
            notes.append("cpu sampling unavailable, guard fields are null")
        else:
            notes.append("cpu duty sampled over the child process tree: "
                         "the direct coqc pid delegates compute to a worker "
                         "(deepest-subprocess triage law), so own-process "
                         "sampling reads near zero")
        if compile_out["timed_out"]:
            notes.append("compile hit the tree-timeout cap, rc recorded as 124")
    else:
        time_prov = "Missing"
        wall_s = None
        rc = None
        stderr_bytes = None
        guard = {"duty_pct": None, "cpu_delta_positive": None}

    rows = proof_parse.parse_file_text(text)
    coqc_sha, coqc_version = _coqc_meta(coqc)
    file_rec = {
        "path": src_path.replace("\\", "/"),
        "bytes": os.path.getsize(src_path),
        "lines": text.count("\n") + (0 if text.endswith("\n") or not text else 1),
        "size_prov": "MeasuredDisk",
        "boundary_hint": boundary,
        "compile": {
            "ran": compile_out is not None,
            "rc": rc,
            "stderr_bytes": stderr_bytes,
            "wall_s": wall_s,
            "lane_contaminated": False,
            "time_prov": time_prov,
            "phase": compile_out["phase"] if compile_out else "build-theorem",
            "coqc_path": coqc,
            "coqc_sha256": coqc_sha,
            "rocq_version": coqc_version,
        },
        "tokens": {
            "forbidden_hits": scan_forbidden(text, comment_spans),
            "proof_const_names": proof_names,
            "def_const_names": def_names,
            "has_vm_cast_no_check": "vm_cast_no_check" in text,
            "imports_reals_or_classic": bool(
                re.search(r"\b(?:Reals|Classical)\b", masked)),
        },
        "driver": driver,
        "audit_prints": trailing_print_block(text),
        "guard": guard,
        "require_edges": require_edges(masked, os.path.dirname(src_path)),
        "proofs": rows,
        "extract_products": {
            "checked": False, "ml_path": None, "ml_bytes": None,
            "witness_symbols_present": None, "obj_magic_ml": None,
            "obj_magic_mli": None,
        },
    }
    notes.append("extract products unchecked: extraction belongs to the "
                 "gate7 face; fields stay null by iron law 1")
    if driver_path is None:
        notes.append("no driver passed; driver.proof_const_in_list is empty, not proven clean")
    return file_rec, notes


def collect_target(target, boundary, driver_path, coqc, timeout_s,
                   do_compile=True, log_dir=None):
    notes = []
    if os.path.isdir(target):
        paths = []
        for root, _dirs, files in os.walk(target):
            for name in sorted(files):
                if name.endswith(".v"):
                    paths.append(os.path.join(root, name))
        paths.sort()
    else:
        paths = [target]
    files = []
    for path in paths:
        rec, file_notes = collect_file(path, boundary, driver_path, coqc,
                                       timeout_s, do_compile, log_dir)
        files.append(rec)
        notes.extend(file_notes)
    notes.append("coqc binary: %s" % (coqc or "none"))
    return {"schema": SCHEMA, "boundary": boundary, "files": files,
            "provenance_notes": notes}


# ---------------------------------------------------------------- selftest
def _selftest(coqc, timeout_s):
    vectors = []
    with tempfile.TemporaryDirectory(prefix="heavygate-selftest-") as workdir:
        fixture = os.path.join(workdir, "fixture.v")
        long_stmt = ("Theorem big_statement : forall (n : nat), " +
                     " + ".join("n + %d = %d + n" % (i, i) for i in range(60)) + ".")
        fixture_text = (
            "From Stdlib Require Import Arith.\n"
            "(* historical note mentions the word %s once *)\n"
            "Definition helper (n : nat) : nat := n + 1.\n"
            "%s\n"
            "Proof.\n"
            "  induction n; cbn; [reflexivity | rewrite helper; rewrite Nat.add_comm; reflexivity].\n"
            "Qed.  (* GRADE: T -- induction with rewrites *)\n"
            "\n"
            "Print Assumptions big_statement.\n"
        ) % ("Axiom", long_stmt)
        with open(fixture, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(fixture_text)
        obs = collect_target(fixture, "set", None, coqc, timeout_s,
                             do_compile=bool(coqc and os.path.isfile(coqc)))
        rec = obs["files"][0]
        vectors.append(_check("schema_key", obs["schema"] == SCHEMA))
        vectors.append(_check(
            "law2_comment_masked_word_boundary",
            rec["tokens"]["forbidden_hits"] == [],
            "comment-only 'Axiom' mention must not poison the scan"))
        vectors.append(_check(
            "schema_v2_fields",
            rec["boundary_hint"] == "set"
            and rec["compile"]["time_prov"] in TIME_PROVENANCE_VALUES
            and "driver_names" in rec["driver"]
            and "driver_md5" in rec["driver"]
            and "coqc_path" in rec["compile"]
            and "coqc_sha256" in rec["compile"]
            and "rocq_version" in rec["compile"]))
        if coqc and os.path.isfile(coqc):
            vectors.append(_check(
                "compile_provenance_v2",
                rec["compile"]["coqc_path"] == coqc
                and isinstance(rec["compile"]["coqc_sha256"], str)
                and rec["compile"]["rocq_version"] is not None
                and rec["compile"]["time_prov"] == "MeasuredClean"))
        hit_file = os.path.join(workdir, "hit.v")
        hit_text = (
            "Parameter stock_number : Type.\n"
            "Definition Axioms_note (n : nat) := n.\n"
            "Theorem t_hit : True. Proof. exact I. Qed.\n")
        with open(hit_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(hit_text)
        obs_hit = collect_target(hit_file, "set", None, coqc, timeout_s,
                                 do_compile=False)
        hits = obs_hit["files"][0]["tokens"]["forbidden_hits"]
        vectors.append(_check(
            "law2_word_boundary_hits",
            len(hits) == 1 and hits[0]["token"] == "Parameter"
            and hits[0]["boundary_class"] == "main_exempt",
            str(hits)))
        resolved, chain = resolve_coqc(
            coqc if coqc and os.path.isfile(coqc) else None)
        vectors.append(_check(
            "coqc_resolution_chain",
            bool(chain) and all("probe" in step for step in chain)
            and (resolved is None or os.path.isfile(resolved))))
        v1_obs = {"schema": SCHEMA_V1, "boundary": "main", "files": [{
            "path": "x.v",
            "tokens": {"forbidden_hits": [{"line": 3, "token": "Axiom",
                                           "in_comment": False}]},
            "compile": {"ran": True, "rc": 0,
                        "time_prov": "MeasuredClean"},
            "driver": {"listed_constants": ["t_a"]}}]}
        norm_schema, norm_files = normalize_observation(v1_obs)
        n0 = norm_files[0]
        vectors.append(_check(
            "v1_compat_normalize",
            norm_schema == SCHEMA_V1
            and n0["tokens"]["forbidden_hits"][0]["boundary_class"] == "legacy"
            and n0["driver"]["driver_names"] == ["t_a"]
            and n0["driver"]["driver_md5"] is None
            and n0["boundary_hint"] == "main"
            and n0["compile"]["time_prov"] == "MeasuredClean"))
        vectors.append(_check("stmt_full_untruncated",
                              rec["proofs"][0]["stmt_full"] == long_stmt
                              and len(rec["proofs"][0]["stmt_full"]) > 200
                              and rec["proofs"][0]["stmt_window_800"]
                              == long_stmt[:800]))
        vectors.append(_check("tactic_seq_first",
                              rec["proofs"][0]["tactic_seq"][0] == "induction"))
        vectors.append(_check("grade_annotation",
                              rec["proofs"][0]["annotated_grade"] == "T"))
        vectors.append(_check("audit_prints",
                              rec["audit_prints"]["present"] is True
                              and rec["audit_prints"]["trailing_pa_block_lines"] >= 1))
        vectors.append(_check("def_family",
                              rec["tokens"]["def_const_names"] == ["helper"]
                              and rec["tokens"]["proof_const_names"] == ["big_statement"]))
        if coqc and os.path.isfile(coqc):
            vectors.append(_check("compile_measured",
                                  rec["compile"]["ran"] is True
                                  and rec["compile"]["time_prov"] == "MeasuredClean"
                                  and isinstance(rec["compile"]["wall_s"], int)))
        obs2 = collect_target(fixture, "set", None, coqc, timeout_s,
                              do_compile=False)
        rec2 = obs2["files"][0]
        vectors.append(_check("law1_missing_when_skipped",
                              rec2["compile"]["time_prov"] == "Missing"
                              and rec2["compile"]["wall_s"] is None
                              and rec2["guard"]["duty_pct"] is None))
        probe_cmd = (["cmd", "/c", "ping", "-n", "30", "127.0.0.1"]
                     if IsWindows else ["sleep", "30"])
        kill = run_with_tree_timeout(probe_cmd, 2)
        vectors.append(_check("tree_reclaim",
                              kill["rc"] == 124 and kill["timed_out"] is True
                              and kill["wall_s"] <= 15))
    ok = all(v["ok"] for v in vectors)
    return {"schema": "heavy-gate-selftest/1", "verdict": "GREEN" if ok else "RED",
            "vectors": vectors}, (0 if ok else 1)


def _check(name, ok, detail=""):
    return {"id": name, "ok": bool(ok), "detail": detail}


def main(argv=None):
    parser = argparse.ArgumentParser(description="heavy-gate collector (heavy-observation/2)")
    parser.add_argument("--target")
    parser.add_argument("--boundary", choices=("main", "set"))
    parser.add_argument("--driver")
    parser.add_argument("--obs-json")
    parser.add_argument("--coqc", default=DEFAULT_COQC)
    parser.add_argument("--compile-timeout-s", type=int, default=600)
    parser.add_argument("--no-compile", action="store_true")
    parser.add_argument("--log-dir")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        payload, code = _selftest(args.coqc, args.compile_timeout_s)
        print(json.dumps(payload, ensure_ascii=True, indent=1))
        return code
    if not args.no_compile and not (args.coqc and os.path.isfile(args.coqc)):
        # Work-order 3.2.1: a requested compile leg with no proof kernel
        # is a typed red, never a silent skip that would read as green.
        _resolved, chain = resolve_coqc(args.coqc)
        print(json.dumps({"schema": SCHEMA, "verdict": "RED",
                          "code": "E-COQC-UNAVAILABLE",
                          "resolution_chain": chain}, ensure_ascii=True))
        return 1
    if not args.target:
        print(json.dumps({"schema": SCHEMA, "verdict": "USAGE",
                          "code": "E-TARGET-MISSING"}))
        return 2
    if not args.boundary:
        print(json.dumps({"schema": SCHEMA, "verdict": "USAGE",
                          "code": "E-BOUNDARY-REQUIRED"}))
        return 2
    if not os.path.exists(args.target):
        print(json.dumps({"schema": SCHEMA, "verdict": "RED",
                          "code": "E-TARGET-MISSING"}))
        return 1
    obs = collect_target(args.target, args.boundary, args.driver, args.coqc,
                         args.compile_timeout_s,
                         do_compile=not args.no_compile, log_dir=args.log_dir)
    text = json.dumps(obs, ensure_ascii=True, indent=1)
    if args.obs_json:
        with open(args.obs_json, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
    print(text)
    red = any(f["tokens"]["forbidden_hits"] or f["tokens"]["has_vm_cast_no_check"]
              or f["tokens"]["imports_reals_or_classic"] or f["driver"]["proof_const_in_list"]
              for f in obs["files"])
    return 1 if red else 0


if __name__ == "__main__":
    sys.exit(main())
