# ci-knowledge: directory charter and knowledge-source register (`docs/ci-knowledge/`).

> **README.md** (this file): the charter of the `docs/ci-knowledge/`
> directory and its register of the external knowledge sources that the CI
> knowledge faces of this repository cite.
>
> Purpose.  Register the five authoritative knowledge sources (three
>   evidence cards under `D:/CI/cards/`, the `cw-ci-sop` skill face v2.18,
>   and the Set-repository CI process index `D:/CI/CI_Set.md` v1.11) plus
>   the pure-constructive constraint face (`构造性约束.txt` item 4,
>   line 19); state each source's contribution domains; record the current
>   all-passing baseline (head `0914145`, run 49064485420); route the
>   update discipline to the update-protocol member (slot `S14`). The
>   register is the `SOURCES` domain: knowledge faces cite a source by
>   path plus contribution domain; no source text is copied wholesale.
> Interface.  Markdown prose face, read by repository readers and graded by
>   `tools/norm_lint.py` under `docs/annotation-standard-v1.0-20261113.md`;
>   no execution surface (same rule as `CHANGELOG.md`). Registered sources
>   are read-only citations; nothing under `D:/CI/`, the skill directory,
>   or the outgoing-package archive is modified through this directory.
> Dependencies.  Plain Markdown only. Registered sources are external faces
>   whose per-row state stamps live in section 2; no other data dependency.
> Evidence.  Every register row names the source path, a state stamp, its
>   contribution domains, and first-hand anchors (build-run numbers,
>   commit hashes, card line numbers), so each row is checkable against
>   the cited source; the baseline row against the cited run and chain.
> Exit-codes.  Not applicable: this face carries no execution surface; the
>   grading tool keeps its own 0/1/2/9 contract.

## 1. Directory charter

This directory holds the CI knowledge layer of the repository. The upgrade
plan assigns it these member slots: knowledge cards carrying `CI-K-*`
identifiers, the anchor ledger, the phase axis, the gate crosswalk, the
query-face and validator specifications, the regression suite specification,
the rubric and pack examples, the rehearsal, the update protocol, and the
change ledger. This charter registers the sources and the rules; each member
face declares its own owner and surface in its own header when it lands.

Charter rules:

1. One file, one owning agent. Sibling faces owned by the same agent (an
   English canonical face and its `.zh.md` archive sibling, or the
   bilingual change-ledger pair) are not a cross-agent conflict.
2. Every knowledge claim carries a first-hand anchor: a build-run number, a
   commit hash, or a card line number. A claim without an anchor does not
   enter a knowledge face of this directory.
3. Sources are cited, never copied: a knowledge face names the source path
   and the contribution domain it draws on, with section 2 of this file as
   the register those citations point at.
4. The five-field header of this file is the house form for the directory;
   every member face carries its own such header, graded by
   `tools/norm_lint.py` under `docs/annotation-standard-v1.0-20261113.md`.

## 2. Register of knowledge sources (the `SOURCES` domain)

Rows 1 to 5 are the five registered knowledge sources. Row 0 is the
constraint face: it constrains how casting rules may be paraphrased anywhere
in this directory and is not itself a knowledge source.

| Row | Source face (read-only citation) | State stamp | First-hand anchors |
|---|---|---|---|
| 0 | `构造性约束.txt` item 4, at `attn/10-任务包-外发/外发任务包-祖光照-ZT17-收口冲刺滚动波-20261210/00-正本必读/构造性约束.txt` | pure-constructive casting constraints, English item list | line 19 |
| 1 | `D:/CI/cards/E-CI-QEQ-ZLEVEL-REWRITE-FAMILY-20261211.md` | symptom-family card, amended `20261213` | card lines 16-29 and 38-43; build runs 49063764278, 49058908719, 49064485420; commits `5e985ab`, `0914145` |
| 2 | `D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md` | certification card, twelve-build history | card lines 9-17, 19-29, 31-36, 37-38, 42-48, 50-60; build runs 48909423361 and 49064485420; commits `dd2261a` through `88c7837`, `814349d` through `0914145` |
| 3 | `D:/CI/cards/E-CI-DEPPRECHECK-CLOSURE-20261213.md` | closure-break card, `wave-2` family | card lines 28-32, 34-41, 42-47, 49; build runs 49014783946, 49058908719, 49064485420 |
| 4 | `C:/Users/Live/.zcode/skills/cw-ci-sop/SKILL.md` | skill face v2.18, stamped `20261213` in its statute rows | list heading `§4` at line 265, items 23 and 24 at lines 289-290; `§6·H` at lines 436-447 |
| 5 | `D:/CI/CI_Set.md` | process index v1.11, stamped at line 1 | lines 1, 4, 40-44, 91-92, 105-109 |

Contribution domains, per row:

- Row 0. Item 4, quoted: `NO Prop leakage: statement faces carried by
  Set/Type; zero new statement-level Prop declarations (proof-internal Prop
  logic of a Type-statement is acceptable).` This is the wording constraint
  for every paraphrase of casting rules in this directory; the Set-side echo
  of the same rule is the boundary declaration at `D:/CI/CI_Set.md` line 4.
