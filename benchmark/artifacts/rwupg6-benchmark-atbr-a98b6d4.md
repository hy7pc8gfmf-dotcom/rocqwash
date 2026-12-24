# rwupg6-benchmark/1 - external benchmark artifact (md ledger)

Schema: rwupg6-benchmark/1  ·  Generated: 2026-12-24T16:51:41Z  ·  Driver: benchmark/run_benchmark.py (--stage all)

## Project pin
- repo: https://github.com/rocq-community/atbr
- pinned_sha: a98b6d45250058d4db5f1f014a657db842cc2257
- pinned_via: GitHub API commits endpoint (read-only GET, no auth), 2026-12-24, master branch (repo relocated from coq-community/atbr with a 301 Moved Permanently), clone HEAD == pinned sha verified after fetch
- fetched_via: git clone with GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null (bridge bypass per net-ops discipline); the direct channel was alive at fetch time (probe-guided: NETRED deep-window dead rounds logged first, direct ls-remote PASS with the same sha the API pinned before the clone was issued); no hosts file was written and no global git config was modified
- clone_head_assertion: git rev-parse HEAD after clone == a98b6d45250058d4db5f1f014a657db842cc2257 == API-pinned sha (lineage assertion held; git cat-file -e <sha>^{commit} also passed)

## Environment (all recorded for clean-machine reproduction)
- coqc: D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe
- coqc_version_gate: version line must contain 9.3.0
- coqc_version_line: The Rocq Prover, version 9.3.0
- cpu_guard: D:\ComplexAnalysis\attn\_rw-upg7-20261224\clone\tools\cpu_guard.sh
- faces_root: D:\ComplexAnalysis\attn\_rw-upg7-20261224\clone
- python: C:\Program Files\Python313\python.exe
- python_flags: -I -X utf8
- setup_recipe: benchmark/setup_rocq93.sh (port of .github/workflows/coq-verify.yml:147-161)
- work_dir: D:\ComplexAnalysis\attn\_rw-upg7-20261224\benchmark-work\run_atbr_all

## M1 - M1 scan recall
- ground truth: 163 statements, 33 hypothesis faces, 96 labeled station pairs, 126 labeled occurrences, 10 token sites across 10 files (hand-labeled before any scanner run; see benchmark/groundtruth/)
- station recall: 96/96 · occurrence recall: 126/126 · token-station recall: 10/10
- missed stations: 0 · missed token stations: 0 (disagreement buckets, recorded not folded)
- whole-tree coverage: 45 files scanned, 0 scanner-run failures (coverage data; files outside the labeled sample are not recall denominators)

