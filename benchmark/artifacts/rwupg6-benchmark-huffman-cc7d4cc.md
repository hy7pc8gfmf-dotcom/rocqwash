# rwupg6-benchmark/1 - external benchmark artifact (md ledger)

Schema: rwupg6-benchmark/1  ·  Generated: 2026-12-24T04:52:12Z  ·  Driver: benchmark/run_benchmark.py (--stage all)

## Project pin
- repo: https://github.com/rocq-community/huffman
- pinned_sha: cc7d4cc41ef623f85b417e723cd8e4c2e5be1f6a
- pinned_via: GitHub API commits endpoint (read-only), 2026-12-24, clone HEAD == pinned sha verified
- fetched_via: git clone with GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null (bridge bypass per net-ops discipline) plus command-level http.curloptresolve=github.com:443:140.82.116.3 (a curl --resolve measured candidate, 200-streak 3/3; the global config pin 20.200.245.247 was dead at fetch time, 21s connect timeout twice, while the API face answered 200 in 1.3s - split signature, dead-pin family; no hosts file was written and no global git config was modified)
- clone_head_assertion: git rev-parse HEAD after clone == cc7d4cc41ef623f85b417e723cd8e4c2e5be1f6a == API-pinned sha (lineage assertion held)

## Environment (all recorded for clean-machine reproduction)
- coqc: D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe
- coqc_version_gate: version line must contain 9.3.0
- coqc_version_line: The Rocq Prover, version 9.3.0
- cpu_guard: D:\ComplexAnalysis\attn\_rw-upg6-20261224\clone\tools\cpu_guard.sh
- faces_root: D:\ComplexAnalysis\attn\_rw-upg6-20261224\clone
- python: C:\Program Files\Python313\python.exe
- python_flags: -I -X utf8
- setup_recipe: benchmark/setup_rocq93.sh (port of .github/workflows/coq-verify.yml:147-161)
- work_dir: D:\ComplexAnalysis\attn\_rw-upg6-20261224\benchmark-work\run_all

## M1 - M1 scan recall
- ground truth: 59 statements, 6 hypothesis faces, 51 labeled station pairs, 71 labeled occurrences, 8 token sites across 9 files (hand-labeled before any scanner run; see benchmark/groundtruth/)
- station recall: 51/51 · occurrence recall: 71/71 · token-station recall: 8/8
- missed stations: 0 · missed token stations: 0 (disagreement buckets, recorded not folded)
- whole-tree coverage: 23 files scanned, 0 scanner-run failures (coverage data; files outside the labeled sample are not recall denominators)

## M2 - M2 post-wash 9.3 compile rate
- denominator: 23 files (_CoqProject order)
- pre-wash pass: 13 (13/23) · post-wash pass: 13 (13/23) · delta(post-pre): 0
- buckets: own-fail pre 2 / post 2 · cascade-missing-dep-vo pre 8 / post 8 · wash-fail 0 · encoding-not-utf8 0 (every file keeps its bucket; no NOT-RUN folding)
- unwashable-target-absent: 126 statements carry conclusion-position bare forms (RED names) whose canonical carrier cures need Id/NatLe/QeqT-family definitions; carrier tokens found in project: none (checked mechanically over every project file)
- wash ledger: canonical cure4 pattern only (bare S -> Datatypes.S, derived mechanically from scan_v4 stations); Q-domain carrier cures (QeqT/QleT'/QltT/NatLe) have no in-project targets on this stdlib-only project and are recorded as unwashable-target-absent data
- per-file status:
  - theories/AuxLib.v: pre=pass post=pass wash=applied patches=1 verify_vo=PASS
  - theories/UniqueKey.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Frequency.v: pre=pass post=pass wash=applied patches=6 verify_vo=PASS
  - theories/Code.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Ordered.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/ISort.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Weight.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/BTree.v: pre=pass post=pass wash=applied patches=1 verify_vo=PASS
  - theories/Cover.v: pre=pass post=pass wash=applied patches=2 verify_vo=PASS
  - theories/OrderedCover.v: pre=own-fail post=own-fail wash=none patches=0 verify_vo=NOT-RUN
  - theories/WeightTree.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Prod2List.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/HeightPred.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=10 verify_vo=NOT-RUN
  - theories/SubstPred.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/CoverMin.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/SameSumLeaves.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/OneStep.v: pre=own-fail post=own-fail wash=none patches=0 verify_vo=NOT-RUN
  - theories/Build.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/PBTree.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/PBTree2BTree.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Restrict.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Huffman.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - src/Extraction.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN

## M3 - M3 erasure equivalence
- AuxLib: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 1 / post 1 · multiset equal=True · cluster delta: none
- Frequency: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 0 / post 0 · multiset equal=True · cluster delta: none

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