- Row 1. Symptom-to-fix knowledge for statement-level rewrite failures: the
  finding that `Qeq` is a Z-level equation definition, with the card's
  symptom-to-fix table of 14 rows (lines 16-29; the row count was checked in
  the session that wrote this register by listing the table lines), and the
  four `wave-2` cases (lines 38-43): the ISO dash date-stamp word-face ban
  (the eight-digit form `20261213` is the canonical date form in `.v`
  faces), the cross-generation `.vo` law (recompile from the `.v` source
  against this tree), the `star_disc` verbatim transplant paradigm, and the
  `Qle_QleS` iff-bridge canon for Coq 9.3 projection bodies.
- Row 2. The certification-sequence knowledge: the seven-commit sequence
  table (lines 9-17) with its build-run ledger (lines 19-29); the five gate
  precedents (lines 31-36): the poison-token import law (`Lra` pulls the
  classical reals into the constructive tree, `Lqa` is the Q-layer source;
  the import line alone is scanned), the coqchk command-line debt of the
  full-tree `-admit` list against the Windows 32K process limit with the
  `-norec` migration and the `gate2` calibration that separates stdlib
  naming from tree-local naming, the four axiom-free-born pathology types
  of `gate7` (external-lemma coerce, witness coerce, missing name on a Prop
  face, type-first match), the dual-register retirement law, and the
  three-element pass criterion (run number, conclusion, COQCHK_ALL_PASS);
  the baseline replacement record (lines 37-38); the `wave-2` continuation
  (lines 40-48, builds eight through twelve) and the ten-case family
  (lines 50-60), which includes the freshness triple check for
  machine-read verdicts (fresh output path, directly captured exit code,
  exit code cross-checked against the verdict fields), the soft-reset
  integration flow, and the PRM embedded-documentation workflow pattern
  (pack, blind judgment, route, score, ledger).
- Row 3. The closure-break family knowledge: the CI coqdep dependency
  precheck stops the run at step one when a pushed batch omits dependency
  bodies (lines 28-32); the seven counter-example patterns (lines 34-41);
  the five-law form (lines 42-47): local DEP-PRECHECK simulation before
  every push, the recursive Require-closure walkthrough with its source
  priority order, the cross-generation `.vo` law, the four integration
  steps
  (verbatim placement, topological register insertion with the R anchor,
  `_CoqProject` registration, bottom-up build verification), and sidecar
  fingerprint files written as each build passes; the three pre-push
  questions (line 49).
- Row 4. The statute layer the cards point back to: the twenty-four-item
  prohibited-practices list (heading at line 265) with item 23, the
  dual-register retirement law (line 289), and item 24, the local
  DEP-PRECHECK simulation law (line 290, which entered the list in v2.18);
  and `§6·H`, the certification-precedents section in full (lines 436-447,
  including the four `wave-2` additions at lines 444-447). In-file statute
  stamps observed while writing this register: v2.15 (line 14), v2.16
  (lines 286-288), v2.17 (lines 289 and 436), v2.18 (lines 290 and 443).
- Row 5. The process index: baseline currency (line 1: head `0914145`, run
  49064485420, 1396 modules COQCHK_ALL_PASS, `gate2` CLEAN, `gate7` 19/19
  clean, `gate4` FAIL=0); the Set-versus-Main canonical boundary
  declaration (line 4); the gate and preflight table row with its three
  standing notes (lines 40-44: the coqchk `-norec` migration, the `gate2`
  stdlib-naming calibration, the `gate7` pathology types with the explicit
  long build cap for heavy-closure modules); the word-face statute history
  rows (lines 91-92); and the certification history rows with their
  constraint-application records (lines 105-109).

## 3. Baseline state

- Current all-passing canonical baseline: head `0914145`, run 49064485420
  (attempt 1, continuous full channel), 1396 modules COQCHK_ALL_PASS,
  `gate2` CLEAN, `gate7` 19/19 clean, `gate4` FAIL=0.
- Commit chain of the integration sequence: `814349d`, `6842d85`, `9d3535c`,
  `5e985ab`, `0914145` (five commits, all GPG-signed).
- Build-run history: 48748313199, 48751981715, 48755887662, 48764743587,
  48805461437, 48863484557, 48909423361 (the first certification sequence,
  ending at baseline `88c7837`), then 48961190884, 49014783946,
  49058908719, 49063764278, 49064485420 (`wave-2`, ending at the current
  baseline); twelve builds in total.
- Superseded baselines do not flow back: `0d75450` (run 47692348350) was
  retired at `88c7837`; `88c7837` (run 48909423361) was retired at
  `0914145`.
- Source of truth: `D:/CI/CI_Set.md` line 1; the baseline replacement
  record is `D:/CI/cards/E-CI-FINALCERT-SEVENFURNACE-20261212.md` line 37.

## 4. Update discipline (points at the update protocol)

Updates to this register and to every member face of this directory are
governed by the directory's update-protocol member (slot `S14` of the
upgrade plan); this file does not define its own update rules. Until the
protocol face lands, the register is append-only at row level: a new source
or contribution domain is added as a new row or bullet; an existing row
changes only through the update protocol; a retired baseline moves to the
superseded record in section 3 with its run number and is never deleted.
