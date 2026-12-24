#!/usr/bin/env bash
# setup_rocq93.sh - clean-machine Rocq 9.3.0 install recipe for the V-6 external
# benchmark (rwupg6-benchmark/1, wave RW-UPG6-20261224).
#
# Purpose.  Port of the verified clean-9.3 install block from
#   .github/workflows/coq-verify.yml:147-161 (actions/checkout@v5 +
#   ocaml/setup-ocaml@v3 with ocaml-compiler 5.2.0 + defensive multi-archive
#   opam install terminating in Rocq/Coq 9.3.0 + version-pin gate).  On a
#   clean machine with opam already present, running this script reproduces
#   the toolchain the benchmark driver pins (`--coqc $(coqc-path)`); the
#   driver fails loud if the version line lacks 9.3.0.
#
# Usage.  bash benchmark/setup_rocq93.sh
#   (CI form: run inside ocaml/setup-ocaml@v3 with ocaml-compiler 5.2.0, the
#   same steps as coq-verify.yml:149-161; this script is the local-machine
#   port of that block, not a new invention.)
#
# Honesty.  Real steps run for real; a failing step stops the script
#   (set -e) with its own exit code - no SKIP-for-green anywhere.  The final
#   gate prints the coqc version line and fails unless it carries 9.3.0.
set -e

echo "== [1/4] opam repositories (defensive multi-archive, port of coq-verify.yml:155-156) =="
opam repo add rocq-archive https://github.com/rocq-prover/opam || true
opam repo add coq-released https://coq.inria.fr/opam-repository || true
opam update

echo "== [2/4] Install Rocq 9.3.0 (defensive fallback chain, port of coq-verify.yml:158-161) =="
opam install -y rocq-runtime.9.3.0 rocq-core.9.3.0 coq-core.9.3.0 coq-stdlib.9.3.0 || \
opam install -y rocq-runtime.9.3.0 rocq-core.9.3.0 rocq-stdlib.9.3.0 || \
opam install -y coq.9.3.0 || \
opam install -y coq-core.9.3.0 coq-stdlib.9.3.0

echo "== [3/4] toolchain sanity: coqc -v =="
opam exec -- coqc -v

echo "== [4/4] version-pin gate (constitution BLOCK-93.1, port of coq-verify.yml:164) =="
opam exec -- bash -c '
  set -e
  V=$(coqc --version 2>&1)
  echo "coqc version line: $V"
  case "$V" in
    *9.3.0*) echo "GATE-OK: 9.3.0 pinned toolchain present";;
    *) echo "GATE-RED: expected 9.3.0 in the version line" >&2; exit 1;;
  esac
'
echo "SETUP-ROCQ93-DONE"