## M2 - M2 post-wash 9.3 compile rate
- denominator: 45 files (_CoqProject order)
- pre-wash pass: 15 (15/45) · post-wash pass: 12 (12/45) · delta(post-pre): -1/15
- buckets: own-fail pre 1 / post 3 · cascade-missing-dep-vo pre 29 / post 30 · wash-fail 3 · encoding-not-utf8 0 (every file keeps its bucket; no NOT-RUN folding)
- unwashable-target-absent: 460 statements carry conclusion-position bare forms (RED names) whose canonical carrier cures need Id/NatLe/QeqT-family definitions; carrier tokens found in project: none (checked mechanically over every project file)
- wash ledger: canonical cure4 pattern only (bare S -> Datatypes.S, derived mechanically from scan_v4 stations); Q-domain carrier cures (QeqT/QleT'/QltT/NatLe) have no in-project targets on this stdlib-only project and are recorded as unwashable-target-absent data
- per-file status:
  - theories/Common.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/BoolView.v: pre=pass post=pass wash=applied patches=2 verify_vo=PASS
  - theories/MyFSets.v: pre=pass post=pass wash=applied patches=1 verify_vo=PASS
  - theories/MyFSetProperties.v: pre=pass post=pass wash=applied patches=2 verify_vo=PASS
  - theories/MyFMapProperties.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Numbers.v: pre=pass post=own-fail wash=applied patches=10 verify_vo=NOT-RUN
  - theories/Utils_WF.v: pre=pass post=own-fail wash=applied patches=10 verify_vo=NOT-RUN
  - theories/Force.v: pre=pass post=pass wash=applied patches=3 verify_vo=PASS
  - theories/DisjointSets.v: pre=pass post=cascade-missing-dep-vo wash=applied patches=13 verify_vo=NOT-RUN
  - theories/Classes.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Reification.v: pre=own-fail post=own-fail wash=wash-fail patches=6 verify_vo=NOT-RUN
  - theories/Functors.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Graph.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/SemiLattice.v: pre=pass post=pass wash=applied patches=6 verify_vo=PASS
  - theories/Monoid.v: pre=pass post=pass wash=applied patches=1 verify_vo=PASS
  - theories/SemiRing.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=3 verify_vo=NOT-RUN
  - theories/KleeneAlgebra.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Converse.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Model_Relations.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=5 verify_vo=NOT-RUN
  - theories/Model_StdRelations.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=2 verify_vo=NOT-RUN
  - theories/Model_Languages.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=2 verify_vo=NOT-RUN
  - theories/Model_RegExp.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=2 verify_vo=NOT-RUN
  - theories/Model_MinPlus.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/StrictStarForm.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/MxGraph.v: pre=pass post=pass wash=applied patches=7 verify_vo=PASS
  - theories/MxSemiLattice.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/MxSemiRing.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/MxKleeneAlgebra.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=wash-fail patches=5 verify_vo=NOT-RUN
  - theories/MxFunctors.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=1 verify_vo=NOT-RUN
  - theories/DKA_Definitions.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/DKA_StateSetSets.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/DKA_CheckLabels.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/DKA_Construction.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=wash-fail patches=7 verify_vo=NOT-RUN
  - theories/DKA_Epsilon.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/DKA_Determinisation.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=4 verify_vo=NOT-RUN
  - theories/DKA_Merge.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=2 verify_vo=NOT-RUN
  - theories/DKA_DFA_Language.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/DKA_DFA_Equiv.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=2 verify_vo=NOT-RUN
  - theories/DecideKleeneAlgebra.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/StrictKleeneAlgebra.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/ATBR.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/ATBR_Matrices.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Examples.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=7 verify_vo=NOT-RUN
  - theories/ChurchRosser.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/ChurchRosser_Points_vs_Algebraic.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=6 verify_vo=NOT-RUN

## M3 - M3 erasure equivalence
- Common: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 0 / post 0 · multiset equal=True · cluster delta: none
- Force: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 0 / post 0 · multiset equal=True · cluster delta: none
- BoolView: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 0 / post 0 · multiset equal=True · cluster delta: none

## Reproduction recipe (clean Rocq 9.3 machine)
1. Install Rocq 9.3.0 with benchmark/setup_rocq93.sh (port of .github/workflows/coq-verify.yml:147-161).
2. Fetch the project at the pinned sha by public reference (see artifact JSON project block).
3. Label or reuse benchmark/groundtruth/<project>-groundtruth.json (labels are committed with the artifact).
4. Run: python -I -X utf8 benchmark/run_benchmark.py --project-dir <tree> --groundtruth <labels> --faces-root <rocqwash repo> --coqc <pinned coqc> --stage all --out <artifact.json> --md-out <artifact.md>

## Honesty notes
- No silent NOT-RUN folding: every file keeps its own status bucket and stays in every denominator (own-fail / cascade-missing-dep-vo / wash-fail / encoding-not-utf8).
- No wash without a ledger: patches derive mechanically from scan_v4 stations via the canonical cure4 pattern (wash/cure_pack.json); a file with zero stations is recorded wash=none, never silently skipped.
- Carrier cures without an in-project target (QeqT/QleT'/QltT/NatLe) are unwashable-target-absent data; the driver never invents carrier definitions in the external project.
- Tactics-before-Proof 9.3 compat debt is outside the scan-triage vocabulary (statement/token faces do not see it); it is recorded as own-fail compat debt, not as a wash failure and not silently fixed.
- Extraction that fails pre-wash is erasure-NOT-RUN with its reason; it is not an equivalence failure.
- Wash patches are one-shot non-prefix replacements; pipeline-level idempotence holds because a re-scan of the washed tree yields zero stations and thus an empty ledger (verified in --selftest T5).
- The driver is zero-network: it consumes caller-supplied checkouts; fetching/pinning stays with the operator side under net-ops discipline.

## Zero write-back declaration
- No benchmark number in this artifact is written back to README capability counts, count_guard tokens, docs/CAPABILITY-INDEX.md or any MCP roster; the artifact is standalone and self-describing.
