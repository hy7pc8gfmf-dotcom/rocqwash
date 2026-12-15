# P1b ledger 叶 README · P1b Ledger Leaf README

> 波 wave: coq-p1bc-20261215 · 分支 branch: feat/coq-p1bc · 单写者 single writer:
> P1b ledger-leaf construction seat · 铸成 cast: 2026-12-15 · 源 source:
> rocqwash tools/prm_ledger.py state/seen-set sections (first-hand line reads).

## Contents 交付内容

| File | Role | Shape |
|---|---|---|
| `ledger_model.v` | Q-domain model: landed row record, admission-state lookup (last matching row in file order), dual-axis seen set + idempotent append, rubric_ver closed inventory | pure definitions, zero proofs |
| `ledger_theorems.v` | Theorem battery: three headline theorems + supporting lemmas + frozen vectors + tail audit block | 16 proof-bearing constants, all `Defined`, all `Print Assumptions` Closed |

## Headline theorems 三定理

| Name | Work order id | Statement (Set-carried face) | GRADE |
|---|---|---|---|
| `state_frame` | T-L1 | appending a row for domain X leaves `state_of y` unchanged whenever `Nat.eqb (row_domain r) y = false` | T |
| `seen_set_idempotence` | T-L2 | a replay whose fingerprint is already in the carrier-axis seen set lands zero new rows (`append_row L r = L`); id-axis twin included | T |
| `rubric_ver_closed` | T-L3 | the rubric_ver value set is closed by its inductive definition (eight-case computational closure certificate) | C |

GRADE distribution over all 16 proof-bearing constants: T x 3 / C x 13, each C
row annotated with its irreducible class (definitional closure, discriminative
semantics, interface forward) or its computational-certificate face. No
inflation; the T-L2 headline body is disclosed in its GRADE comment for
re-grading.

## Verification evidence 验收证据 (measured 2026-12-15)

| Check | Command | Result |
|---|---|---|
| Compile (proof 1) | explicit 9.3 binary `coqc.exe ledger_model.v` then `coqc.exe ledger_theorems.v` (cwd this dir) | both rc 0, zero Error/Anomaly/warning |
| Assumptions (proof 2) | `Print Assumptions` after each constant, run inside the compile | 16 x `Closed under the global context`, zero Axioms lines |
| Magic anchor (proof 0) | `head -c 8` on both `.vo` | `436f7121000160bc` (Rocq 9.3 / 90300) both files |
| coqchk (proof 3) | same-root `coqchk.exe -Q . "" ledger_model ledger_theorems` | rc 0, `Modules were successfully checked` |
| Forbidden words | comment-stripped scan | zero command occurrences; Qed count 0 (all `Defined`) |
| Vacuity scan (K2.1) | per-proof tactic inventory | zero single-tactic shells; GRADE-to-tactic alignment 16/16 |
| Differential bridge (proof 4) | not in this seat's work order (model + three theorems) | not run; registered gap, bridge seat supplies it |

## Model boundaries 模型边界 (honest faces)

1. sha256 face out of bounds: the live fingerprint is sha256 over the four
   carrier keys (`prm_ledger.py:143-150`); no collision-freedom axiom is
   admissible, so the model carries the fingerprint as an opaque key and the
   idempotence theorems are conditional on seen-key membership (they hold for
   every key assignment).
2. String fields (round/domain/actor/batch per `:183-187`) are modeled as
   decidable ordinal keys; string identity and `sanitize_token` (`:248-249`)
   faces are out of the model.
3. rubric_ver: the live validator enforces a non-empty string only
   (`:183-187`); the calibration ledger carries eight distinct measured values
   (counts 20/1/91/13/8/44/61/1, measured 2026-12-15 in
   `docs/prm-calibration-ledger.jsonl`). The closed inductive is the MODEL-face
   frozen inventory of that measured set; no cross-chain consistency law is
   claimed (killed claim F1 stays killed).
4. Metrics numbers live in the Q domain (exact rationals): the Python
   non-finite gate `_check_finite` (`:153-164`) is vacuously closed here
   because Q has no NaN inhabitant.
5. Shared prelude D0 was absent at cast time; the leaf is self-contained
   (route-leaf precedent) and the prelude dedup ticket stays with the prelude
   seat (registered gap).

## Build 构建

Rocq 9.3 explicit binary only
(`D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe`,
coqchk same root); the bare PATH name is banned. Compile order:
`ledger_model.v`, then `ledger_theorems.v`.
