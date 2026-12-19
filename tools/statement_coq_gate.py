#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""statement_coq_gate.py -- Coq/Rocq statement-face grammar gate for PRM.

Purpose.  statement_probes (vacgen) does not parse Coq/Rocq Lemma/Theorem
  statement faces (12/12 UNPARSEABLE from ZB31).  This gate extracts Coq
  statement faces from .v files so PRM chains can judge them.

Interface.  CLI and importable:
  python -I statement_coq_gate.py --file <file.v> [--verbose]
  python -I statement_coq_gate.py --selftest

Extracts: Theorem / Lemma / Corollary / Proposition / Definition / Fixpoint /
  Inductive / Example statement heads with name + line + statement body.

Dependencies.  stdlib only (re, os).
"""
import argparse, hashlib, json, os, re, sys

KEYWORDS = r"^\s*(Theorem|Lemma|Corollary|Proposition|Definition|Fixpoint|Inductive|Example|Remark|Fact|Instance)\b"
STATEMENT_END = r"\.\s*$"

def extract_statements(filepath):
    """Extract Coq statement faces from a .v file.
    Returns list of {name, line, keyword, statement (truncated), has_proof}.
    """
    if not os.path.isfile(filepath):
        return []
    lines = open(filepath, encoding="utf-8", errors="replace").readlines()
    results = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip("\n")
        m = re.match(KEYWORDS, line)
        if m:
            keyword = m.group(1)
            name_match = re.search(r"(?:%s)\s+([A-Za-z_][A-Za-z0-9_']*)" % keyword, line)
            name = name_match.group(1) if name_match else "?"
            # Collect statement lines until we hit '.' at end, 'Proof', or 'Qed'
            stmt_lines = [line]
            j = i
            has_proof = False
            while j < len(lines):
                l = lines[j].strip()
                if l == "Proof." or l.startswith("Proof."):
                    has_proof = True
                    break
                if re.search(STATEMENT_END, l) and ("Qed" in l or "Defined" in l or "Admitted" in l):
                    break
                if re.search(STATEMENT_END, l):
                    break
                j += 1
                if j < len(lines):
                    stmt_lines.append(lines[j].rstrip("\n"))
            statement = "\n".join(stmt_lines[:5])  # first 5 lines
            results.append({
                "name": name,
                "line": i + 1,
                "keyword": keyword,
                "statement": statement[:200],
                "has_proof": has_proof,
            })
            i = j + 1 if j > i else i + 1
        else:
            i += 1
    return results

def check_toy_proof(filepath):
    """Scan Proof bodies for toy-level patterns (TG3/TG4 from grading whitepaper)."""
    text = open(filepath, encoding="utf-8", errors="replace").read()
    toys = []
    for m in re.finditer(r"Proof\.\s*(intros[^.]*\.)?\s*(reflexivity|lia|omega|Lqa)\s*\.\s*Qed\.", text):
        toys.append({"pattern": m.group(2), "position": m.start()})
    return toys

def selftest():
    """Frozen vectors: Coq source with known statements."""
    sample = """(* Test file *)
Theorem test_add : forall n : nat, n + 0 = n.
Proof.
  induction n; simpl; [reflexivity | rewrite IHn; reflexivity].
Qed.

Lemma test_lemma : 2 + 2 = 4.
Proof. reflexivity. Qed.

Definition helper (x : nat) : nat := x * 2.

Corollary test_corollary : forall n, n * 1 = n.
Proof. apply Nat.mul_1_r. Qed.
"""
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".v", delete=False, encoding="utf-8") as f:
        f.write(sample)
        tmp = f.name
    results = extract_statements(tmp)
    names = [r["name"] for r in results]
    expected = ["test_add", "test_lemma", "helper", "test_corollary"]
    ok = names == expected
    toys = check_toy_proof(tmp)
    os.unlink(tmp)
    return [
        ("4/4 statements extracted", len(results) == 4),
        ("names match", names == expected),
        ("statements non-empty", all(r.get("statement") for r in results)),
    ]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Coq statement-face grammar gate for PRM")
    parser.add_argument("--file", help=".v file to scan")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()

    if args.selftest:
        results = selftest()
        all_pass = all(ok for _, ok in results)
        for desc, ok in results:
            print(f"  {desc}: {'PASS' if ok else 'FAIL'}")
        print(f"selftest: {'ALL PASS' if all_pass else 'SOME FAIL'}")
        sys.exit(0 if all_pass else 1)

    if not args.file or not os.path.isfile(args.file):
        parser.error("--file is required and must exist")

    results = extract_statements(args.file)
    print(f"statements: {len(results)}")
    for r in results:
        print(f"  L{r['line']:>4} {r['keyword']:12s} {r['name']} (proof={r['has_proof']})")
    toys = check_toy_proof(args.file)
    if toys:
        print(f"  toy proofs: {len(toys)}")
    sys.exit(0)
