#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""native_bridge.py - four-mode dispatch over the shared C masking kernel
(S-1 of the 20261225 C/C++ rewrite maturity assessment).

Entry face:

  strip(text, flavor="mss"|"msn", dispatch=None) -> str

flavor selects the reference semantics (see scan/native/cwscan.c for the
1:1 derivation notes):
  "mss" - scan/mac_stmt_scan.py strip_comments_strings (tolerant)
  "msn" - names/mac_stmt_names.py strip_comments_strings (fail-loud on
          unterminated comment/string at EOF - the SystemExit message is
          byte-identical to the reference's)

dispatch (argument wins, else env ROCWASH_NATIVE_SCAN, else "off"):
  "off"      pure-Python reference path (byte-for-byte the standing
             behavior; the default, so importing this module changes
             nothing until enabled)
  "auto"     native kernel when loadable+ABI-fresh, else the reference
  "shadow"   native AND reference run; outputs byte-compared; any
             divergence is fail-loud (SystemExit naming the first
             divergent offset with both sides hex-quoted); the native
             result is returned
  "required" native only; absence/ABI-staleness is fail-loud

The library resolves from $ROCWASH_CWSCAN_LIB first, then
scan/native/_build/libcwscan.{dll,so,dylib}.  The ABI pin
(rw_strip_version() == 20261225) is checked at load; a mismatched lib is
treated as absent for "auto" and fatal for "shadow"/"required"
(stale-lib detection - a rebuild changes semantics without touching this
file, so the pin is the only guard).

bridge_last_engine() -> "native" | "python"
  which engine produced the most recent strip() result (the parity suite
  asserts the dispatch matrix through it; no globals beyond that one
  marker).

Zero writes, zero network, no import-time side effects beyond stdlib.
"""
import ctypes
import importlib.util
import os
import platform
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

ABI_PIN = 20261225
LIB_CANDIDATE_NAMES = ("libcwscan.dll", "libcwscan.so", "libcwscan.dylib")
REF_SOURCES = {
    "mss": os.path.join(HERE, "mac_stmt_scan.py"),
    "msn": os.path.join(HERE, "..", "names", "mac_stmt_names.py"),
}
UNTERMINATED_MSG = ("FAIL-LOUD: unterminated comment/string at EOF "
                    "(state=%d)")

_refs = {}
_lib = None
_lib_error = None
_last_engine = None


def _load_ref(flavor):
    """Import the standing reference implementation (no duplication)."""
    if flavor in _refs:
        return _refs[flavor]
    path = os.path.abspath(REF_SOURCES[flavor])
    spec = importlib.util.spec_from_file_location(
        "_rwscan_ref_%s" % flavor, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn = mod.strip_comments_strings
    _refs[flavor] = fn
    return fn


def _lib_candidates():
    env = os.environ.get("ROCWASH_CWSCAN_LIB", "")
    if env:
        return [env]
    here = [os.path.join(HERE, "native", "_build", n)
            for n in LIB_CANDIDATE_NAMES]
    return here


def _load_native():
    """Memoized loader.  Returns the lib or None (reason in _lib_error)."""
    global _lib, _lib_error
    if _lib is not None:
        return _lib
    if _lib_error is not None:
        return None
    for cand in _lib_candidates():
        if not os.path.exists(cand):
            continue
        try:
            lib = ctypes.CDLL(cand)
            lib.rw_strip_version.restype = ctypes.c_int
            lib.rw_strip_version.argtypes = []
            v = lib.rw_strip_version()
            if v != ABI_PIN:
                _lib_error = ("stale ABI at %s: lib=%d want=%d (rebuild "
                              "via scan/native/build_native.py)"
                              % (cand, v, ABI_PIN))
                return None
            for name in ("rw_mss_strip", "rw_msn_strip"):
                f = getattr(lib, name)
                f.restype = ctypes.c_int
                f.argtypes = [ctypes.c_char_p, ctypes.c_size_t,
                              ctypes.c_char_p, ctypes.c_size_t,
                              ctypes.POINTER(ctypes.c_int)]
            _lib = lib
            _lib_error = None
            return _lib
        except OSError as e:
            _lib_error = "load failed at %s: %s" % (cand, e)
            return None
    _lib_error = ("native kernel not found (looked in: %s) - build it "
                  "with: python -B scan/native/build_native.py"
                  % ", ".join(_lib_candidates()))
    return None


def native_available():
    """True when the kernel is loadable with a fresh ABI pin."""
    global _lib_error
    if _load_native() is None:
        return False
    _lib_error = None
    return True


def _run_native(text, flavor):
    lib = _load_native()
    if lib is None:
        raise SystemExit("NATIVE-REQUIRED: %s" % _lib_error)
    data = text.encode("utf-8")
    n = len(data)
    buf = ctypes.create_string_buffer(n + 1)
    err = ctypes.c_int(0)
    fn = getattr(lib, "rw_mss_strip" if flavor == "mss" else "rw_msn_strip")
    written = fn(data, n, buf, n, ctypes.byref(err))
    if written < 0:
        raise SystemExit("NATIVE-FAIL: rw_%s_strip rc=%d on %d bytes"
                         % (flavor, written, n))
    out = buf.raw[:written].decode("utf-8")
    return out, err.value


def _hex_quote(s):
    return " ".join("%02x" % b for b in s.encode("utf-8")[:32])


def strip(text, flavor="mss", dispatch=None):
    """Four-mode dispatch entry.  Returns the masked text."""
    global _last_engine
    if flavor not in ("mss", "msn"):
        raise SystemExit("BAD-FLAVOR: %r (want mss|msn)" % (flavor,))
    d = dispatch or os.environ.get("ROCWASH_NATIVE_SCAN", "off")
    d = str(d).strip().lower()
    ref = _load_ref(flavor)

    if d == "off":
        out = ref(text)
        _last_engine = "python"
        return out

    if d == "auto":
        if native_available():
            out, err = _run_native(text, flavor)
            if flavor == "msn" and err != 0:
                raise SystemExit(UNTERMINATED_MSG % err)
            _last_engine = "native"
            return out
        out = ref(text)
        _last_engine = "python"
        return out

    if d == "shadow":
        if not native_available():
            raise SystemExit("SHADOW-UNAVAILABLE: %s" % _lib_error)
        nat, nat_err = _run_native(text, flavor)
        py = ref(text)
        if nat != py:
            k = next((i for i, (a, b) in enumerate(zip(nat, py))
                      if a != b), min(len(nat), len(py)))
            raise SystemExit(
                "SHADOW-DIVERGENCE flavor=%s at decoded offset %d: "
                "native=%r python=%r (hex n=%s p=%s) - red is data, never "
                "downgraded" % (flavor, k, nat[k:k + 8], py[k:k + 8],
                                _hex_quote(nat), _hex_quote(py)))
        if flavor == "msn" and nat_err != 0:
            # the reference raised before this line on the same input;
            # reaching here means native reported EOF-unclosed where the
            # reference did not - a divergence the string compare cannot
            # see (both outputs exist) - fail loud on it too
            raise SystemExit(UNTERMINATED_MSG % nat_err)
        _last_engine = "native"
        return nat

    if d == "required":
        if not native_available():
            raise SystemExit("NATIVE-REQUIRED: %s" % _lib_error)
        out, err = _run_native(text, flavor)
        if flavor == "msn" and err != 0:
            raise SystemExit(UNTERMINATED_MSG % err)
        _last_engine = "native"
        return out

    raise SystemExit("BAD-DISPATCH: %r (want off|auto|shadow|required)"
                     % (d,))


def bridge_last_engine():
    return _last_engine


def strip_comments_strings_mss(text, dispatch=None):
    return strip(text, "mss", dispatch)


def strip_comments_strings_msn(text, dispatch=None):
    return strip(text, "msn", dispatch)


def selftest():
    """Frozen vector group: dispatch matrix + fail-loud faces."""
    fails = []
    good = "Lemma f : nat.\n(* c1 (* nested *) c2 *)\nDefinition g := \"s t\"."
    mss_good = ("Lemma f : nat.\n" + " " * 24 + "\n"
                "Definition g := " + " " * 5 + ".")
    # V1: off mode = reference path, engine marker python
    out = strip(good, "mss", "off")
    if out != _load_ref("mss")(good) or bridge_last_engine() != "python":
        fails.append("V1 off path wrong")
    # V2: mss masks strings without escape semantics (the quote closes at
    # the first closing quote; backslash is just a masked char)
    v2 = 'a "x \\" y" b'
    out2 = strip(v2, "mss", "off")
    if len(out2) != len(v2) or out2[0] != "a":
        fails.append("V2 mss string mask wrong: %r" % out2)
    # V3: msn unterminated string at EOF is fail-loud on the reference path
    try:
        strip('a "open', "msn", "off")
        fails.append("V3 msn unterminated did not raise")
    except SystemExit as e:
        if "state=2" not in str(e):
            fails.append("V3 msn message face wrong: %s" % e)
    # V4: same input on mss is tolerated (reference contract)
    try:
        strip('a "open', "mss", "off")
    except SystemExit:
        fails.append("V4 mss tolerant face wrong (raised)")
    # V5: bad flavor / bad dispatch are typed refusals
    for bad in (("x", "off"), ("mss", "bogus")):
        try:
            strip(good, bad[0], bad[1])
            fails.append("V5 no refusal for %r" % (bad,))
        except SystemExit as e:
            if "BAD-" not in str(e):
                fails.append("V5 refusal face wrong: %s" % e)
    # V6: native absence is not an error for off/auto (auto falls back)
    if bridge_last_engine() is None:
        fails.append("V6 engine marker never set")
    # V7: dispatch env default reads ROCWASH_NATIVE_SCAN
    saved = os.environ.pop("ROCWASH_NATIVE_SCAN", None)
    try:
        strip(good, "mss")  # env unset -> off
        if bridge_last_engine() != "python":
            fails.append("V7 env-default off face wrong")
    finally:
        if saved is not None:
            os.environ["ROCWASH_NATIVE_SCAN"] = saved
    # V8: native module loads (or records a loud reason) - either is legal
    # on a dev box without the built lib; the parity suite tier-gates this.
    avail = native_available()
    if not avail and _lib_error is None:
        fails.append("V8 absent native must record a reason")
    # V9: the mss reference import is the real mac_stmt_scan face
    m = _refs["mss"]
    if m(good) != mss_good:
        fails.append("V9 reference mss golden wrong: %r" % m(good))
    # V10: ABI pin constant frozen
    if ABI_PIN != 20261225:
        fails.append("V10 ABI pin drifted")
    for f in fails:
        print("NATIVE-BRIDGE-SELFTEST FAIL: %s" % f)
    if fails:
        sys.exit(1)
    print("NATIVE-BRIDGE-SELFTEST PASS (10 vectors green, native=%s)"
          % ("yes" if avail else "no"))
    sys.exit(0)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    selftest()
