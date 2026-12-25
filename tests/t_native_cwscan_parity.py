#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t_native_cwscan_parity.py - the S-1 shared C masking kernel's suite case
(RW-UPG8-20261225 follow-on wave, the C/C++ maturity assessment's highest-ROI
item: the masking kernel is the measured 65-80x hotspot, 3.8-5.42 MB/s pure
Python at scan/mac_stmt_scan.py strip_comments_strings).

Purpose.  Pins byte-exact parity between the C kernel (scan/native/cwscan.c,
built by scan/native/build_native.py) and the two standing Python reference
state machines, over (a) a frozen adversarial vector group and (b) the whole
readable repo .v corpus - and pins the four-mode dispatch matrix (off / auto /
shadow / required) with typed refusals.

Tiers (honest, no phantom coverage):
  native present (built here into a temp dir when a compiler exists, or
  found via $ROCWASH_CWSCAN_LIB) -> the full parity battery runs;
  no compiler and no lib                        -> exit 111 = SKIP, loud
  reason (the canonical-environment-absent convention; GitHub Windows
  runners carry gcc, so CI exercises the full tier).

Writes.  Temp-only: the lib (when built by this case) goes to a mkdtemp
root; nothing in the repository tree is written (the suite's zero-write
contract).  Zero network, zero compile of .v faces (the kernel is C).

Exit-codes.  0 all green; 1 any red (parity divergence is red is data,
never downgraded); 111 SKIP; 2 usage.
"""
import glob
import io
import os
import subprocess
import sys
import tempfile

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
            os.environ["ROCWASH_CWSCAN_LIB"] = built
            nb._lib = None  # reset memoization, reload from the temp path
            nb._lib_error = None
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
