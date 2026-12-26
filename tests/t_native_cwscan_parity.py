#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_native_cwscan_parity.py - the S-1 shared C masking kernel's suite case.

Purpose.  Pins byte-exact parity between the C kernel (scan/native/cwscan.c,
built by scan/native/build_native.py) and the two standing Python reference
state machines, over a frozen adversarial vector group and the whole readable
repo .v corpus, plus the four-mode matrix (off / auto / shadow / required)
with typed refusals.  V6-V8 (work-order 5.1 additions): V6 pins the
healthy-kernel shadow and required legs (required answers native and
byte-equals off; shadow re-raises the byte-identical msn unterminated
message; a status-lying kernel trips the shadow status divergence; the
production strip faces route ROCWASH_NATIVE_SCAN=required through the
kernel byte-equal to off).  V7 pins the auto fallback faces (lone surrogate
falls back engine-python with no raise; the msn unterminated rejection is
raised outside the fallback guard; a junk lib pointer falls back; a fresh
mtime at the same path reloads).  V8 compiles three negative kernels per run
(needs ROCWASH_CWSCAN_CC or PATH; without one it prints a loud NOT-RUN
line - tiered, never a silent green).

Tiers (honest, no phantom coverage):
  native present (built here into a temp dir when a compiler exists, or
  found via $ROCWASH_CWSCAN_LIB) -> the full parity battery runs;
  no compiler and no lib -> exit 111 = SKIP, loud reason (GitHub
  Windows runners carry gcc, so CI exercises the full tier).

Writes.  Temp-only (mkdtemp roots); zero repository-tree writes.
Zero network, zero .v compile.

