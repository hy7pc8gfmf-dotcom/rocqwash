# PRM-FBUP3-20261229 Upgrade Volume

> **Schema**: `prmfb-upgrade-volume/1` · **Wave**: PRM-FBUP3-20261229 (third PRM feedback upgrade wave; volume generation v3) · **Date**: 2026-12-29 · **Seat**: impl3-docs (P3, docs implementation)
> **Lineage**: wave clone `D:/ComplexAnalysis/attn/_prm-fbup3-20261229/clone`, branch `feat/prm-fbup3-20261229`, HEAD `3535ebed9e271f5d58acc0d2f3a89c22d5434789` (= main tip after #278; working tree clean at first write, measured this session). Wave-2 lineage = `D:/ComplexAnalysis/attn/_prm-fbup2-20261221/` (U2-1..U2-39); wave-1 lineage = `D:/ComplexAnalysis/attn/_prm-upgrade-20261220/` (UPG-1..UPG-27).
> **Standards**: zero compile (no coqc/rocq/coqchk/ocaml anywhere; COQ-EXEMPT wave per SHARED section 6 - no Coq module is delivered, reason declared); zero network (gh api read-only exempt, none used); `python -I` only; integer arithmetic only, zero floats; statistics live-read from the data faces at mint time, never transcribed from prose; append-only errata discipline; paths-not-contents (this volume cites the governing faces and carries only what the wave design routes through it); constructive red-line: no axioms, no admissions, no skips, every routed item lands an artifact or an explicit PENDING/registration state.
> **Governing faces**: `design/upgrade-ledger3.json` (`prmfb-upgrade-ledger/3`, 33 items U3-1..U3-33, fb3-assembler) · `design/gaps.md` (assembler-unified GAP registry, ARB-10) · `design/file-plan.json` (`prmfb-file-plan/1`, W-1..W-25) · `design/closure-matrix-source.json` (`prmfb-closure/2`, 3099 rows) · `mined/AGGREGATE.json` (`prmfb3-aggregate/1`) · `corpus-manifest.json` (`prmfb3-corpus/1`, wave-root) · `mined/BATCHES.json` (`prmfb3-batches/1`) · `mined/dispositions/` (20 seat outputs + 2 seat-owned generator scripts) · `SHARED-BRIEF-PRMFB3-20261229.md`.

## 1. Data-face statistics (live-read at mint time)

All figures in this section were read from the data faces during this mint; those files are the single sources and this section only indexes them. One path discrepancy declared up front: the corpus manifest lives at the wave root (`corpus-manifest.json`), not under `mined/` as the SHARED brief's section 1 line reads; every other cited path was verified as read.

- **Corpus intake** (`corpus-manifest.json`, `prmfb3-corpus/1`): **97 entries / 420 files / 2049 raw rows**, root `D:\ComplexAnalysis\attn\10-任务包-回传`.
- **Unified feedback rows** (`mined/AGGREGATE.json`, `prmfb3-aggregate/1`): `total_rows` = **1876** from **77 normalized entries** (all 77 carry rows>0; the 97−77 = 20 zero-normalized entries are the receipt-only entries adjudicated by fb3-schema-audit, its claim-9); schema variants: **legacy 1716 / canon 18 / canon-untyped 142**.
- **Origin split** (live re-count over `AGGREGATE.rows`): **new 788 / consumed-dup 1088** (the consumed stamp is content-fingerprint membership against the two prior landed waves; `consumed_hash_sources` names 531 consumed hashes, the fbup1 landed ledger `clone/docs/prm-feedback-fbup-20261220.jsonl` and the fbup2 glob `_prm-fbup2-20261221/mined/*/prm-feedback.jsonl`).
- **Duplicate census**: `duplicate_triples` = **373** fingerprint groups, `duplicate_row_occurrences` = **811** in-package duplicate rows; `evidence_missing_rows` = **69**; `untyped_rows` = **142** (kind slot absent; loud bucket, never guessed).
- **Structural receipt skips**: `skipped_rows_total` = **173**, every one `no-schema-match` (typed, zero unparsable); `schema_signatures_unmatched` = **30** signature families in the aggregate top-30 census - see section 2 for the full 71-family adjudication.
- **Kind census**: **55 distinct kinds, sum 1876**; the largest: worked 705, doc-gap 539, missing-feature 168, untyped 142, broken 77, feature-request 50, behavior-gap 33, missing_feature 25, face-coverage-gap 10, friction 10, process-defect 10, process-gap 9 (full map in the aggregate `kinds`).
- **call_point census** (live re-count over the slot union `call_point/face/phase/tool/tool_face`): **452 distinct values, sum 1876**; highest-frequency: `other` 324, numeric_probe 176, mcp-install 128, prm_pack 76, statement_probes 41, L0-mechanical 30, i18n_verify 24, capability_index 19, `numeric_probe (mcp__rocqwash__numeric_probe)` 16, `mcp__rocqwash__numeric_probe` 16 (the literal-prefixed forms double-count the same face - folding evidence recorded by fb3-schema-audit claim-6).
- **Batch table** (`mined/BATCHES.json`, `prmfb3-batches/1`): **16 batches b00..b15, at most 5 entries each** (b00..b14 carry 5 entries, b15 carries 2; 77 entries total).
- **Disposition outputs** (`mined/dispositions/`): **20 seat outputs** (16 batch seats fb3-b00..b15, 3 cluster seats fb3-cluster-broken/docgap/ops, fb3-schema-audit) plus 2 seat-owned generator scripts (`fb3-b14.gen.py`, `fb3-cluster-ops.build.py`) which are not disposition outputs. The 16 batch files carry **1876 rows partition sum = 1876, machine-checked this session** (b00 136, b01 41, b02 108, b03 105, b04 89, b05 120, b06 65, b07 23, b08 154, b09 191, b10 208, b11 77, b12 99, b13 228, b14 86, b15 146).
- **Prior waves** (for the three-wave account): fbup1 = 288 rows (wave-1 landed ledger), fbup2 = 762 rows (wave-2 ledger + matrix).

## 2. Schema four-generation ledger (SHARED section 2; fb3-schema-audit governance)

Four schema generations coexist in this corpus; the slot normalizer folds the spelling drift, and the fourth generation (structural receipts) is adjudicated, not silently skipped.

**Slot normalization table** (the candidates the normalizer folds; extra keys are kept verbatim as provenance slots):

| slot | candidate spellings (current normalizer) |
|---|---|
| call_point | `call_point` / `face` / `phase` / `tool` / `tool_face` |
| kind | `kind` / `category` / `class` (all three absent = the canon-untyped bucket) |
| what | `what` / `verdict` / `symptom` / `detail` / `claim` / `problem` / `note` / `points` |
| suggestion | `suggestion` / `suggest` |

**Generation ledger**:

1. **Gen 1 - legacy**: 1716 rows (`schema_variant=legacy`), the free-form emission of the pre-canon return packages.
2. **Gen 2 - canon**: 18 rows (`schema_variant=canon`), the nine-field canon form.
3. **Gen 3 - canon-untyped**: 142 rows (`schema_variant=canon-untyped`), canon-shaped with the kind slot absent; a loud bucket on the account (`untyped_rows` = 142), never back-filled by guess.
4. **Gen 4 - structural receipts, correctly skipped**: 173 rows, all `no-schema-match` (count/payload/receipt/verdict-shaped machinery, not feedback opinions). The aggregate's top-30 signature census (`schema_signatures_unmatched` = 30) truncates; fb3-schema-audit's full census reads **71 families / 173 rows** (claim-1: the extractor truncates at 30, `scripts/extract_feedback3.py:196-197`, the tail carries 41 further families). Verdict split by rows: **receipt-skip-confirm 154 + slot-expansion-seatless 12 + slot-expansion-clean 4 + slot-expansion-curated 3 = 173** (family split 65/1/3/2; `closure_guarantee`: every one of the 173 skipped rows is adjudicated by sig-join, zero silent drops). Inside them, **19 rows carry genuine feedback** (12 full-canon-minus-seat + 4 clean-candidate + 3 curated; claim-2), and 24 rows are the standing law-2 receipt family - both routed to governance through U3-22/U3-7/U3-5, the 173 rows themselves carried under **U3-31** in the closure matrix annex.

**Ratified vocabulary and the next emission schema**:

- **Kind vocabulary** (claim-5): the raw 55 kinds merge 9-to-1 into **47 normalized kinds, row sum 1876, zero loss**; the spec-core five words carry 1574 rows after merges; untyped stays loud.
- **call_point dictionary** (claim-6): current candidates carry corpus folding evidence (face 37 / phase 7 / tool 71 / tool_face 52 rows); additions `target`/`description`/`summary`/`observation`/`proposal`/`type` ratified with quantified absorption; the cp-optional rule rejected (see `call_point_dictionary.rejected`).
- **Emission schema `PRM-FEEDBACK-spec-v1.1-fbup3`** (claim-7; ledger U3-29): nine spec fields, four variants (legacy / canon / canon-untyped / **canon-seatless**), the ratified candidate additions, seatless admission rule A1, and the full-census loud-tally requirement. Status: schema-seat final draft; **landing owner = impl3-docs (P3)** - but the spec-canon copy mint was **not enumerated in this seat's ask** (the four tasks were the volume, the matrix face, the errata block, the release patch), so it rides **IN-FLIGHT** and is registered in section 11 as an open landing duty. Until it lands, the v1.0 in-repo canon (`clone/docs/PRM-FEEDBACK-spec-v1.0-20261211.md`, U2-32) stays the spec of record.
- **Gen-4 extractor increments** (registered, next wave's P0 lane; ledger U3-29, GAP G-41): the path discriminator in row src (claim-10: 1876 rows carry only 1610 distinct src strings; 239 srcs are doubled / 266 extra rows because the manifest lists the same feedback basename under two subdirs of one entry - `out/` vs `out/v-modules/` byte-copies), the materialization of the 16 absorbed rows, and the lift of the signature-census top-30 truncation.

## 3. Dedup accounting (SHARED section 3, four layers; ARB-4 composition)

- **Layer 1 - consumed anchor (mechanical)**: 1088 rows carry `origin=consumed-dup` (content-fingerprint membership in the fbup1+fbup2 landed sets; live re-count new 788 / consumed-dup 1088). Batch seats labeled 949 of them `dup-of-consumed`; the **union governs: 1105** rows are dispositioned `dup-of-consumed` under **U3-30** (139 origin-stamped rows the seats labeled otherwise are normalized to the layer-1 composition rule; 17 seat-marked rows with `origin=new` carry layer-4 anchors against landed content and keep those anchors verbatim).
- **Layer 2 - in-package duplicate pairs**: the mutual-copy class is ruled by fb3-schema-audit claim-4 / claim-3 with governing = first arrival (b13): the `zeng-RED32-044-20261228` vs `-dup1229-1229` pair is a full mutual copy at fingerprint level (**28 paired groups / 56 rows, all origin=new, governing = zeng-RED32-044-20261228**), and the `zeng-RED32-037-multi` vs `曾栢源返回包-RED32-037至040加落位窗八至十-20261228` campaign pair resolves the same way. All 44 non-governing slot rows are recorded as one counted record under **U3-21** (44 rows).
- **Layer 3 - cross-batch duplicate_map** (`fb3-schema-audit.duplicate_map`): **1065 distinct fingerprints = 692 singletons + 373 multi-groups**; extra rows 811 = **234 new** (the duplicate-of population) + **577 consumed-dup**; scope split: cross-entry 335 groups (157 consumed / 178 new), within-entry 38 groups (6 / 32); governing rule = consumed-dup origin first, then first arrival (manifest scan order), then lexicographic src, with the corpus write-order tie rule; **homogeneity proof: 0 mixed-origin groups** (554 all-new + 511 all-consumed-dup). The 145 fresh duplicate-of rows resolved transitively to their governing row's item through this map (0 unresolved); the governing src string is shared by more than one member in 77 of the 373 groups (byte-identical manifest copies; role marking positional, exactly one governing member asserted per group).
- **Layer 4 - the landed tree**: the two prior waves' upgrade ledgers and closure matrix are the consumed-of-record (UPG-n/U2-n entries); tree state governs landing claims (ARB-5) - a fresh row whose face is already cured at tip 3535ebe is a pre-alignment re-hit recorded under U3-10, not re-implemented.

**Normalized dedup census for fbup3** (ledger `row_accounting.dedup_census_fbup3.normalized_governing`): dup-of-consumed **1105** · duplicate-of **145** · in-corpus slots **44** · fresh-governing-singleton **554**; every one of the 1876 fbup3 rows carries its governing coordinates in the closure matrix `dup_governing` column.

## 4. Disposition master table (references `design/upgrade-ledger3.json`)

The ledger (`prmfb-upgrade-ledger/3`, fb3-assembler) is the per-family governing carrier; this table is its index. **33 items U3-1..U3-33**; disposition-class counts (multi-class items counted once per class): FACE-FIX 12, DOC-FIX 10, FEEDBACK-NOTE 5, UPSTREAM-REQUEST 4, RUBRIC-AMEND 3, TEMPLATE-ITEM 2, LEDGER-ROW 2. Dedup status: new 15, partial 15, dup-of-landed 1, duplicate-of 1, dup-of-consumed 1. Row governance is machine-checked: the fbup3 fresh rows partition across the items **1876/1876** (sum of governing totals excluding U3-1/U3-31 = 1876, re-summed this session), and the matrix histogram equals the ledger's `row_governance.governing_total` values item by item.

| item | disposition | governing rows | owner lane (from `repo_path`) | title |
|---|---|---|---|---|
| U3-1 | DOC-FIX | 3099 (matrix carrier) | impl3-docs + fb3-assembler | Closure matrix expanded to all three waves plus the 173-row receipt annex (proposal sec.2.1.4 deepening) |
| U3-2 | RUBRIC-AMEND + FACE-FIX | 6 | impl3-rubric + impl3-faces | Rubric deepening (sec.2.1.1): C.4 machine-check regression state + wave-3 clause set |
| U3-3 | FACE-FIX | 2 | impl3-faces | prm_score deepening (sec.2.1.2): --anchor-required landed state + release-wave battery clause |
| U3-4 | FACE-FIX | 0 (zero-row, ARB-11) | impl3-faces | prm_ledger deepening (sec.2.1.3): --stale-pending landed state + carrier-form line |
| U3-5 | UPSTREAM-REQUEST | 152 | volume carrier; platform authority | prm_feedback MCP face registration: the G6 standing missing-face family (largest family of the corpus) |
| U3-6 | FACE-FIX | 3 | impl3-faces + docs | Experience-face family residue: two-store pointer hint + card-index promotion flow + ledger-path pin + familyId |
| U3-7 | DOC-FIX | 12 | impl3-docs | Census/roster count-face reconcile: census_rescan refresh + dated errata continuation (extends U2-15) |
| U3-8 | DOC-FIX | 23 | impl3-docs + impl3-faces | Routing and face-contract wording umbrella (docgap CL1 primary) |
| U3-9 | FACE-FIX | 1 | impl3-faces | Statement-face Coq acceptance open half: Lean-gate grammar on Coq carriers (NOT landed at tip) |
| U3-10 | FEEDBACK-NOTE | 2 | no diff (cures landed) | Landed-cure re-hit record at tip 3535ebe |
| U3-11 | FACE-FIX | 1 | impl3-faces | verify_prm_install open residue: manifest auto-detect climb + -B/pyc residue |
| U3-12 | FACE-FIX + DOC-FIX | 8 | impl3-faces | Home-gate near-miss diagnostics residual (extends U2-16) |
| U3-13 | DOC-FIX | 19 | impl3-docs | Canon-content errata wave-3 set (CL2 + K22/K23) - section 7 of this volume |
| U3-14 | RUBRIC-AMEND + DOC-FIX | 2 | impl3-rubric + impl3-docs | PRM feedback row canon enforcement: eight-vs-nine key drift + spec carriage |
| U3-15 | FACE-FIX | 5 | impl3-faces + docs | PRM face schema shape contracts (prm_gt_backfill/prm_route/pack battery) |
| U3-16 | UPSTREAM-REQUEST + TEMPLATE-ITEM | 7 | volume carrier; dispatcher authority | Kit/release packaging family (GAP-B-1/B-5 lineage) |
| U3-17 | TEMPLATE-ITEM | 136 | impl3-docs volume carrier | Wave-minting clause set FB30-FB60 - section 9 of this volume |
| U3-18 | RUBRIC-AMEND | 1 | impl3-rubric | Falsification-battery deepening: vacuity controls + claim-authorship clauses |
| U3-19 | LEDGER-ROW | 96 | P4 (oj3-prm-judge) | Calibration ledger appends, domain=PRM-FBUP3-20261229 - PENDING until P4 runs |
| U3-20 | FEEDBACK-NOTE | 191 | impl3-docs volume carrier | Positive baselines and working-loop confirmations - section 10 of this volume |
| U3-21 | FEEDBACK-NOTE | 44 | record (no diff) | In-corpus duplicate-slot record (schema-audit governing rulings) |
| U3-22 | UPSTREAM-REQUEST | 30 | volume carrier; platform authority | Dispatcher/platform/concurrency registrations (ten families) |
| U3-23 | FACE-FIX | 3 | impl3-faces | PRM face carrier-form description lines (prm_pack spec path; prm_ledger --append file) |
| U3-24 | FACE-FIX + DOC-FIX | 2 | impl3-faces | numeric_probe worked-example lines + power-of-ten guard owner decision (GAP-B-7) |
| U3-25 | FACE-FIX | 2 | impl3-faces | prm_pack blindness-leak diagnostic row |
| U3-26 | DOC-FIX | 21 | impl3-docs | Docs wording set: skills-canon sentence, coqchk stderr doc, codepoint errata notes |
| U3-27 | FEEDBACK-NOTE | 0 (zero-row, ARB-11) | design faces (registry) | gate4/verify deferral record (inherited GAP-A2) |
| U3-28 | DOC-FIX | 0 (zero-row, ARB-11) | impl3-docs/faces | axiom_guard ceiling line verification duty (GAP-B-3) |
| U3-29 | DOC-FIX | 0 (zero-row, ARB-11) | impl3-docs landing owner | Emission schema v1.1 landing + gen-4 extractor increments (section 2) |
| U3-30 | FEEDBACK-NOTE | 1105 | record (no diff) | Consumed-anchor record under the fbup1+fbup2 landed ledgers (layers 1+4) |
| U3-31 | LEDGER-ROW | 173 | matrix annex (this run) | Receipt-annex governance id for the 173 structural rows |
| U3-32 | UPSTREAM-REQUEST | 1 | volume carrier | Exact-claim expressiveness registrations wave-3 |
| U3-33 | FACE-FIX | 1 | impl3-faces | net_diag pool-state awareness + budget knobs (verify-then-implement) |

**Landing state of record**: every fbup3 implementation landing reads **PENDING** in the ledger and in the closure matrix as of this volume's mint - the impl3-faces/impl3-rubric lanes and P4 had not run at mint time (clone working tree was clean at base 3535ebe at first write). No PENDING value is filled with a plausible state; empty self-cert slots are the legal state (section 11).

## 5. Proposal sec.2.1 deepening coordinates (the four PRM-family reinforcements)

`D:/ComplexAnalysis/rocqwash-修复与增强建议-20261221.md` section 2.1 was fulfilled in wave 2 by four items (U2-2/U2-3/U2-4/U2-1); wave 3 deepens each per new feedback (ledger `proposal_landings`):

- **sec.2.1.1 → U3-2** (impl3-rubric + impl3-faces): band-centering, extraction-gate GT shape, canon-vocabulary clauses; the sec.C.4 machine-check + DRAFT-consumption guard from U2-2 is impl3's to land (state at the fbup3 base: not in-tree, registered-not-assumed).
- **sec.2.1.2 → U3-3** (impl3-faces): `--anchor-required` (unavailable=RED) + the six-face release battery pinned as the wave-out gate clause; default zero-network unchanged.
- **sec.2.1.3 → U3-4** (impl3-faces): `--stale-pending` machine-readable query + the `--append` carrier-form description line (shared with U3-23); zero fbup3 rows fire the demand directly (ARB-11 zero-row form).
- **sec.2.1.4 → U3-1** (fb3-assembler raw material + impl3-docs docs face): the closure matrix standing machine artifact extended to all three waves + the receipt annex - **landed this seat's round** (section 11).

Out of scope for this wave by the brief: the proposal's U-series (CI topology) and sections 2.2-2.4 (other lanes).

## 6. Disposition-class vocabulary and the seven-field chain form

Disposition classes: `RUBRIC-AMEND` / `FACE-FIX` / `DOC-FIX` / `TEMPLATE-ITEM` / `UPSTREAM-REQUEST` / `LEDGER-ROW` / `FEEDBACK-NOTE` (plus the matrix annex class `RECEIPT-SKIP-CONFIRM` for the structural rows). Every governing claim rides the seven-field chain: `claim` / `source` (`<entry>:<file>:<n>`) / `cert` (≤200 chars) / `prior` (named anchor) / `bound` / `gaps` / `chain_type` (SOURCE|CERT|PRIOR|BOUND). A chain-less skip step is illegal and must be registered as `GAP-[PRMFBUP3]-[n]`. Falsification and confirmation carry equal weight: a查无 (absence) is declared as data, never filled.

## 7. Canon-content errata registrations, wave-3 set (U3-13, U3-14, U3-26)

Register-only: the canonical faces are dispatcher-owned write-backs; this wave registers dated errata candidates and never rewrites the faces (do-not-rewrite-history law; append-only discipline).

1. SHARED dp15 jump string `2.713787980779406` vs trunc15 `...407` / HALF_UP15 `...408` (K22; the dp15 string is excluded under both print semantics).
2. `68=9+60` vs `69`; density `8/15` vs `106666/200000`; mu50 tie-row label dp33-45 vs dp33-46; v4 header 14-of-14 vs receipt 13/13.
3. Dual-tree "byte-equal" wording vs byte-distinct files; the citation-anchor law (pair path+md5; raw splitlines numbering; md5+timestamp at cite time); five-field header canon / label family / counting convention.
4. Record-hygiene counts transplant (K23 / zt124:3 family).
5. Codepoint-ledger count erratum (land14): changed lines 6 not 5 (fcast 3 + pack 2 + oj 1) - the docs-side carrier note (U3-26 half) and a new erratum subtype for the FB22 citation-shape clause.
6. U3-14 erratum: the eight-key ask wording persists across zt97/98/102/123 asks and zb92/96/98 templates while the in-repo canon defines nine fields strict; the package PRM/ mirror ships no spec copy. Cure: rubric clause (impl3-rubric) + mint clause registration (templates deferred, G-39).

## 8. Upstream application face (U3-5, U3-16, U3-22, U3-32; registration only)

All cure authorities in this section sit outside the fbup3 whitelist; the demands survive here with their evidence, and nothing is planned as an out-of-bounds write.

- **U3-5 - `mcp__rocqwash__prm_feedback` face registration**: 152 fresh governing rows re-register the absence under law-2 with the F-b file-form substitute; fb3-schema-audit claim-8 (live read 2026-12-29: no such face on the roster) and this seat's own live read (section 10 of the errata record: `capability_index mode=summary` renders 88 rows, zero `prm_*`) corroborate. Landing closes GAP unified-1 and the 24-row law-2 receipt family with it. Recursive-loop entry per the RSI five-ring duty.
- **U3-16 - kit/release packaging family**: mint-time MANIFEST completeness assertion (`_http_backoff.py` omitted for the fourth consecutive wave), pack-of-record pointer law, strict-key release lineage (GAP-B-1: package bytes absent from this workspace, healing unverified; owner pkg3-sync-verifier), exp_list standalone absence, spec-in-mirror; the write-backs are dispatcher authority (GAP-B-5).
- **U3-22 - dispatcher/platform/concurrency registrations** (ten families): shared-sink concurrent writers (K14, four first-hand clobbers), session MCP exposure + capability_index 30s-window overrun (O-17), three-instance concurrent coqchk rc=127 contention and the cap-kill on l41-class legs (wall=586s), skill-mirror resync + provisioning, dispatcher window items, ATG daodu canon absent, supply-milestone registrations, LEG05 zero-carrier, thermal protocol canon files absent on host, duplicate-dispatch concurrency guard.
- **U3-32 - exact-claim expressiveness registrations**: no arithmetic-composition entry form (cross-pin claims must be pre-computed outside the face); the three as-cast machine-false claims ride upstream as falsify-seat negative-control material.

## 9. Templates record FB30-FB60 (U3-17; mint deferred = GAP G-39)

Wave-minting and campaign-process clause set distilled from the fbup3 corpus (the FB11-FB29 record of U2-34 has no minted file; `templates/` is absent from the fbup3 whitelist, so the mint defers again). The clause set is carried here, paste-ready, for the next whitelisted wave; every cluster feeding it is referenced once in the ledger (`CL4`, `K26`, `K28`, `K41`, `O-19/20/21/22`).

| id | clause (one-line essence) |
|---|---|
| FB30 | workflow re-run/re-dispatch protocol: create-only territory refires, stale-pin prereg recast, seat-redeploy on occupied registry volumes |
| FB31 | LAW-carriage law: wf LAW constant declaration-only + live `@@UPWAVE@@` placeholder is a defect; the redline law must reach seats through the wf |
| FB32 | background-task detachment contract: a tracked `run_in_background` task is cancelled `session_closed` when the owning run closes (exit 137) |
| FB33 | pin/filing discipline: blind-seat prereg rewrite post-dates snapshot reads; cross-seat canon filing split |
| FB34 | blind prereg per-prediction three-segment shape + falsifiable conditions |
| FB35 | prereg-before-battery blind ordering canon named as seat-variable with a default |
| FB36 | compile-form pinning: relative name from wave-root cwd so .vo pins stay byte-comparable (`-Q` prefix clause) |
| FB37 | fresh-replay + wave-root MANIFEST verdict-seat clause |
| FB38 | prediction-shape clause for running-state snapshots |
| FB39 | pin-window + timepoint-scoping |
| FB40 | registration-window writer rules: hash8 convention + minimal-append alpha law + byte-level `python -I` only, never Edit-class tools |
| FB41 | suspended-set definition line per ask (de-suspension by receipt closure changes the census target) |
| FB42 | on-shore prepend line for ask-itemed pairs consumable by earlier waves |
| FB43 | byte-level line-ending claims cite `python -I`/`dd`, never sed-piped `od` (MSYS text-mode) |
| FB44 | zero-content-write vs metadata-refresh wording in pack rationale |
| FB45 | pack md5 stamped into pack.md for seat-independent blind-chain entry pins |
| FB46 | work-order line counts by `wc -l`, never hand counts |
| FB47 | MANIFEST re-grep rule after any cast-file edit |
| FB48 | route-choice rationale recorded in campaign route.md |
| FB49 | snapshot-validity window for usage_audit scans cited at fixed byte windows |
| FB50 | mustred receipt anchors cite the .err line or say ".v line N" explicitly |
| FB51 | count-narrative self-check for judge passes (five-variance family) |
| FB52 | sibling-feedback-jsonl rows in the blind-seat zero-read list |
| FB53 | registration-verify asks state the current tail registration id as verify-target |
| FB54 | serial landing+registration handoff note |
| FB55 | create-only re-dispatch/run-archive clauses |
| FB56 | work-order claims machine-verified at mint |
| FB57 | statement-face basenames valid as Rocq identifiers |
| FB58 | dispatch work orders findable from the campaign root |
| FB59 | seatAsk nine-field wording (CL4) |
| FB60 | gen_manifest gate-file naming (CL4) |

## 10. Feedback-note records (U3-20, U3-10, U3-21, U3-30; U3-19 pointer)

- **U3-20 - positive baselines and working-loop confirmations (191 rows)**: step-zero gate receipts; typed-refusal teaching loops (zb62:13 dropped-Q, zb62:14 chain_graph contract enforcement); benign procedural receipts; sticky-loop idempotency receipts; blind-adjudication loop confirmations (pack→fcast→oj→gt-backfill order held); fresh-replay verification forms; designed-red disciplines; prm_pack fail-loud red-path receipts; usage_audit UNKNOWN-FACE-with-single-RED rows; four-proof replay matrices; light-closure engineering decisions; language-gate self-catches; the K25 first-fire exoneration note. Counted record; the matrix carries all 191 under `ledger_item=U3-20`.
- **U3-10 - landed-cure re-hit record**: twelve face families' wave-3 sightings are re-hits of cures verifiably present at clone tip 3535ebe (post_deltas strict validation; statement_probes out redirect `tools/mcp_server.py:4527-4531`; numeric_probe ledger_out `:4447-4454`; typed-UNPARSED pre-validation; exp readback `:848`; norm_lint MCP selftest `:2963`; statement_probes census rows; big-literal typed guard `numeric_probe.py:105-118`; ne/!= spellings `:125-133`; gt/ge spellings; gcd-eq/non-integer kinds). Re-implementing them would diff nothing; live-surface closure rides standing-home alignment.
- **U3-21 - in-corpus duplicate-slot record (44 rows)**; **U3-30 - consumed-anchor record (1105 rows)**: both are counted records (section 3); the matrix carries every row individually with its anchor.
- **U3-19 - calibration ledger pointer**: the 96-row wave-3 positive calibration set is P4-executed (`docs/prm-calibration-ledger.jsonl` appends, `domain=PRM-FBUP3-20261229`, `actor=oj3-prm-judge`); governed row list = matrix `ledger_item=U3-19`; **PENDING until P4 runs** - no append is pre-cast by this seat, and the clone ledger base is untouched by docs work.

## 11. GAP volume references and landing coordinates

**GAP registry of record** = `design/gaps.md` (assembler-unified, ARB-10: no literal id rewritten anywhere): unified **1..7** = fb3-cluster-broken B-1..B-7; **8..35** = fb3-cluster-ops O-1..O-28; **36..38** = batch-seat references (fb3-b02 GAP-1, fb3-b10 GAP-1/GAP-2); **G-39..G-42** = assembler-registered (templates/ mint carry-over; skills/ typed-final canon sentence; gen-4 extractor landing lane; card-index promotion flow ownership); inherited open gaps from prior waves keep their original literal ids (GAP-A2/A3/A4, GAP-[PRMFBUP]-[11]/[12]/[13], GAP-[ZT99]-[8] lineage). Disclosure: registers are quoted from the seat outputs; GAP-2 (B-2, the row_id map) is closed-by-artifact this run - the `ledger_item` column of `design/closure-matrix-source.json` - and the registry entry stays with its closure note (no silent drops).

**Out-of-whitelist deferrals** (`design/file-plan.json` `deferred_gap_writes`): templates/ mint, skills/ canon sentence, verify/ gate4 coverage, cw.sh case routes, RSI-SetCI mining template (declared candidate target, never written), whitepaper release-lane W2/W3 addendum lines (READ-ORDER-ONLY; registration only), platform prm_feedback face + census_rescan platform refresh.

**Landed this seat's round (impl3-docs, this ask)**:

| artifact | state | evidence |
|---|---|---|
| `clone/docs/prm-feedback-closure-matrix.jsonl` | mint-regenerated (three-wave face v3) | 3099 lines / 1,267,712 bytes / md5 `c9c8627c44f2a713542c5b875e36c14c`; byte-identical re-derivation from `design/closure-matrix-source.json` verified (`scripts/impl3-docs-matrix-mint.py --verify` rc 0); pre-write landed face md5 `ead9385a1c10c8788bcf31ad6583c48d` (1050 rows, the fbup2 landing byte-exact), five-field carry 0 mismatches |
| `clone/docs/PRM-fbup3-upgrade-volume-20261229.md` | mint-new (this volume) | statistics live-read; U3-13/U3-17/U3-20/U3-26 volume carriers included |
| `clone/docs/CAPABILITY-INDEX.md` + `.zh.md` | append-only dated errata blocks | ops-mismatch hit rows only (O-6/b10 census-family), wave-2 blocks byte-preserved; readings first-hand this session |
| `release-patch/CHANGELOG.append.md` + `VERSIONING.append.md` + `RELEASE-NOTES.md` | mint-new (v1.9-fbup3 section) | wave-local patch fragments; the release package is zero-direct-write (P6 applies) |

**PENDING lanes at mint** (each named, none filled): impl3-faces face halves (U3-3/4/6/9/11/12/15/23/24/25/33 + U3-8 description set + U3-2/U3-18 rubric clause blocks with impl3-rubric); U3-29's spec-canon copy mint (`docs/PRM-FEEDBACK-spec-v1.1-fbup3`) and W-6's census_rescan `--merge` + `--tool` census-scope pointer (impl3-docs duty, not enumerated in this seat's four-task ask - IN-FLIGHT, registered here); U3-19 P4 calibration appends; U3-16/U3-22 platform/dispatcher registrations; U3-28's one-read ceiling verification duty (owned at landing by impl3-docs/faces).

**Self-certification slot pointer**: the P4 PRM five-point chain (prm_pack → blind prereg → independent judge → prm_score + prm_route → prm_ledger append) fills the single canonical slot block in `release-patch/CHANGELOG.append.md` (`prmfb-selfcert-slots/1`); this volume carries no slot copy (single-canonical-carrier rule, the FB2 double-carrier lesson in practice). Slots left empty mean the chain leg did not run - never a fabricated value.

**Errata-block live readings behind this volume** (all first-hand this session, 2026-12-29): `mcp__rocqwash__capability_index` `mode=summary` renders **88 rows with zero `prm_*` rows** and no `statement_probes`/`rocq_build` rows, while this session's own deferred roster exposes `prm_pack`/`prm_ledger`/`prm_route`/`prm_score`/`statement_probes`/`rocq_build` (census absence is never server absence); the clone census (`docs/census-tools.json`) reads 106 file rows generated 2026-12-24T04:26:38Z carrying all nine PRM-family tool files, with `git_head_recorded` frozen at `01290de4...`; the clone HEAD reads `3535ebed...`. Full blocks: `CAPABILITY-INDEX.md` / `.zh.md`, dated 2026-12-29, wave PRM-FBUP3-20261229.

== PRM-FBUP3-20261229 upgrade volume minted 2026-12-29 · impl3-docs · zero compile · zero network · append-only errata · LF ==
