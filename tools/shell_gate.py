#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""shell_gate.py: shared shell-metacharacter gate for red-path executors.

    Purpose.  One canonical shell-metacharacter set plus the two command-
      construction guards (shell_unsafe refusal + cmd_path separator
      canonicalization), extracted from tools/red_dispatch.py so every
      red-path executor shares one gate face (RT-TOOLS-001; the audit's
      asymmetry proof: red_dispatch gated its route parameters while
      cw_sentinel fire_on_red substituted event values into shell=True
      unchecked - same executor shape, half the gate). Consumers load
      this module with the sibling-first pattern (ai_flavor_apply
      load_detector shape); a missing sibling is a loud import failure -
      there is deliberately NO silent local mirror fallback, so the gate
      can never fork into two drifting copies (the recorded decision).
    Interface.  Import face: SHELL_UNSAFE (the frozen metacharacter
      set), shell_unsafe(v) -> bool, cmd_path(v) -> str, unsafe_reason(v)
      -> str or None (the first offending metacharacter, rendered for a
      precise refusal message). CLI: --selftest only; no other flags.
    Dependencies.  Python 3 stdlib (os, sys) only. Zero network, zero
      writes, zero process spawn (the selftest asserts in-process).
    Evidence.  --selftest frozen vectors: every member of the
      metacharacter set refuses, safe-value negatives pass, the audit
      reproduction value "o/r&echo INJECTED" refuses with its reason,
      cmd_path canonicalizes the Windows separator and never launders a
      metachar (a literal backslash on POSIX stays refused), and the
      consumers carry the end-to-end refusal vectors (red_dispatch
      --selftest v13; cw_sentinel --selftest [4b] on-red refusals).
    Exit-codes.  0 = selftest pass; 2 = selftest assertion fail; the
      import face declares no process exit code of its own.
"""
import os
import sys

# shell metacharacters; a value containing any of these is refused at command
# construction. The set covers both executor shells the tools can land on:
# the POSIX sh specials (first half) and the cmd.exe-active specials `%`
# (variable expansion) and `^` (escape): subprocess shell=True runs cmd.exe
# on Windows, so a value carrying % or ^ would execute differently per
# platform (same input, different command), which the determinism contract
# forbids (T0-5 platform-defect family).
SHELL_UNSAFE = set('; & | < > ( ) $ ` " \' \t \r \n \\ % ^')

PROG = "shell_gate"


def shell_unsafe(v):
    """metacharacter guard on the command-construction face (injection defense;
    a value containing a metacharacter is refused)."""
    return any(c in SHELL_UNSAFE for c in str(v))


def unsafe_reason(v):
    """the first offending metacharacter of the value, rendered for a refusal
    message, or None when the value passes (shell_unsafe(v) is False)."""
    for c in str(v):
        if c in SHELL_UNSAFE:
            return repr(c)
    return None


def cmd_path(v):
    """command-construction path canonicalization (T0-5 platform-defect fix at
    the SHELL_UNSAFE gate): on Windows the native separator (os.sep,
    backslash) is refused by shell_unsafe (it is an escape character under
    sh), so path-shaped parameter values are rewritten to forward slashes,
    which both executor shells (sh, cmd.exe) and every routed tool accept.
    No-op where os.sep is already "/"; a literal backslash inside a value on
    POSIX stays refused (fail-loud preserved, no silent rewrite). Apply this
    to path-shaped parameter values before shell_unsafe, never to branch
    names or free-text values."""
    v = str(v)
    if os.sep != "/":
        v = v.replace(os.sep, "/")
    return v


def selftest():
    """frozen offline vectors over the gate faces; zero network, zero writes,
    zero spawn."""
    failures = []

    def check(name, cond, detail=""):
        if cond:
            sys.stdout.write("  PASS %s\n" % name)
        else:
            failures.append(name)
            sys.stdout.write("  FAIL %s %s\n" % (name, detail))

    # [1] every member of the frozen set refuses
    missed = sorted(c for c in SHELL_UNSAFE if not shell_unsafe("a" + c + "b"))
    check("set-members-refuse", not missed,
          "members that failed to refuse: %r" % (missed,))

    # [2] safe-value negatives pass
    safe = ("abc", "A-content-red", "dir/sub", "a.txt", "178", "o-r_v")
    bad_safe = [v for v in safe if shell_unsafe(v)]
    check("safe-values-pass", not bad_safe, "safe values refused: %r" % bad_safe)

    # [3] the audit reproduction value refuses and names its reason
    poison = "o/r&echo INJECTED"
    check("audit-reproduction-refused",
          shell_unsafe(poison) and unsafe_reason(poison) == "'&'",
          "shell_unsafe=%s reason=%s"
          % (shell_unsafe(poison), unsafe_reason(poison)))
    check("unsafe-reason-none-on-clean", unsafe_reason("clean/value") is None,
          "a passing value must carry no reason")

    # [4] cmd_path canonicalizes the native separator; never launders a
    # metachar (platform-honest: a literal backslash on POSIX stays refused)
    slashed = "D:" + os.sep + "repo" + os.sep + "src"
    check("cmd-path-native-separator",
          cmd_path(slashed) == "D:/repo/src",
          "got %r" % cmd_path(slashed))
    check("cmd-path-keeps-metachar-refused",
          shell_unsafe(cmd_path("o;echo" + os.sep + "x")))
    on_posix = os.sep == "/"
    backslash = "D:\\repo\\src"
    if on_posix:
        check("posix-backslash-still-refused", shell_unsafe(backslash),
              "POSIX must keep the literal backslash refused")
    else:
        check("windows-backslash-canonicalized",
              not shell_unsafe(cmd_path(backslash)),
              "the canonical form must pass the gate")

    if failures:
        sys.stdout.write("%s-SELFTEST FAIL: %d failed check(s): %s\n"
                         % (PROG, len(failures), ",".join(failures)))
        return 2
    sys.stdout.write("%s-SELFTEST PASS: all vectors passed (set members/"
                     "safe negatives/audit reproduction with reason/"
                     "cmd_path canonicalization, no metachar laundering)\n"
                     % PROG)
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    sys.stdout.write("usage: %s --selftest (the gate is an import face; "
                     "no other CLI)\n" % PROG)
    sys.exit(2)
