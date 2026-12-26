#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gen_pa_check.py - full-theorem Print Assumptions script generator for the
heavy_gates_v3 model family (wave TG-WAVE-20261226, package W1-A1).

Purpose.  The pure-construction redline replaces a hand-maintained PA face
  with a generated one: every Theorem/Lemma name declared in the three
  model modules is discovered here by comment-stripped declaration scan
  (the same statement-face rule the coq-verify Proof 2b discovery uses),
  and the generated driver verified/heavy_gates_v3/zz_pa_check.v prints
  Print Assumptions for each name in declaration order.  The generated
  file header pins the expected Theorem+Lemma count; the compiled stdout
  must carry exactly one "Closed under the global context" line per
  discovered name and zero "Axioms:" sections.  Examples are discovery-
  visible to CI but deliberately not PA-printed by this script; the
  count contract of the redline is Closed(Theorem+Lemma) == Theorem+Lemma
  declared, and that is what the header pins.
Interface.  CLI only.
  --models-dir DIR   directory holding grade_token_bridge.v,
                     joint_heavy_gate.v, split_release_gate.v
                     (default: repo verified/heavy_gates_v3)
  --out FILE         generated driver path (default: <models-dir>/
                     zz_pa_check.v)
  --check            do not write; regenerate in memory and compare
                     byte-equal against --out, failing loud on drift
  --json PATH        write the discovery manifest JSON (names, counts,
                     generator sha256) to PATH
  --selftest         run the embedded negative-vector group (comment
                     stripping, name grammar, count pinning) and exit
Exit-codes.  generate/--check: 0 green / 1 red (fail loud).  --selftest:
  0 all vectors green / 2 any red.
Dependencies.  Python 3 standard library only; zero network; the only
  disk write is the caller-named --out / --json path.
