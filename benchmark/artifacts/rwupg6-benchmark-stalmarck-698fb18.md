# rwupg6-benchmark/1 - external benchmark artifact (md ledger)

Schema: rwupg6-benchmark/1  ·  Generated: 2026-12-24T16:50:04Z  ·  Driver: benchmark/run_benchmark.py (--stage all)

## Project pin
- repo: https://github.com/rocq-community/stalmarck
- pinned_sha: 698fb18415d10bfef07af3a3935acf551a829322
- pinned_via: GitHub API commits endpoint (read-only GET, no auth), 2026-12-24, master branch, clone HEAD == pinned sha verified after fetch
- fetched_via: git clone with GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null (bridge bypass per net-ops discipline); the direct channel was alive at fetch time (probe-guided: NETRED deep-window dead rounds logged first, direct ls-remote PASS with the same sha the API pinned before the clone was issued); no hosts file was written and no global git config was modified
- clone_head_assertion: git rev-parse HEAD after clone == 698fb18415d10bfef07af3a3935acf551a829322 == API-pinned sha (lineage assertion held; git cat-file -e <sha>^{commit} also passed)

## Environment (all recorded for clean-machine reproduction)
- coqc: D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe
- coqc_version_gate: version line must contain 9.3.0
- coqc_version_line: The Rocq Prover, version 9.3.0
- cpu_guard: D:\ComplexAnalysis\attn\_rw-upg7-20261224\clone\tools\cpu_guard.sh
- faces_root: D:\ComplexAnalysis\attn\_rw-upg7-20261224\clone
- python: C:\Program Files\Python313\python.exe
- python_flags: -I -X utf8
- setup_recipe: benchmark/setup_rocq93.sh (port of .github/workflows/coq-verify.yml:147-161)
- work_dir: D:\ComplexAnalysis\attn\_rw-upg7-20261224\benchmark-work\run_stalmarck_all2

## M1 - M1 scan recall
- ground truth: 141 statements, 6 hypothesis faces, 94 labeled station pairs, 126 labeled occurrences, 2 token sites across 12 files (hand-labeled before any scanner run; see benchmark/groundtruth/)
- station recall: 94/94 · occurrence recall: 126/126 · token-station recall: 2/2
- missed stations: 0 · missed token stations: 0 (disagreement buckets, recorded not folded)
- whole-tree coverage: 36 files scanned, 0 scanner-run failures (coverage data; files outside the labeled sample are not recall denominators)

## M2 - M2 post-wash 9.3 compile rate
- denominator: 36 files (_CoqProject order)
- pre-wash pass: 32 (32/36) · post-wash pass: 14 (14/36) · delta(post-pre): -1/2
- buckets: own-fail pre 0 / post 1 · cascade-missing-dep-vo pre 4 / post 21 · wash-fail 3 · encoding-not-utf8 0 (every file keeps its bucket; no NOT-RUN folding)
- unwashable-target-absent: 256 statements carry conclusion-position bare forms (RED names) whose canonical carrier cures need Id/NatLe/QeqT-family definitions; carrier tokens found in project: none (checked mechanically over every project file)
- wash ledger: canonical cure4 pattern only (bare S -> Datatypes.S, derived mechanically from scan_v4 stations); Q-domain carrier cures (QeqT/QleT'/QltT/NatLe) have no in-project targets on this stdlib-only project and are recorded as unwashable-target-absent data
- per-file status:
  - theories/Algorithm/BoolAux.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/LetP.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/sTactic.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/OrderedListEq.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/OrderedListEq_ex.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/PolyListAux.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/rZ.v: pre=pass post=pass wash=applied patches=1 verify_vo=PASS
  - theories/Algorithm/wfArray.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/addArray.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/normalize.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/triplet.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/state.v: pre=pass post=own-fail wash=applied patches=3 verify_vo=NOT-RUN
  - theories/Algorithm/unionState.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/stateDec.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/stateExtra.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/doTriplet.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/doTriplets.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/interState.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/equalBefore.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/makeTriplet.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS
  - theories/Algorithm/ltState.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/stalmarck.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/restrictState.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/memoryImplement.v: pre=pass post=cascade-missing-dep-vo wash=applied patches=5 verify_vo=NOT-RUN
  - theories/Algorithm/algoDotriplet.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/algoDotriplets.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=wash-fail patches=5 verify_vo=NOT-RUN
  - theories/Algorithm/trace.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/interImplement.v: pre=pass post=cascade-missing-dep-vo wash=wash-fail patches=4 verify_vo=NOT-RUN
  - theories/Algorithm/interImplement2.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/interImplement2_ex.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/algoDilemma1.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=wash-fail patches=4 verify_vo=NOT-RUN
  - theories/Algorithm/algoStalmarck.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=applied patches=2 verify_vo=NOT-RUN
  - theories/Algorithm/algoTrace.v: pre=pass post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/algoRun.v: pre=cascade-missing-dep-vo post=cascade-missing-dep-vo wash=none patches=0 verify_vo=NOT-RUN
  - theories/Algorithm/complete.v: pre=pass post=cascade-missing-dep-vo wash=applied patches=7 verify_vo=NOT-RUN
  - theories/Algorithm/refl.v: pre=pass post=pass wash=none patches=0 verify_vo=PASS

## M3 - M3 erasure equivalence
- LetP: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 1 / post 1 · multiset equal=True · cluster delta: none
- rZ: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 0 / post 0 · multiset equal=True · cluster delta: none
- triplet: ERASURE-EQUAL/byte-identical · byte-identical=True · stations pre 0 / post 0 · multiset equal=True · cluster delta: none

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
