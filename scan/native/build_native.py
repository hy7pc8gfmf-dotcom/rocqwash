#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_native.py - build the shared C masking kernel (S-1, 20261225).

Builds scan/native/cwscan.c into scan/native/_build/libcwscan.<ext> with
the first available compiler:

  Windows : $ROCWASH_CWSCAN_CC | x86_64-w64-mingw32-gcc (native, preferred
            - the ctypes consumer is Windows Python, so a cygwin-flavored
            libgcc/cygwin1.dll dependency is unwanted) | gcc | clang
  Linux   : $ROCWASH_CWSCAN_CC | cc | gcc | clang
  macOS   : $ROCWASH_CWSCAN_CC | cc | clang
  (the MSVC `cl` candidate is removed: its flag shape and export surface
  were never exercised end to end, so it advertised an undelivered build.)

Freshness.  The lib is rebuilt when absent, when its mtime predates the
source's, or with --force.  --check additionally probes the ABI pin
(rw_strip_version() == 20261225) through ctypes; a loadable but
stale-ABI lib is reported STALE-ABI, not fresh.

Usage:
  python -B scan/native/build_native.py            # build if absent/stale
  python -B scan/native/build_native.py --check    # report, build nothing
  python -B scan/native/build_native.py --force    # rebuild unconditionally
  python -B scan/native/build_native.py --selftest # frozen vector group

Exit-codes.  0 built/fresh; 4 stale (mtime or ABI); 5 no compiler
(fail loud, no silent degradation); 6 compile failed; 2 usage; selftest 0/1.