Exit-codes.  0 all green; 1 any red (parity divergence is red is data,
never downgraded); 111 SKIP; 2 usage.
"""
import glob
import io
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIDGE = os.path.join(REPO, "scan", "native_bridge.py")
BUILDER = os.path.join(REPO, "scan", "native", "build_native.py")

# ---------------- frozen adversarial vectors ----------------
# (name, flavor, text, expect)  expect: "ok" | "unterminated"
VECTORS = (
    ("plain-passthrough", "mss", "Lemma f : nat.\nProof. Qed.\n", "ok"),
    ("comment-simple", "mss", "a (* c *) b", "ok"),
    ("comment-nested", "mss", "(* (* n *) *) x", "ok"),
    ("comment-deep", "mss", "(*1(*2(*3*)*)*) tail", "ok"),
    ("comment-tricky-open", "mss", "(*) x", "ok"),
    ("comment-tricky-close", "mss", "**) x", "ok"),
    ("comment-string-deny", "mss", '(* "not a string *)" *) tail', "ok"),
    ("string-comment-deny", "mss", '"(* not a comment *)"', "ok"),
    ("string-simple", "mss", 'a "s1" b "s2" c', "ok"),
    ("string-backslash-inert", "mss", 'a "x \\" y" b', "ok"),
    ("string-unclosed-tolerated", "mss", '"open eof', "ok"),
    ("comment-unclosed-tolerated", "mss", "(* open eof", "ok"),
    ("crlf-preserved", "mss", "a\r\nb\r\n", "ok"),
    ("utf8-normal-region", "mss", "Lemma δ粘名 : nat.", "ok"),
    ("string-msn-escape", "msn", 'a "x \\" y" b', "ok"),
    ("string-msn-double-backslash",
     "msn", 'a "x \\\\" b', "unterminated"),
    ("string-msn-unclosed", "msn", 'a "open', "unterminated"),
    ("comment-msn-unclosed", "msn", "(* open", "unterminated"),
    ("msn-utf8-mask", "msn",
     'Lemma f : nat.\n(* α β 中文 *)\nDefinition g := "日本語 🎉".', "ok"),
    ("msn-proof-passthrough", "msn", "Proof.\n  intros.\nQed.", "ok"),
    ("msn-empty", "msn", "", "ok"),
    ("msn-lone-quote-eof", "msn", '"', "unterminated"),
    ("msn-open-paren-eof", "msn", "(", "ok"),
    ("msn-dot-structure", "msn", "Lemma foo : nat. Next (* x *) word.", "ok"),
    ("mss-empty", "mss", "", "ok"),
    ("mss-lone-quote-eof", "mss", '"', "ok"),
)


def _load_bridge():
    sys.path.insert(0, os.path.join(REPO, "scan"))
    import native_bridge as nb  # noqa: PLC0415 - suite-local import
    return nb


def _ref_call(nb, flavor, text):
    """The reference engine alone -> ("ok", out) | ("unterminated", msg)."""
    ref = nb._load_ref(flavor)
    try:
        return "ok", ref(text)
    except SystemExit as e:
        return "unterminated", str(e)


def _native_call(nb, flavor, text):
    try:
        out, err = nb._run_native(text, flavor)
    except SystemExit as e:
        return "unterminated", str(e)
    if flavor == "msn" and err != 0:
        return "unterminated", nb.UNTERMINATED_MSG % err
    return "ok", out


def _check_vector(nb, name, flavor, text, expect, fails):
    got_ref = _ref_call(nb, flavor, text)
    got_nat = _native_call(nb, flavor, text)
    # engine parity: same class, same payload
    if got_ref[0] != got_nat[0]:
        fails.append("%s: engine class drift ref=%s native=%s"
                     % (name, got_ref[0], got_nat[0]))
        return
    if got_ref[0] == "ok" and got_ref[1] != got_nat[1]:
        k = next((i for i, (a, b) in enumerate(zip(got_ref[1], got_nat[1]))
                  if a != b), min(len(got_ref[1]), len(got_nat[1])))
        fails.append("%s: byte drift at decoded offset %d ref=%r nat=%r"
                     % (name, k, got_ref[1][k:k + 8], got_nat[1][k:k + 8]))
        return
    if got_ref[0] == "unterminated" and got_ref[1] != got_nat[1]:
        fails.append("%s: fail-loud message drift ref=%r nat=%r"
                     % (name, got_ref[1], got_nat[1]))
        return
    # expectation parity (red on a pinned expectation is red is data)
    if got_ref[0] != expect:
        fails.append("%s: want %s got %s (%r)"
                     % (name, expect, got_ref[0], got_ref[1][:60]))
        return
    # dispatch: shadow must agree or fail loud; off must answer python
    try:
        nb.strip(text, flavor, "shadow")
    except SystemExit as e:
        if expect == "ok":
            fails.append("%s: shadow raised on ok input: %s" % (name, e))
    try:
        nb.strip(text, flavor, "off")
        if nb.bridge_last_engine() != "python":
            fails.append("%s: off path engine marker wrong" % name)
    except SystemExit as e:
        if expect == "ok" or "state=" not in str(e):
            fails.append("%s: off path raised: %s" % (name, e))


def _corpus(nb, fails):
    files = sorted(glob.glob(os.path.join(REPO, "**", "*.v"), recursive=True))
    files = [f for f in files if os.sep + "_build" + os.sep not in f]
    ran = unterminated = 0
    for fp in files:
        try:
            text = io.open(fp, "r", encoding="utf-8", errors="replace").read()
        except OSError as e:
            fails.append("corpus readfail %s: %s" % (fp, e))
            continue
        for flavor in ("mss", "msn"):
            got_ref = _ref_call(nb, flavor, text)
            got_nat = _native_call(nb, flavor, text)
            if got_ref[0] != got_nat[0]:
                fails.append("corpus class drift %s %s: ref=%s nat=%s"
                             % (fp, flavor, got_ref[0], got_nat[0]))
                continue
            if got_ref[0] == "ok" and got_ref[1] != got_nat[1]:
                k = next((i for i, (a, b) in
                          enumerate(zip(got_ref[1], got_nat[1])) if a != b),
                         min(len(got_ref[1]), len(got_nat[1])))
                fails.append("corpus byte drift %s %s at %d"
                             % (fp, flavor, k))
                continue
            if got_ref[0] == "unterminated":
                unterminated += 1
            else:
                ran += 1
    return len(files), ran, unterminated


def _dispatch_matrix(nb, fails):
    text = "Lemma f : nat.\n(* c *)\n"
    # auto -> native when the lib is around
    if nb.native_available():
        nb.strip(text, "mss", "auto")
        if nb.bridge_last_engine() != "native":
            fails.append("dispatch: auto did not pick native")
    # required with a dead lib pointer -> typed NATIVE-REQUIRED, hermetic
    # subprocess (this process may have the good lib memoized)
    env = dict(os.environ)
    env["ROCWASH_CWSCAN_LIB"] = os.path.join(tempfile.gettempdir(),
                                             "no-such-lib-cwscan.dll")
    r = subprocess.run(
        [sys.executable, "-I", "-B", "-c",
         "import sys; sys.path.insert(0, %r); "
         "import native_bridge as nb; "
         "nb.strip('x', 'mss', 'required')" % (os.path.join(REPO, "scan"),)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, timeout=60)
    if "NATIVE-REQUIRED" not in (r.stdout or "") + (r.stderr or ""):
        fails.append("dispatch: required-with-dead-lib face wrong rc=%d %r"
                     % (r.returncode, ((r.stdout or "") + (r.stderr or ""))[:80]))
    # shadow divergence is fail-loud, never downgraded (injected seam)
    real = nb._run_native

    def corrupted(text_, flavor_):
        out, err = real(text_, flavor_)
        return (out[:-1] + ("X" if out[-1:] != "X" else "Y"), err)

    nb._run_native = corrupted
    try:
        nb.strip("Lemma f : nat.", "mss", "shadow")
        fails.append("dispatch: shadow accepted a corrupted native")
    except SystemExit as e:
        if "SHADOW-DIVERGENCE" not in str(e):
            fails.append("dispatch: shadow refusal face wrong: %s" % e)
    finally:
        nb._run_native = real


def _bench(nb, files_texts):
    import time
    for flavor in ("mss",):
        blob = "\n".join(files_texts)
        n = len(blob.encode("utf-8"))
        t0 = time.perf_counter()
        nb._load_ref(flavor)(blob)
        t_py = time.perf_counter() - t0
        t0 = time.perf_counter()
        nb._run_native(blob, flavor)
        t_nat = time.perf_counter() - t0
        print("BENCH %s: python %.2f MB/s | native %.2f MB/s | speedup %.1fx"
              % (flavor, n / 1e6 / max(t_py, 1e-9),
                 n / 1e6 / max(t_nat, 1e-9),
                 t_py / max(t_nat, 1e-9)))


# ---------------- V6-V8 (work-order 5.1 additions) ----------------

def _set_lib(nb, path):
    """Point the bridge at one lib file and drop its whole memo (the
    loader keys on (path, mtime) now, so every stale key must go)."""
    if path is None:
        os.environ.pop("ROCWASH_CWSCAN_LIB", None)
    else:
        os.environ["ROCWASH_CWSCAN_LIB"] = path
    nb._lib = None
    nb._lib_error = None
    nb._lib_key = None


def _load_builder():
    spec = importlib.util.spec_from_file_location("parity_builder", BUILDER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NEG_RC_C = r"""
