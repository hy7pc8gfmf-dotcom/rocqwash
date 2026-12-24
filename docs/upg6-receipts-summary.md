# UPg6 receipts summary (G-5, wave RW-UPG7-20261224)

Purpose. The merged upgrade wave RW-UPG6-20261224 (PR #263, merged into main as
`736c1cb`) described its acceptance work in terms of receipt files
(`receipts/impl6-*.json`, `receipts/oj6-judge.json`). Those receipts were
written to the executing session's private work directory and never entered the
commit tree: no `receipts/` directory exists in the repository at the
RW-UPG7-20261224 baseline `1e4a3d5` (verified by listing the checkout; the
PR-description wording is quoted here from the external audit report that
raised this gap, not from the raw PR body). This document closes the resulting
evidence-chain readability gap. It states, per item, what the wave concluded
and where the surviving authority lives in the tree. It reconstructs no
receipt contents.

Authority order. For every item below the authoritative evidence is what a
reader can check in the repository at HEAD: the resident suite cases, the
adjudication document beside the extraction products, the append-only
calibration ledger, the committed benchmark artifacts, and the CI workflow
definitions. Where a conclusion rests on a reading that is not reproducible
from the tree (a CI run observation, or the wave's own acceptance transcript),
the source is named as the external audit report (wave RW-UPG7-20261224 input
document; it lives outside the repository and is not cited by path). Where the
original receipt is unavailable, the row says so plainly.

## Per-item conclusions (V-1..V-8, plus the #264 increment)

The verdict column reproduces the external audit report's own grading of each
item (its per-item progress table); it is not a new judgment made here.

| Item | Audit grading | In-tree authority (resolves at HEAD) | Original receipt |
|---|---|---|---|
| V-1 R4 repo-wide PASS | Closed, with a registered gap (the `cure_invariants` baseline compile red) | `verified/extraction-products/ADJUDICATION-five-pattern-stations-20261224.md` (159 lines: the two-station false-positive adjudication, the coverage boundary, and the regeneration command); the bare and probe product sets under `verified/extraction-products/` (68 bare + 40 probe files, 34 modules, at `1e4a3d5`); the resident gate case `t_r4_conjunction_repo_pass` (suite roster row 104 in `tests/README.md`, wired in `tests/run_tests.sh`) | Unavailable (work-directory private). The per-module emission evidence document also lives outside the repository by design - the adjudication document states this itself (`work-impl6-v1/r4-canonical/emit-evidence.json`, caller-named temporary location) |
| V-2 RSI prescription execution face | Closed, limited to dry-run | `tools/rsi_exec.py` (1019 lines; declared `--selftest` with 8 vectors, re-runnable by anyone); the `cw.sh` `rsi-exec` route; the suite case carrying `tests/t_rsi_exec.py` | Unavailable (work-directory private); the dry-run acceptance verdict is re-derivable by running the face's own selftest and a dry run |
| V-3 PRM external-anchor audit in CI | Closed as a PR gate | `.github/workflows/prm-anchor-audit.yml` plus `.github/scripts/prm-anchor-audit-rows.json`; the workflow declares `on: pull_request` + `workflow_dispatch` at this baseline, so a main push does not trigger it by design | Unavailable; the per-commit check-success observations for #263/#264 are CI-side facts recorded in the external audit report, not readable in the tree |
| V-4 rubric R-PRM-1.4r2 calibration | Not promoted; the reading was filed conservatively and the rubric stays DRAFT | `docs/prm-calibration-ledger.jsonl`, the RW-UPG6 calibration row (actor `impl6-v4`, batch `RW-UPG6-20261224`, `rubric_ver` R-PRM-1.4r2, verdict `pending`; the file is append-only, and the same file now also carries the RW-UPG7 wave's own calibration row after it) | Unavailable (work-directory private); the `pending` verdict is the authority and is kept as `pending` here - nothing in this document promotes a DRAFT rubric |
| V-5 macOS advisory cure | Closed | `engine/plugins/task_ledger.py` around lines 668-686: both sides of the directory comparison go through `os.path.realpath` (the Darwin `/var` to `/private/var` symlink spelling difference), with the explanatory comment in place; no criterion loosened | Unavailable; the macOS CI success observations are CI-side facts recorded in the external audit report |
| V-6 external benchmark pilot | Pilot achieved; the wash capability gain measured zero, registered as such (delta=0 stated verbatim) | `benchmark/run_benchmark.py` (1241 lines, declared `--selftest` with 22 vectors); `benchmark/groundtruth/huffman-cc7d4cc-groundtruth.json`; `benchmark/artifacts/rwupg6-benchmark-huffman-cc7d4cc.json` and `.md` (one public Rocq project, `rocq-community/huffman@cc7d4cc`) | Unavailable (work-directory private); the artifact pair is the committed authority and carries the delta=0 declaration |
| V-7 Prop-to-Set semantic boundary section | Closed | `README.md`, section "Semantic Boundary of the Wash" (claims no semantic equivalence, only conclusion-position predicate-carrier replacement plus compilability); the English mirror under `README_EN.md` honest-boundaries | None needed; the sections are the authority |
| V-8 stale-document alignment | Closed | `README.md` (case-count passages re-anchored to `tests/README.md`; the 103/106 tool wording), `docs/CAPABILITY-INDEX.md`, `docs/census-tools.json`; `tools/count_guard.py` re-run stands as the permanent side-evidence (6/6 green) | None needed; the documents are the authority |
| #264 suite isolation and parallelization | Closed; the compression ratio depends on the machine (see below) | `tests/run_tests.sh`: the startup block exporting an empty `GIT_CONFIG_GLOBAL` (fixture commits never gpg-sign), and the opt-in `ROCWASH_SUITE_JOBS=N` parallel roster (default 1, byte-identical report); `docs/ci-triage-table.json` entry R26 | None needed; the script and the triage entry are the authority |

## The V-1 coverage boundary, in its UPg6 form and after this wave

The UPg6 suite row states the boundary verbatim (suite roster row 104 in
`tests/README.md`): the products cover the 34 modules that compile, and
`cure_invariants` carries a standing baseline compile red and carries no
extraction product. The registered gap behind that boundary (GAP-16) was
promised promotion to the next wave's work list, and the external audit
carried that promise as item W-1 of the present wave. Concretely, the same
wave that lands this document also fixes the `rewrite` match failure in the
`verified/cure/cure_invariants.v` proof body (statements byte-identical) and
re-emits the extraction products to 35 modules through
`verify/_r4_extract_emit.py`; the suite row is updated by that item's own
acceptance. At the time this document was written, the proof-body fix was
present in the working tree and the re-emission was in progress in the same
change set; readers should trust the suite row, not this paragraph, for the
final module count.

## Performance wording for #264 (machine-dependent, as registered)

The suite-time compression reported by #264 depends on the machine and its
load, because the suite's compile work runs serially behind the thermal
guard. Three first-hand readings exist and they differ by design: the #264
report itself read 6m49s on its machine, the audit machine read 17m12s at the
same `JOBS=6`, and the CI local lane read 11m33s. No cross-machine multiplier
is claimed anywhere in this wave. The one gain that does not depend on the
machine is structural: the 30-45 minute gpg fixture-commit hang is eliminated
by the startup isolation, and that elimination is the certain benefit of
#264.

## Reading discipline

Every pointer above is a repository path, not a copy of the pointed-to
content; the pointed-to files remain the authority (paths-not-contents).
Nothing in this document edits a landed adjudication record, a suite file, or
a ledger row, and nothing here changes a capability count. Where this
document and a resident suite case ever disagree, the suite case governs.