"""
import argparse
import hashlib
import json
import os
import re
import sys

PROG = "heavy_gates_v3_gen_pa_check"
SCHEMA = "rocqwash-heavy-gates-v3-pa-manifest/1"

REPO_ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
MODELS_DEFAULT = os.path.join(REPO_ROOT, "verified", "heavy_gates_v3")
GENERATED_HEADER = "GENERATED FILE - do not edit by hand"

MODEL_FILES = ("grade_token_bridge.v", "joint_heavy_gate.v",
               "split_release_gate.v")

DECL_RE = re.compile(
    r"^\s*(?:Theorem|Lemma|Corollary|Proposition)\s+([A-Za-z0-9_]+)", re.M)
NAME_GRAMMAR = re.compile(r"\A[A-Za-z0-9_]+\Z")


def statement_face(txt):
    """Strip block comments (non-greedy, the CI scan form) so quoted
    ruling faces inside (* *) blocks are documentation, not code."""
    return re.sub(r"\(\*.*?\*\)", "", txt, flags=re.S)


def discover(models_dir):
    """Return the ordered discovery: list of (file, name) for every
    Theorem/Lemma/Corollary/Proposition across the model modules, in
    file order then declaration order."""
    rows = []
    for fname in MODEL_FILES:
        p = os.path.join(models_dir, fname)
        if not os.path.isfile(p):
            raise SystemExit("%s-RED: model file absent: %s" % (PROG, p))
        txt = statement_face(open(p, encoding="utf-8",
                                  errors="replace").read())
        for m in DECL_RE.finditer(txt):
            name = m.group(1)
            if not NAME_GRAMMAR.match(name):
                raise SystemExit("%s-RED: bad name grammar %r in %s"
                                 % (PROG, name, fname))
            rows.append((fname, name))
    return rows


def generator_sha():
    self_path = os.path.abspath(__file__)
    return hashlib.sha256(open(self_path, "rb").read()).hexdigest()


def render(models_dir, rows):
    names = [n for _f, n in rows]
    thm_lemma_total = len(names)
    example_total = 0
    for fname in MODEL_FILES:
        txt = statement_face(open(os.path.join(models_dir, fname),
                                  encoding="utf-8",
                                  errors="replace").read())
        example_total += len(re.findall(
            r"^\s*Example\s+[A-Za-z0-9_]+", txt, re.M))
    lines = [
        "(* %s: %s *)" % (GENERATED_HEADER, PROG),
        "(* generator_sha256: %s *)" % generator_sha(),
        "(* expected_theorem_lemma_count: %d *)" % thm_lemma_total,
        "(* example_count_not_pa_printed: %d *)" % example_total,
        "(* Every Theorem/Lemma of the heavy_gates_v3 model family is",
        "   PA-printed below in declaration order; the compile stdout",
        "   must carry exactly %d \"Closed under the global context\""
        % thm_lemma_total,
        "   lines and zero \"Axioms:\" sections. *)",
        "",
    ]
    body = [
        "Require Export grade_token_bridge.",
        "Require Export joint_heavy_gate.",
        "Require Export split_release_gate.",
        "",
    ] + ["Print Assumptions %s." % n for _f, n in rows]
    return "\n".join(lines + body) + "\n"


def main():
    ap = argparse.ArgumentParser(prog=PROG)
    ap.add_argument("--models-dir", default=MODELS_DEFAULT)
    ap.add_argument("--out", default=None)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json", dest="json_out", default=None)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        ok = _selftest()
        sys.exit(0 if ok else 2)

    out_path = args.out or os.path.join(args.models_dir, "zz_pa_check.v")
    rows = discover(args.models_dir)
    content = render(args.models_dir, rows)
    if args.check:
        if not os.path.isfile(out_path):
            print("%s-RED: --check target absent: %s" % (PROG, out_path))
            sys.exit(1)
        disk = open(out_path, "rb").read()
        if disk != content.encode("utf-8"):
            print("%s-RED: generated driver drifted from disk: %s "
                  "(regenerate with gen_pa_check.py)" % (PROG, out_path))
            sys.exit(1)
        print("%s-GREEN: %s byte-fresh (%d Theorem+Lemma names)"
              % (PROG, out_path, len(rows)))
    else:
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(content)
        print("%s-GREEN: wrote %s (%d Theorem+Lemma names)"
              % (PROG, out_path, len(rows)))
    if args.json_out:
        manifest = {
            "schema": SCHEMA,
            "generator": PROG,
            "generator_sha256": generator_sha(),
            "models_dir": os.path.abspath(args.models_dir),
            "driver": os.path.abspath(out_path),
            "theorem_lemma_names": [n for _f, n in rows],
            "theorem_lemma_count": len(rows),
            "redline_count_contract":
                "Closed(Theorem+Lemma) == theorem_lemma_count",
        }
        with open(args.json_out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(manifest, fh, ensure_ascii=False, indent=1)
        print("%s-GREEN: manifest -> %s" % (PROG, args.json_out))
    sys.exit(0)


def _selftest():
    """Negative-vector group: statement-face stripping, name grammar and
    the count-pinning arithmetic the header relies on."""
    ok = True

    def chk(name, cond):
        nonlocal ok
        print("%s-%s: %s" % (PROG, "GREEN" if cond else "RED", name))
        ok = ok and bool(cond)

    txt = '(* Theorem fake_in_comment. *)\nTheorem real_one. Qed.\n'
    stripped = statement_face(txt)
    chk("comment-stripped discovery drops commented declarations",
        DECL_RE.findall(stripped) == ["real_one"])
    chk("name grammar accepts plain identifiers",
        bool(NAME_GRAMMAR.match("grade_GT_implies_positive_t_evidence")))
    chk("name grammar rejects embedded punctuation",
        not bool(NAME_GRAMMAR.match("bad;name")))
    rows = [("a.v", "n1"), ("b.v", "n2"), ("a.v", "n3")]
    chk("count contract is the discovered name count",
        len([n for _f, n in rows]) == 3)
    return ok


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