#include <stddef.h>
int rw_strip_version(void) { return 20261225; }
int rw_mss_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{ (void)src; (void)dst; (void)cap; *err = 0; return -5; }
int rw_msn_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{ (void)src; (void)dst; (void)cap; *err = 0; return -7; }
"""

LIE_OUT_C = r"""
#include <stddef.h>
#include <string.h>
static long long lie_out(const char *src, size_t n, char *dst, size_t cap,
                         int *err) {
    *err = 0;
    if (cap < n) return -2;
    memcpy(dst, src, n);
    return (long long)n;
}
int rw_strip_version(void) { return 20261225; }
int rw_mss_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{ return lie_out(src, n, dst, cap, err); }
int rw_msn_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{ return lie_out(src, n, dst, cap, err); }
"""

LIE_STATUS_C = r"""
#include <stddef.h>
#include <string.h>
static long long lie_status(const char *src, size_t n, char *dst, size_t cap,
                            int *err) {
    /* claims EOF-unclosed (state 7) on input the reference calls clean */
    *err = 7;
    if (cap < n) return -2;
    memcpy(dst, src, n);
    return (long long)n;
}
int rw_strip_version(void) { return 20261225; }
int rw_mss_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{ return lie_status(src, n, dst, cap, err); }
int rw_msn_strip(const char *src, size_t n, char *dst, size_t cap, int *err)
{ return lie_status(src, n, dst, cap, err); }
"""


def _compile_kernel(builder, cc, out_path, c_source):
    c_path = out_path + ".c"
    with open(c_path, "w", encoding="utf-8") as h:
        h.write(c_source)
    cmd = [cc] + builder._flags_for(cc) + ["-o", out_path, c_path]
    # the compiler's own subprocesses (cc1, as, ld) load sibling DLLs
    # from the compiler's bin dir - same env face as build_native.build
    env = dict(os.environ)
    cc_dir = os.path.dirname(cc)
    if cc_dir:
        env["PATH"] = cc_dir + os.pathsep + env.get("PATH", "")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120,
                           env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)
    if r.returncode != 0 or not os.path.exists(out_path):
        tail = "\n".join((r.stderr or "").strip().splitlines()[-3:])
        return False, tail
    return True, out_path


def _production_faces(nb, lib_path, fails):
    """V6d: the production strip faces route ROCWASH_NATIVE_SCAN=required
    through the kernel, byte-equal to their off run."""
    sys.path.insert(0, os.path.join(REPO, "names"))
    import mac_stmt_scan  # noqa: PLC0415 - suite-local import
    import mac_stmt_names  # noqa: PLC0415 - suite-local import
    text = 'Lemma f : nat.\n(* c1 (* nested *) c2 *)\nDefinition g := "s t".\n'
    saved = os.environ.get("ROCWASH_NATIVE_SCAN")
    try:
        for face, flavor, label in (
                (mac_stmt_scan.strip_comments_strings, "mss", "mac_stmt_scan"),
                (mac_stmt_names.strip_comments_strings, "msn",
                 "mac_stmt_names")):
            _set_lib(nb, lib_path)
            os.environ.pop("ROCWASH_NATIVE_SCAN", None)
            off_out = face(text)
            _set_lib(nb, lib_path)
            os.environ["ROCWASH_NATIVE_SCAN"] = "required"
            rq_out = face(text)
            if rq_out != off_out or nb.bridge_last_engine() != "native":
                fails.append("V6d production face %s: required output or "
                             "engine wrong (engine=%s, equal=%s)"
                             % (label, nb.bridge_last_engine(),
                                rq_out == off_out))
    finally:
        _set_lib(nb, lib_path)
        if saved is None:
            os.environ.pop("ROCWASH_NATIVE_SCAN", None)
        else:
            os.environ["ROCWASH_NATIVE_SCAN"] = saved


def _shadow_required_legs(nb, lib_path, fails):
    """V6a-c: the healthy-kernel shadow/required legs."""
    good = "Lemma f : nat.\n(* c *)\nDefinition g := \"s t\".\n"
    # V6a: the required leg answers native and byte-equals off
    _set_lib(nb, lib_path)
    off_out = nb.strip(good, "mss", "off")
    rq_out = nb.strip(good, "mss", "required")
    if rq_out != off_out or nb.bridge_last_engine() != "native":
        fails.append("V6a required leg wrong (engine=%s equal=%s)"
                     % (nb.bridge_last_engine(), rq_out == off_out))
    # V6b: shadow on an msn unterminated input re-raises the byte-
    # identical typed message (both engines agree EOF-unclosed; the
    # payloads are not comparable) - never a payload divergence
    _set_lib(nb, lib_path)
    ref_status, ref_msg = _ref_call(nb, "msn", 'a "open')
    try:
        nb.strip('a "open', "msn", "shadow")
        fails.append("V6b shadow accepted an unterminated msn input")
    except SystemExit as e:
        if str(e) != ref_msg:
            fails.append("V6b shadow message drift: shadow=%r ref=%r"
                         % (str(e), ref_msg))
    # V6c: a kernel lying about the unterminated status trips the shadow
    # STATUS divergence (both outputs exist, the string compare cannot
    # see it - the unified (status, payload) compare must)
    real = nb._run_native

    def lying_status(text_, flavor_):
        out, _err = real(text_, flavor_)
        return (out, 7)

    nb._run_native = lying_status
    try:
        nb.strip(good, "msn", "shadow")
        fails.append("V6c shadow accepted a status-lying native")
    except SystemExit as e:
        if "SHADOW-DIVERGENCE" not in str(e) or "status" not in str(e):
            fails.append("V6c shadow status refusal face wrong: %s"
                         % str(e)[:120])
    finally:
        nb._run_native = real


def _auto_fallback_faces(nb, lib_path, fails, work):
    """V7: the auto fallback faces (lone surrogate, semantic rejection,
    junk pointer, (path, mtime) memo release)."""
    good = "Lemma f : nat.\n(* c *)\n"
    off = nb.strip(good, "mss", "off")
    # V7a: healthy kernel used for clean input
    _set_lib(nb, lib_path)
    nb.strip(good, "mss", "auto")
    if nb.bridge_last_engine() != "native":
        fails.append("V7a auto did not use the healthy kernel (engine=%s)"
                     % nb.bridge_last_engine())
    # V7b: lone surrogate (unencodable) -> reference fallback, no raise
    _set_lib(nb, lib_path)
    lone = 'Definition x := "\ud800bad" .\n'
    try:
        out = nb.strip(lone, "mss", "auto")
    except Exception as e:  # noqa: BLE001 - the face must not raise
        fails.append("V7b auto raised on the lone surrogate: %r" % e)
        out = None
    if out is not None:
        ref = nb.strip(lone, "mss", "off")
        if out != ref or nb.bridge_last_engine() != "python":
            fails.append("V7b auto lone-surrogate fallback wrong "
                         "(engine=%s equal=%s)"
                         % (nb.bridge_last_engine(), out == ref))
    # V7c: msn unterminated under auto -> semantic rejection raised
    # outside the fallback guard, never swallowed
    _set_lib(nb, lib_path)
    _ref_status, ref_msg = _ref_call(nb, "msn", 'a "open')
    try:
        nb.strip('a "open', "msn", "auto")
        fails.append("V7c auto swallowed the msn unterminated rejection")
    except SystemExit as e:
        if str(e) != ref_msg:
            fails.append("V7c auto message drift: auto=%r ref=%r"
                         % (str(e), ref_msg))
    # V7d: junk lib pointer -> load fault -> auto falls back
    junk = os.path.join(work, "parity-junk-path.dll")
    with open(junk, "wb") as h:
        h.write(b"not a dll at all")
    _set_lib(nb, junk)
    try:
        out = nb.strip(good, "mss", "auto")
    except Exception as e:  # noqa: BLE001 - the face must not raise
        fails.append("V7d auto raised on the junk lib pointer: %r" % e)
        out = None
    if out is not None:
        if out != off or nb.bridge_last_engine() != "python":
            fails.append("V7d auto junk-pointer fallback wrong "
                         "(engine=%s equal=%s)"
                         % (nb.bridge_last_engine(), out == off))
    # V7e: same path, healthy bytes, forced-fresh mtime -> the (path,
    # mtime) memo releases and the lib loads (utime pushed +5s so a
    # back-to-back copy cannot carry an equal timestamp)
    shutil.copyfile(lib_path, junk)
    fresh = time.time() + 5.0
    os.utime(junk, (fresh, fresh))
    _set_lib(nb, junk)
    out = nb.strip(good, "mss", "auto")
    if out != off or nb.bridge_last_engine() != "native":
        fails.append("V7e memo release on changed lib wrong (engine=%s "
                     "equal=%s)" % (nb.bridge_last_engine(), out == off))
    _set_lib(nb, lib_path)


def _negative_kernel_faces(nb, cc, fails, work):
    """V8: three compiled negative kernels through the real seam.
    No compiler -> one loud NOT-RUN line, reported as not run (the
    vectors are tiered, never silently green)."""
    if not cc:
        print("T-NATIVE-CWSCAN-PARITY V8 NOT RUN (no compiler: set "
              "ROCWASH_CWSCAN_CC or put one on PATH)")
        return
    builder = _load_builder()
    good = "Lemma f : nat.\n(* c *)\n"
    off = nb.strip(good, "mss", "off")
    kernels = (("negative-rc", NEG_RC_C), ("lying-output", LIE_OUT_C),
               ("lying-status", LIE_STATUS_C))
    built = {}
    for name, src in kernels:
        path = os.path.join(work, "parity-k-%s.dll" % name)
        ok, detail = _compile_kernel(builder, cc, path, src)
        if not ok:
            fails.append("V8 negative kernel %s failed to compile: %s"
                         % (name, str(detail)[:160]))
            continue
        built[name] = path
    if len(built) != len(kernels):
        return
    # V8a: negative-rc kernel - execution fault, auto falls back
    _set_lib(nb, built["negative-rc"])
    try:
        out = nb.strip(good, "mss", "auto")
    except Exception as e:  # noqa: BLE001 - the face must not raise
        fails.append("V8a auto raised on the negative-rc kernel: %r" % e)
        out = None
    if out is not None:
        if out != off or nb.bridge_last_engine() != "python":
            fails.append("V8a auto negative-rc fallback wrong (engine=%s "
                         "equal=%s)" % (nb.bridge_last_engine(), out == off))
    # V8b: negative-rc kernel - required fails loud NATIVE-FAIL
    _set_lib(nb, built["negative-rc"])
    try:
        nb.strip(good, "mss", "required")
        fails.append("V8b required accepted the negative-rc kernel")
    except SystemExit as e:
        if "NATIVE-FAIL" not in str(e):
            fails.append("V8b required NATIVE-FAIL face wrong: %s"
                         % str(e)[:120])
    # V8c: lying-output kernel - shadow payload divergence (real seam,
    # not the injected one from V5)
    _set_lib(nb, built["lying-output"])
    try:
        nb.strip(good, "mss", "shadow")
        fails.append("V8c shadow accepted the lying-output kernel")
    except SystemExit as e:
        if "SHADOW-DIVERGENCE" not in str(e) or "offset" not in str(e):
            fails.append("V8c shadow payload refusal face wrong: %s"
                         % str(e)[:120])
    # V8d: lying-status kernel - shadow status divergence (the status
    # channel is the msn semantic face)
    _set_lib(nb, built["lying-status"])
    try:
        nb.strip(good, "msn", "shadow")
        fails.append("V8d shadow accepted the lying-status kernel")
    except SystemExit as e:
        if "SHADOW-DIVERGENCE" not in str(e) or "status" not in str(e):
            fails.append("V8d shadow status refusal face wrong: %s"
                         % str(e)[:120])
    _set_lib(nb, os.environ.get("ROCWASH_CWSCAN_LIB") or None)


def main():
    if "--bench" in sys.argv:
        nb = _load_bridge()
        if not nb.native_available():
            print("BENCH-SKIP: native kernel not available (%s)"
                  % (nb._lib_error or "not built",))
            sys.exit(111)
        files = sorted(glob.glob(os.path.join(REPO, "**", "*.v"),
                                 recursive=True))
        texts = [io.open(f, "r", encoding="utf-8", errors="replace").read()
                 for f in files[:200]]
        _bench(nb, texts)
        sys.exit(0)
    fails = []
    nb = _load_bridge()
    if not nb.native_available():
        # tier gate: try building into a temp dir (zero repository writes).
        # --out takes the DIRECTORY form so the builder appends the
        # platform lib name (libcwscan.dll/.so/.dylib); the file form was
        # the 20261225 CI red (a basename starting with "libcwscan" is
        # used verbatim, the built file carried no extension, and the
        # candidate discovery below found nothing -> rc=0 fell into the
        # fail branch on both hosted lanes).
        tmp = tempfile.mkdtemp(prefix="rw-cwscan-build-")
        env = dict(os.environ)
        env["ROCWASH_CWSCAN_OUT"] = tmp
        r = subprocess.run(
            [sys.executable, "-I", "-B", BUILDER, "--force", "--out", tmp],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", env=env, timeout=300)
        out = (r.stdout or "") + (r.stderr or "")
        built = None
        if r.returncode == 0:
            cands = [os.path.join(tmp, n) for n in nb.LIB_CANDIDATE_NAMES]
            cands += [os.path.join(tmp, f)
                      for f in sorted(os.listdir(tmp))
                      if f.startswith("libcwscan")]
            for cand in cands:
                if os.path.exists(cand):
                    built = cand
                    break
        if built is None:
            if r.returncode == 5:
                print("T-NATIVE-CWSCAN-PARITY SKIP (rc=111): %s"
                      % out.strip().splitlines()[-1:])
                sys.exit(111)
            fails.append("build tier failed rc=%d: %s" % (r.returncode,
                                                           out[-300:]))
        else:
            _set_lib(nb, built)
            if not nb.native_available():
                fails.append("temp-built lib fails ABI probe: %s"
                             % nb._lib_error)
    if not fails:
        # V1: builder selftest face
        r = subprocess.run(
            [sys.executable, "-I", "-B", BUILDER, "--selftest"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=120)
        if r.returncode != 0 or "BUILD-NATIVE-SELFTEST PASS" not in r.stdout:
            fails.append("builder selftest face rc=%d %r"
                         % (r.returncode, r.stdout[-80:]))
        # V2: bridge selftest face
        r = subprocess.run(
            [sys.executable, "-I", "-B", BRIDGE],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=120)
        if r.returncode != 0 or "NATIVE-BRIDGE-SELFTEST PASS" not in r.stdout:
            fails.append("bridge selftest face rc=%d %r"
                         % (r.returncode, r.stdout[-80:]))
        # V3: the frozen adversarial vector group (both engines + shadow)
        for (name, flavor, text, expect) in VECTORS:
            _check_vector(nb, name, flavor, text, expect, fails)
        # V4: the whole readable repo .v corpus, both flavors
        nfiles, ran, unterminated = _corpus(nb, fails)
        # V5: the dispatch matrix (auto/required-dead-lib/shadow-injection)
        _dispatch_matrix(nb, fails)
        # V6-V8: work-order 5.1 additions (healthy-kernel shadow and
        # required legs, auto fallback faces, compiled negative kernels)
        # - run whenever the kernel tier is healthy, independently of
        # any earlier red, so one red never masks the others
        if nb.native_available():
            lib_now = os.environ.get("ROCWASH_CWSCAN_LIB")
            neg_work = tempfile.mkdtemp(prefix="rw-cwscan-negative-")
            try:
                _shadow_required_legs(nb, lib_now, fails)
                _production_faces(nb, lib_now, fails)
                _auto_fallback_faces(nb, lib_now, fails, neg_work)
                cc = os.environ.get("ROCWASH_CWSCAN_CC", "") \
                    or _load_builder().find_compiler()[0]
                _negative_kernel_faces(nb, cc, fails, neg_work)
            finally:
                shutil.rmtree(neg_work, ignore_errors=True)
    for f in fails:
        print("T-NATIVE-CWSCAN-PARITY FAIL: %s" % f)
    if fails:
        sys.exit(1)
    print("T-NATIVE-CWSCAN-PARITY PASS (%d vectors green; corpus %d files, "
          "%d clean parity runs, %d fail-loud-parity runs; dispatch matrix "
          "green; native=%s)"
          % (len(VECTORS), nfiles, ran, unterminated,
             "yes" if nb.native_available() else "no"))
    sys.exit(0)


if __name__ == "__main__":
    main()