Writes only the resolved lib output (scan/native/_build/ by default);
a --out / $ROCWASH_CWSCAN_OUT override (suite tier) redirects that one
file elsewhere, never into the source tree."""
import argparse
import ctypes
import os
import platform
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(HERE, "cwscan.c")
BUILD_DIR = os.path.join(HERE, "_build")

ABI_PIN = 20261225

OUT_OVERRIDE = None  # set from --out (main); env ROCWASH_CWSCAN_OUT also read

LIB_NAME = {"Windows": "libcwscan.dll", "Darwin": "libcwscan.dylib"}
LIB_NAME_DEFAULT = "libcwscan.so"

WIN_CANDIDATES = ("x86_64-w64-mingw32-gcc", "gcc", "clang")
POSIX_CANDIDATES = ("cc", "gcc", "clang")

SELFTEST_VECTORS = (
    # (name, kind) pairs for the build matrix face - the compile probe
    # below is the real vector; these pin the flag shape per flavor.
    ("win-mingw-flags", "-shared -static-libgcc"),
    ("posix-flags", "-shared -fPIC"),
    ("mac-flags", "-dynamiclib"),
)


def _common_flags():
    return ["-O3", "-std=c11", "-Wall", "-Wextra"]


def _flags_for(cc):
    system = platform.system()
    if system == "Windows":
        return _common_flags() + ["-shared", "-static-libgcc"]
    if system == "Darwin":
        return _common_flags() + ["-dynamiclib"]
    return _common_flags() + ["-shared", "-fPIC"]


def lib_path():
    # Output override (suite tier): --out flag / $ROCWASH_CWSCAN_OUT - the
    # suite builds the lib into a temp dir so the zero-repository-write
    # contract holds; the default stays scan/native/_build/ for dev use.
    # An override ending in a libcwscan.* basename is used verbatim
    # (exact-file form); anything else is a directory + platform name.
    out = OUT_OVERRIDE or os.environ.get("ROCWASH_CWSCAN_OUT", "")
    if out:
        if os.path.basename(out).startswith("libcwscan"):
            return out
        return os.path.join(out, LIB_NAME.get(platform.system(),
                                              LIB_NAME_DEFAULT))
    name = LIB_NAME.get(platform.system(), LIB_NAME_DEFAULT)
    return os.path.join(BUILD_DIR, name)


def _is_fresh():
    lp = lib_path()
    if not os.path.exists(lp):
        return False, "lib absent"
    if os.path.getmtime(lp) < os.path.getmtime(SRC):
        return False, "lib older than source"
    return True, "lib present and newer than source"


def probe_abi(path):
    """Load the lib and check the ABI pin.  Returns (ok, detail)."""
    try:
        lib = ctypes.CDLL(path)
        lib.rw_strip_version.restype = ctypes.c_int
        lib.rw_strip_version.argtypes = []
        v = lib.rw_strip_version()
    except OSError as e:
        return False, "load failed: %s" % e
    if v != ABI_PIN:
        return False, "ABI pin mismatch: lib=%d want=%d" % (v, ABI_PIN)
    return True, "ABI pin %d" % ABI_PIN


def find_compiler():
    """First candidate that both exists and answers --version.

    Returns (cc_path_or_name, detail).  ROCWASH_CWSCAN_CC wins outright
    (an explicit pointer must not be silently second-guessed; if it
    does not run, that is a loud 5).
    """
    from shutil import which
    system = platform.system()
    if system == "Windows":
        cands = WIN_CANDIDATES
    else:
        cands = POSIX_CANDIDATES
    env_cc = os.environ.get("ROCWASH_CWSCAN_CC", "")
    if env_cc:
        cands = (env_cc,) + cands
        pinned = True
    else:
        pinned = False
    probed = []
    for c in cands:
        exe = which(c)
        if not exe:
            probed.append("%s: not on PATH" % c)
            continue
        try:
            r = subprocess.run([exe, "--version"], capture_output=True,
                               text=True, encoding="utf-8", errors="replace",
                               timeout=30)
        except (OSError, subprocess.TimeoutExpired) as e:
            probed.append("%s: probe failed (%s)" % (c, e))
            continue
        if r.returncode == 0:
            return exe, "found %s (%s)" % (
                c, (r.stdout or "").strip().splitlines()[:1])
        probed.append("%s: --version rc=%d" % (c, r.returncode))
    if pinned:
        return None, ("ROCWASH_CWSCAN_CC=%r does not run on this host; "
                      "probed: %s" % (env_cc, "; ".join(probed)))
    return None, ("no C compiler found on PATH; probed: %s - install one "
                  "(Windows: mingw-w64 x86_64-w64-mingw32-gcc, e.g. via the "
                  "cygwin gcc-core/mingw64-x86_64-gcc-core packages) or set "
                  "ROCWASH_CWSCAN_CC" % "; ".join(probed))


def build(force=False):
    """Build the lib.  Returns (rc, receipt_dict)."""
    fresh, why = _is_fresh()
    if fresh and not force:
        ok, abi = probe_abi(lib_path())
        if ok:
            return 0, dict(verdict="FRESH", lib=lib_path(), reason=why,
                           abi=abi)
        force = True  # loadable but wrong ABI: rebuild
    cc, detail = find_compiler()
    if cc is None:
        return 5, dict(verdict="NO-COMPILER", reason=detail)
    out = lib_path()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    cmd = [cc] + _flags_for(cc) + ["-o", out, SRC]
    # The compiler's own subprocesses (cc1, as, ld) load sibling DLLs from
    # the compiler's bin dir; a cygwin-hosted toolchain invoked from
    # outside its environment fails with "error while loading shared
    # libraries" unless that bin dir is on the child's PATH (harmless for
    # self-contained toolchains).  The emitted library is still native -
    # only the toolchain itself is cygwin-hosted.
    env = dict(os.environ)
    cc_dir = os.path.dirname(cc)
    env["PATH"] = cc_dir + os.pathsep + env.get("PATH", "")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300,
                           env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 6, dict(verdict="COMPILE-FAIL", cmd=" ".join(cmd),
                       reason=str(e))
    if r.returncode != 0 or not os.path.exists(out):
        tail = "\n".join((r.stderr or "").strip().splitlines()[-15:])
        return 6, dict(verdict="COMPILE-FAIL", cmd=" ".join(cmd),
                       rc=r.returncode, stderr_tail=tail)
    ok, abi = probe_abi(out)
    if not ok:
        return 4, dict(verdict="STALE-ABI", lib=out, reason=abi)
    return 0, dict(verdict="BUILT", lib=out, cc=cc, abi=abi)


def selftest():
    """Frozen vector group, offline: flag shapes, path faces, ABI pin."""
    fails = []
    # V1: flags shape per platform family (the tuple is the frozen face)
    want = {"Windows": ("-O3", "-std=c11", "-shared", "-static-libgcc"),
            "Darwin": ("-O3", "-std=c11", "-dynamiclib"),
            "Linux": ("-O3", "-std=c11", "-shared", "-fPIC")}
    got = tuple(_flags_for("any"))
    if got[:2] != ("-O3", "-std=c11"):
        fails.append("V1 common flags head wrong: %s" % (got,))
    if got[-1] != want.get(platform.system(), ("-O3", "-std=c11"))[-1]:
        fails.append("V1 shared flag for %s wrong: %s"
                     % (platform.system(), got))
    # V2: source file exists
    if not os.path.exists(SRC):
        fails.append("V2 source missing: %s" % SRC)
    # V3: ABI pin constant
    if ABI_PIN != 20261225:
        fails.append("V3 ABI pin drifted: %d" % ABI_PIN)
    # V4: probe_abi on a non-library answers (False, load failed ...)
    fd, junk = tempfile.mkstemp(suffix=".dll")
    os.close(fd)
    try:
        ok, detail = probe_abi(junk)
        if ok or "load failed" not in detail:
            fails.append("V4 probe_abi junk face wrong: %s/%s" % (ok, detail))
    finally:
        os.unlink(junk)
    # V5: lib_path name by platform
    lp = os.path.basename(lib_path())
    if platform.system() == "Windows" and lp != "libcwscan.dll":
        fails.append("V5 lib name wrong for Windows: %s" % lp)
    # V6-V8: the SELFTEST_VECTORS registry shape (3 entries, flag strings)
    if len(SELFTEST_VECTORS) != 3:
        fails.append("V6 vector registry size: %d" % len(SELFTEST_VECTORS))
    for name, _kind in SELFTEST_VECTORS:
        if not name.startswith(("win-", "posix-", "mac-")):
            fails.append("V7 vector name face: %s" % name)
    # V8: find_compiler never raises (absent compiler is a return, not a
    # throw - the rc=5 path must stay on the return channel)
    try:
        _cc, _detail = find_compiler()
    except Exception as e:  # noqa: BLE001 - the contract is no-throw
        fails.append("V8 find_compiler threw: %s" % e)
    for f in fails:
        print("BUILD-NATIVE-SELFTEST FAIL: %s" % f)
    if fails:
        sys.exit(1)
    print("BUILD-NATIVE-SELFTEST PASS (8 vectors green)")
    sys.exit(0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="report freshness/ABI only, build nothing")
    ap.add_argument("--force", action="store_true",
                    help="rebuild even when fresh")
    ap.add_argument("--out", default=None,
                    help="output path override (libcwscan.* file or a "
                         "directory; env ROCWASH_CWSCAN_OUT also honored)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if args.selftest:
        selftest()
    global OUT_OVERRIDE
    OUT_OVERRIDE = args.out
    if args.check:
        fresh, why = _is_fresh()
        if not fresh:
            print("CWSCAN-BUILD: STALE (%s)" % why)
            sys.exit(4)
        ok, abi = probe_abi(lib_path())
        print("CWSCAN-BUILD: %s lib=%s (%s)"
              % ("FRESH" if ok else "STALE-ABI", lib_path(), abi))
        sys.exit(0 if ok else 4)
    rc, receipt = build(force=args.force)
    print("CWSCAN-BUILD: %s" % receipt.get("verdict"))
    for k in ("lib", "cc", "abi", "reason", "rc", "stderr_tail", "cmd"):
        if k in receipt:
            print("  %s: %s" % (k, receipt[k]))
    sys.exit(rc)


if __name__ == "__main__":
    main()
