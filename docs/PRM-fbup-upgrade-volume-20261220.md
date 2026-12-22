# PRM-FBUP-20261220 Upgrade Volume

> **Schema**: `prmfb-upgrade-volume/1` · **Wave**: PRM-FBUP-20261220 (PRM feedback upgrade wave) · **Date**: 2026-12-20 · **Seat**: impl-docs-repo (P3, docs implementation)
> **Lineage**: wave clone `D:/ComplexAnalysis/attn/_prm-upgrade-20261220/clone`, branch `feat/prm-fbup-20261220`, base `1f0f1793aeeb30f4d5c5e42874b108c474b98db1` (the v3 true-lineage re-bind; the earlier same-day round landed on the v2 wrong base `efe9e38` and was superseded by the re-bind — every reading in this volume is re-derived on the v3 tree).
> **Standards**: zero compile (no coqc/rocq/coqchk/ocaml); zero network; `python -I` full-path only; statistics live-read from the data faces at mint time, never transcribed from prose; append-only errata discipline; paths-not-contents — this volume cites the governing faces (`design/upgrade-ledger.json`, `design/gaps.md`, `mined/AGGREGATE.json`) and carries only what the wave design routes through it (upstream registrations, template-clause record, whitepaper registration drafts, wave-process entries, feedback-note records).
> **Governing faces**: `D:/ComplexAnalysis/attn/_prm-upgrade-20261220/design/upgrade-ledger.json` (`prmfb-upgrade-ledger/1`, 27 items UPG-1..UPG-27, fb-assembler v3 re-entry regeneration) · `design/gaps.md` (`GAP-[PRMFBUP]-[1..15]`) · `mined/AGGREGATE.json` (`prmfb-aggregate/2`) · `mined/dispositions/` (15 files).

## 1. Data-face statistics (live-read from `mined/AGGREGATE.json`)

All figures in this section were read from `mined/AGGREGATE.json` (`prmfb-aggregate/2`) during this mint; the file is the single source and this section only indexes it.

- **Total feedback rows**: 288 (aggregate `total_rows` = 288, equal to the fresh re-parse of the 11 per-package files elementwise).
- **Per-package counts** (top-level members / nested members / rows):

| Package | Return zip (read-only original under `D:/工作流包/`) | Members (top) | Nested members | Rows | Skipped nested rows |
|---|---|---|---|---|---|
| zb63 | 曾栢源回传包-ZB63-N6值面腿-v2-20261217.zip | 1 | 0 | 11 | 0 |
| zt105 | zt105-v5cast-coq-20261220-return-20261219-v2.zip | 1 | 0 | 8 | 0 |
| zt106 | zt106-chk7-canon-20261220-return-20261219-v2.zip | 1 | 0 | 1 | 0 |
| zt107 | zt107-mu50-extend-20261220-return-20261219-v2.zip | 1 | 0 | 7 | 0 |
| zt108 | zt108-strictchain-full-20261220-return-20261219-v2.zip | 11 | 92 | 98 | 0 |
| zt109 | zt109-bank4-monitor-20261220-return-20261219-v2.zip | 14 | 104 | 109 | 0 |
| zt110 | zt110-energy-verdict-20261220-return-20261219-v2.zip | 1 | 0 | 9 | 0 |
| zt111 | zt111-setci-audit-20261220-return-20261219-v2.zip | 1 | 0 | 7 | 0 |
| zt112 | zt112-mobius-attack2-20261220-return-20261219-v2.zip | 1 | 0 | 3 | 0 |
| zt113 | zt113-gsumv5-canon-20261220-return-20261219-v2.zip | 1 | 0 | 2 | 0 |
| zt114 | zt114-errata-batch2-20261220-return-20261219-v2.zip | 5 | 19 | 33 | 1 |

- **Origin split**: top-level 73 / nested 215.
- **Typed skip (non-silent)**: 1 skipped nested row — zt114, member `work/zt114/_extract_zt99/work/zt99/prm-feedback-zt99.jsonl`, line 1, missing keys `call_point`/`kind`/`what`; recorded in the aggregate (`skipped_nested_rows`), never dropped silently.
- **Kind census** (14 kinds): doc-gap 131 · worked 75 · broken 19 · missing-feature 15 · feature-request 14 · behavior-gap 12 · face-coverage-gap 5 · process-defect 5 · process-gap 4 · suggestion 2 · feature 2 · dedup 2 · note 1 · blocked 1.
- **call_point census**: 62 distinct `call_point` values after the fb-schema-audit normalization map; highest-frequency faces: numeric_probe 60 · prm_pack 21 · statement_probes 17 · rocq_build 12 · i18n_verify 10 · capability_index 7 (full map in the aggregate `call_face_counts`).
- **Duplicate census** (fb-schema-audit `duplicate_map`): 58 duplicate fingerprint groups / 155 duplicate row occurrences across the corpus — the raw lines are carried verbatim in the merged corpus; de-duplication happens at the disposition layer (§2), never by dropping lines.
- **Merged corpus**: clone `docs/prm-feedback-fbup-20261220.jsonl` — 288 raw lines verbatim ordered by the `src` field (plain codepoint order, unique 288/288) plus one typed tail-note record (`prmfb-feedback-merged/1`) carrying the merge and disposition coordinates; byte-identical re-derivation verified this run.

## 2. Dedup accounting

- **Canon anchors** (SHARED-COMMON §3; the three originals every dedup verdict had to name): `D:/PRM-发行包/docs/PRM-v1.4-升级执行卷-20261212.md` (T1-T13 ticket states) · `D:/PRM-发行包/docs/ITERATION-LOG-zt21-C1C9.md` (C1-C9 one-line table) · clone `rubric/PRM-rubric-R-PRM-1.4-r1-草案-20261213.md` (r1 draft clauses). A row fully covered by a CLOSED/已含 anchor is `dedup-to-existing`; partially covered is `partial` with the residual named; otherwise `new`.
- **Arbitration rule for dedup status**: ledger rule ARB-4 — the most informative value across seats wins (dedup-to-existing > partial > new), and every residual increment named by any seat is carried into the winning item's spec or rationale.
- **Item-level dedup distribution** (computed from the 27 ledger items this mint): new 9 · partial 16 · mixed 2 (mixed = an item whose rows split between dedup classes; UPG-24, UPG-27).
- **Row-level layer**: the fb-schema-audit duplicate census (58 groups / 155 occurrences) plus per-row `dedup_status` fields in the disposition files; the two `dedup`-kind rows in the corpus are themselves part of the census, not a separate pass.
- **Honest registration**: the rostered seat fb-dedup-v14 has no output file in `mined/dispositions/` this round (15 files enumerated: 11 package seats + 3 cluster seats + fb-schema-audit), and the earlier-run registry entry that carried this absence (GAP-19 of the superseded 20:16 registry) is not present in the v3 registry (`GAP-[PRMFBUP]-[1..15]`). The dedup layer above is real and complete (it ran through ARB-4 + cluster verdicts + the schema-audit census), but the seat-absence registration duty is re-minted here as **GAP-[PRMFBUP]-[17]** (§9); no dedup value in this volume is invented.

## 3. Disposition master table (references `design/upgrade-ledger.json`)

The ledger is the authority for titles, specs, seven-field chains, source rows, dedup statuses, conflict arbitrations, and cluster coverage; this table is the wave's one-glance index into it. Distribution (computed this mint): FACE-FIX 14 · DOC-FIX 3 · RUBRIC-AMEND 3 · UPSTREAM-REQUEST 2 · LEDGER-ROW 2 · FEEDBACK-NOTE 2 · TEMPLATE-ITEM 1 = **27 items**; 128 governing source rows cited across items (capped at 15 per item by design; over-cap rows are named in the item specs so none is lost).

| Item | Disposition | Landing face | Dedup | Governing rows | One-line subject |
|---|---|---|---|---|---|
| UPG-1 | FACE-FIX | tools/mcp_server.py | partial | 5 | numeric_probe MCP arg_map gains --ledger-out |
| UPG-2 | FACE-FIX | tools/mcp_server.py | partial | 10 | statement_probes MCP arg_map gains caller-named --out |
| UPG-3 | FACE-FIX | tools/mcp_server.py + tools/exp_port.py | partial | 2 | experience-ledger readback over MCP |
| UPG-4 | FACE-FIX | tools/mcp_server.py | partial | 3 | mcp_server description increments (count-free wording + key contract) |
| UPG-5 | FACE-FIX | tools/capability_index.py | new | 2 | tool= filter extended to the TOOL_SPECS union |
| UPG-6 | FACE-FIX | tools/mcp_server.py | new | 1 | repo_sync_status MCP spec: one name one type |
| UPG-7 | FACE-FIX | tools/verify_prm_install.py | partial | 2 | reverse manifest leg (shipped MANIFEST vs disk census) |
| UPG-8 | FACE-FIX | tools/mcp_server.py + tools/axiom_guard.py | new | 1 | axiom_guard window-semantics note |
| UPG-9 | FACE-FIX | tools/numeric_probe.py | partial | 3 | ne operator + parsed-exponent echo + regression lock |
| UPG-10 | FACE-FIX | tools/mcp_server.py + tools/i18n_verify.py | partial | 3 | i18n_verify face-contract notes |
| UPG-11 | FACE-FIX | tools/numeric_probe.py | partial | 4 | band-casting FAIL-basis recast hint |
| UPG-12 | FACE-FIX | docs/census-tools.json | partial | 2 | census backfill run (GAP-1 closing step) |
| UPG-13 | DOC-FIX | docs/CAPABILITY-INDEX.md + .zh.md + docs/census.md + docs/PRM-v1.5-upgrade-package-20261214.md | new | 6 | census errata blocks (cross-table + absent-but-live rule) |
| UPG-14 | FACE-FIX | tools/mcp_server.py | new | 5 | statement_probes Coq-domain acceptance + routing pointer |
| UPG-15 | DOC-FIX | docs/PRM-fbup-upgrade-volume-20261220.md | partial | 15 | whitepaper semantic addendum (this volume §6) |
| UPG-16 | DOC-FIX | docs/PRM-fbup-upgrade-volume-20261220.md | new | 5 | wave-process entries UV set (this volume §7) + aggregate stats |
| UPG-17 | TEMPLATE-ITEM | templates/prm-fbup-clauses-20261220.md | partial | 15 | clause set FB1-FB10 + volume templates record (this volume §5) |
| UPG-18 | RUBRIC-AMEND | rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md | new | 1 | r2 clause: executed-comparison basis field is load-bearing |
| UPG-19 | RUBRIC-AMEND | rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md | partial | 1 | r2 clause: falsification-battery acceptance |
| UPG-20 | RUBRIC-AMEND | rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md | new | 3 | r2 clauses: pack-consumption consistency |
| UPG-21 | FACE-FIX | tools/prm_pack.py | partial | 1 | receipt self-describing pointer + cross-copy guard |
| UPG-22 | LEDGER-ROW | docs/prm-calibration-ledger.jsonl | partial | 7 | numeric_probe positive calibration set (7 rows) |
| UPG-23 | LEDGER-ROW | docs/prm-calibration-ledger.jsonl | partial | 9 | language/compile/pack positive set (9 rows) |
| UPG-24 | UPSTREAM-REQUEST | this volume §4 | mixed | 4 | service-side registrations (4 typed demands) |
| UPG-25 | UPSTREAM-REQUEST | this volume §4 | partial | 2 | return-package MANIFEST rebuild step (dispatcher authority) |
| UPG-26 | FEEDBACK-NOTE | this volume §8 | new | 1 | capability_index summary-window demand: cured, live-verified |
| UPG-27 | FEEDBACK-NOTE | this volume §8 | mixed | 15 | positive baselines kept as notes |

Landing-status notes (honest, fail-loud, at mint time the wave tree carries only this seat's files):

- The FACE-FIX items (tools/), the RUBRIC-AMEND file, the census backfill, the LEDGER-ROW appends, and the `templates/` clause file are their own lanes' deliverables (impl-faces, impl-rubric, P4); their acceptance criteria live in the ledger items and are not re-stated here.
- UPG-13 is a four-face item; this round's ask enumerated the `docs/CAPABILITY-INDEX.md`/`.zh.md` errata blocks only (ops mismatch-table hit lines, §3 of the seat tasking). The `docs/census.md` cross-table refresh and the `docs/PRM-v1.5-upgrade-package-20261214.md` V-cluster erratum did not run in this round — registered as **GAP-[PRMFBUP]-[16]** (§9), not silently dropped.
- T1-R5 (capability_index `tool=` census-only scope vs its own union claim) is routed to UPG-5's FACE-FIX cure (option A); the option-B wording erratum on CAPABILITY-INDEX stays reserved and is not cast in this round's blocks.

## 4. Upstream application face (UPG-24, UPG-25 — service-side authority, registration only)

Typed seven-field chains, carried from the ledger items verbatim. No clone file changes; these are demands on authorities outside this wave's reach.

### UPG-24 — service-side registrations (four demands)

- **claim**: four demands have no in-repo authority: theorem re-casting, server-process env grants, host background-task lifecycle, and a missing workorder carrier volume.
- **source**: `zt108/nested/zt102#1:6`, `zt111:2`, `zt109:5`, `zt114:13`
- **cert**: the four registrations below, each with its own row evidence; zt102:6 UPSTREAM-REQUEST in both seats (agree); zt111:2's DOC half (documenting the gate) rides UPG-17's env-handover clause; zt114:13 UPSTREAM-REQUEST matches broken CL-19's disposition.
- **prior**: GAP-[ZT102]-[2] (named in zt102:6 evidence); no anchor covers the env grant or the detachment semantics; WORKORDER-20261219.md section 1 is LEG05's sole prior.
- **bound**: registrations only; no clone file change; typed format per SHARED §4.
- **gaps**: GAP-[PRMFBUP]-[13] (harness window widening, T2-R6 residual) joins this registration set.
- **chain_type**: SOURCE+CERT+PRIOR+BOUND

The four registrations:

1. **Corrected-direction theorem re-cast** (zt102:6 / broken CL-12, HIGH risk, registration-only per CL-12): three as-cast theorem claims are machine-false and abort module compilation at Qed independent of review quality; the corrected-direction faces must be re-cast upstream with a desktop ticket.
2. **pushci_status env grant** (zt111:2 / GAP-4): pushci_status default-deny reads the gate env `ROCWASH_MCP_ALLOW_NET` from the server process env, which the seat side cannot set — grant mechanics are service territory; the seat-facing env-handover clause is UPG-17 (FB set).
3. **Host background-task detachment** (zt109:5 / GAP-5): harness-tracked background tasks are cancelled `reason=session_closed` when the owning run closes (fire driver killed 59 ms after `submit_result`, exitCode 137) — host detachment semantics documentation is service territory; the seat-facing contract clause rides UPG-17.
4. **LEG05 carrier volume** (zt114:13 / broken CL-19): LEG05 (half-open window) named in WORKORDER section 1 has zero carrier on this machine — the dispatcher supplies the carrier volume when the four-return adjudication volume lands.

### UPG-25 — return-package build step (dispatcher authority)

- **claim**: two independent packages shipped with the same manifest omission class; the build step, not the verifier, is where the omission originates.
- **source**: `ops:T2-R1`, `broken:CL-16`
- **cert**: shipped MANIFEST.txt omits PRM/faces/_http_backoff.py in zt107 and zt110 (29 rows, zero _http_backoff hits, zip literal reads) while the file exists on disk and is imported at runtime.
- **prior**: C8/T4 (ITERATION-LOG:20, __pycache__ sweep half FIXED-v1.2) — the manifest-completeness half is new.
- **bound**: registration only; no clone change; UPG-7 (verify_prm_install reverse leg) is the in-repo detection half; the zt107/zt110 package builds themselves are out of this wave's reach.
- **gaps**: none beyond the registration; cluster-row sources (T2-R1/CL-16) are legitimate row ids from the outputs; the package rows zt107:1/zt110:2 are governed by UPG-7 with the split recorded in both rationales — no row double-counted.
- **chain_type**: SOURCE+CERT+PRIOR+BOUND

Registration: the return-package build step regenerates MANIFEST.txt from a disk census (or adds the missing row) before zip assembly, so runtime-imported files cannot drop out silently.

## 5. Templates record (UPG-17)

Landing coordinate: clone `templates/prm-fbup-clauses-20261220.md` (paste-ready clause texts; minting is the UPG-17 lane's deliverable — at this volume's mint time the file is not yet on the wave tree, and this record mirrors the clause set from the governing ledger item so the volume stands alone). Ten paste-ready clauses:

| Clause | Subject | Row families |
|---|---|---|
| FB1 | feedback-row schema — canon nine fields (`call_point, rubric_ver, kind, what, evidence, suggestion, seat, actor, batch`; emission schema `prmfb-feedback-row/1`; kind vocabulary per the normalization map) | zt94:6 family, zt102:4 family, zt97:14 family, zt110:5 |
| FB2 | pack-of-record pin — `work/<wave>/_fc_<wave>_pack.json` is the caster spec input; the pinned pack of record is the v1.4-face-green copy; never two same-named copies | zb63:3, zt95:1 family, zt97:12 family, zt108:3, zt98:5 family, zt99:2 |
| FB3 | seat incarnation slots — a re-invoked seat writes findings to `<seat>-r<N>.md`, never its r1 slot | zt97:18 family, GAP-9, CL-18 |
| FB4 | seat-redeploy protocol | zt97:17 family |
| FB5 | gap-ledger citation anchors use stable anchors, not renderer line numbers | zt97:16 family |
| FB6 | workorder compile-authority wording defers to SHARED's compile-authorized domain | zt97:9 family |
| FB7 | statement-face filename minting — Rocq-identifier-safe basenames | zt102:5 family, CL-11 |
| FB8 | PA census contract — count line-start `Print Assumptions` occurrences only, or strip comments first | zt110:9, CL-17 |
| FB9 | module-pin declaration — declare Qabs-absence and module-pin resolution in the face header | zt102:7 family |
| FB10 | value-face battery convention — band-robust distinctness at interface depth | zb63:8 |

Arbitration notes carried by the item: zt98:5 DOC/TEMPLATE/TEMPLATE → TEMPLATE (majority + CL-10 process-first cure); zt110:5 UPSTREAM-REQUEST → TEMPLATE-ITEM (dispatch text is mintable). Dispatcher-side halves of GAP-4/GAP-5 stay in UPG-24; FB1's packaging-sweep enforcement point (zb63:3 suggestion) names the dispatcher as its owner.

## 6. Whitepaper semantic addendum — registration drafts W1a-W1d (UPG-15)

Carrier status: the release whitepaper (`D:/PRM-发行包/白皮书-PRM调用与理解-20261212.md`) is read-order-only for this wave; these registration drafts ride this volume and are the release-side edit inputs. Prior anchors: C4 (chain_graph forms DOCUMENTED-v1.2), C5 (operators documented v1.2); dedup-to-existing recurrences carry their 2026-12-20 recurrence notes.

### W1a — operators addendum (band semantics)

1. **`=` semantics**: for kind rational-bound, op `=` on declared-precision decimal entries executes band-coincidence equality — the two bands must coincide; identical same-digit decimals compare FALSE (zt110:8 F5/F6 deterministic across two claim files; the zt104 cl07 control row FAIL while the Fraction side-check proves the reported band endpoints exact and the point inside the closed band). Point semantics require p/q on both sides. The entry-grammar band form (+/- 10^-d/2) is already canon; what is missing is the `=` reading of two banded entries.
2. **Strict ops vs bands**: strict comparisons against a decimal entry compare the whole band, so a coarser decimal band can swallow the gap and turn a true strict inequality red (zt105:3 13dp left vs 12dp band_lo, same rational number, still red; zt110:1 band_lo rows; zt111:5 rb1/rb2 false reds cured by p/q v2).
3. **Containment closedness**: interval-containment executes closed semantics (`lo <= x <= hi`); strictness comes only from band construction — an endpoint-attached x reads PASS under a "strictly inside" claim (zt114:8, first live-proven zt98 ab-4 family; zt97:15 item 1). FAIL/UNPARSED fail-loud behavior is unchanged (it correctly caught the casting seat's own conflation).
4. **Op accepted domain**: op is comparison-only (`<, <=, =, >, >=, lt, le, eq, gt, ge, ==`); arithmetic is never evaluated — `+/-` claims land UNPARSED with a typed basis naming the table (zt98 family, 5 copies).
5. **Claim-object contract + path base**: rational-bound requires `op` (not `cmp`); interval-containment requires an interval object with exactly keys `x/lo/hi` (zt97:3 family, four shipped copies); `--claim`/`--out` paths resolve against the server cwd, so package-rooted seats pass absolute paths (zt114:12).
6. **Casting guidance**: exact-equality claims should be cast as text-distinct bound pairs (`x < N+1` and `x >= N`, or `N-1 < x <= N` for ceil pins); a single-value equality row with byte-identical sides carries zero information about the derivation (zt105:8, C12 tautology precedent).

### W1b — ledger forms + statement_probes output root

1. **Transcription contract**: chain_graph ledger forms are already documented (C4 DOCUMENTED-v1.2: the `rocqwash-probe-ledger/1` records shell with rc/verdict/missing/red, or a bare name-to-record dict); zt99#1:5 is dedup-to-existing with a 2026-12-20 recurrence note. The missing semantic piece is the transcription contract from a `rocqwash-numeric-probe/1` report to the records shell (zt113:2: the face-to-face artifact bridge is unpinned; the first chain_graph call fails loud `check=record-object` as designed; the seat minted a 1:1 transcription shell to proceed) — pin the transcription rule, not just the two shapes.
2. **Caller-named output root**: statement_probes batch output is not caller-addressable on the MCP face — batches land in the shared repo-root `vacgen_batch_out` under positional `stmt_NNN` keys; documented consequences: cross-seat overwrite (zt97:13 family: a second pass carried an s06 Lean theorem in stmt_001 while the seat's five first-pass Coq casts were gone), write-domain breach (zt112:3; zt99:4/zt99:7 registered the face non-applicable rather than breach the seat write domain), shared-slot contention across concurrent waves. The additive exposure is UPG-2; the default-root policy call stays GAP-[PRMFBUP]-[11].
3. **Coq ingestion ask** (zt108:5 x2, dated recurrence): single line combining the two standing asks — vacgen statement ingestion `lang=coq` mode (capital-Theorem colon form) plus a caller-named output root; until landed, Coq green verdicts keep riding compile + Print Assumptions + rocqchk.
4. **Lean-only scope note** (zt101#1:5 x2, self-declared dedup): fourth-seat live hit of the Lean-gate family (3/3 UNPARSED on eq/Bid-lemma/Bid-definition carriers) — no new ticket; carries the same --out ask plus the scope note so callers stop routing Coq green-verdict work through the face.

### W1c — Coq ingestion dispatch (aud-chain criteria template)

1. **Lean-gate family status**: ten-plus seats across seven waves (zt94 3/3, zt97 5/5, zt98 10/10, zt101 3/3, zt108 5/5, card precedent 19/19) confirm statement_probes (and the vacgen batch face) parse lowercase theorem/def only; Coq capital-Theorem colon forms land UNPARSED with honest per-row counts and rc0 batch completion. Semantic-face line: the face description states the Lean-only grammar and names the Coq green channel (verify_vo + Print Assumptions, both already MCP faces).
2. **Domain selection** (zt105:4/:7): the in-roster Coq-domain face vacgen_coq_generate parsed the same 4-Lemma Coq fixture 4/4 OK (L3 aggregate 5/6) while statement_probes went 4/4 UNPARSED on identical input — the aud-chain criteria-row template gains a per-domain dispatch line (Coq wave = vacgen_coq_generate in-roster primary + PRM-package statement_coq_gate helper; Lean wave = statement_probes) and the degradation-registration template notes the dual-domain mapping.
3. **Boundary**: zt98:2's register-consumption half belongs to the template cluster (carried in FB set / cluster T); this draft owns only the Coq half of the row.

### W1d — face-contract notes (i18n_verify / prm_pack / repo_sync_status)

1. **i18n_verify contract lines** (zt94:1 family x4, zt111:6, zt107:6): verify-target is file-only (a directory target answers typed rc9 while sibling faces accept the same tree form); rc1-with-empty-stdout is the findings-matrix exit (the matrix rides the caller-named --json file); the doc_lint leg's repo binding must be stated (zt107:6 caught 32 upstream drift rows riding a wave-facing receipt as if they were target findings; prior GAP-[ZT106]-[4]).
2. **prm_pack window semantics** (zb63:5): large-spec verification can exceed a 30 s harness call window; a first-call timeout is indistinguishable from a face fault without a retry (byte-identical retry went green, evidence_verified=28). The implementation choice (chunked verification, cached partials, or an elapsed-time hint) stays open as GAP-[PRMFBUP]-[15]; this draft carries the doc line only.
3. **repo_sync_status schema-vs-face alignment** (zb63:6): the MCP schema declared json as boolean while the face takes a path argument (one name one type; code fix = UPG-6, semantic-face registration = this line).

## 7. Wave-process entries — UV set (UPG-16)

Four volume entries governed by ledger item UPG-16 (its src_rows are exactly these four families), plus the aggregate-statistics duty (§1 of this volume is that section, per SHARED §9 PR-body inputs):

- **UV1 — minemap data-face integrity** (zb63:7, zt97:4 family, zt99:8 registration copy): minemap path rows name volumes and embeds absent from the host (aggregate-volume directories rc2 on ls; L5 names strict-chain-summary.md + jumpa-anchor-table-summary.md vs on-disk module-01..04 stubs; ZB84/ZB85 zero hits across 18062 walked dirs with pointer-face hits self-referential) — value legs ran on named substitutes with loud GAP rows. Entry: minemaps pin substitute-mirror md5s when primaries are absent; dispatchers attach the named receipts to return zips; future minemaps carry a per-module literal-density index. (GAP-[PRMFBUP]-[8] carries the family.)
- **UV2 — PA-inventory pinning at pack cast** (zt102:3 family): the WORKORDER declared "PA Closed ledger 12+7 theorems" while the compile-verified disk inventory is 13+7=20 theorems + 5 statement faces + 1 obligation face; `slot_claims.pa-ledger` was null at pack cast so the ledger seat reconciled declared counts against disk. Entry: pin the per-file theorem inventory into the wave template at pack cast (slot_claims filled, not null); carry the two restatement-defect classes (eqb double-count; floor31-cell conjunct inversion + mixed-scale conjunct) back to the minting waves as upstream tickets.
- **UV3 — DONE-flag consumption contract** (zt109:1): the P1-P6 criteria have no typed face or schema on either side; every consuming seat hand-casts a one-off audit script, and the interrupted canon-rebuild line sat unwatched and unresumed 62831 s. Entry: mint a typed done-flag consumption face (machine form of P1-P6 + receipt JSON) or minimally add a signal trap + resume lease to the fire script and a slow-lane watcher; register the P1-P6 schema. Prior GAP-[zt101]-[s02-2]/[s02-4] re-hit unchanged.
- **UV4 — rebuilt-artifact fingerprint format pin** (zt109:4): CertSnap643.v line 70 pins the chain-md5 value but not the byte format; 86 candidate formats (separator x order x name form x EOL x digest encoding) all miss, so the single tree-fingerprint recheck anchor is not re-derivable (honest RED r2_chain_md5_recomputed). Entry: rebuilt-artifact fingerprints pin the format (separator, field order, name form, EOL) with a one-line worked example, the way CalSnap468.v lines 16-17 pin a format family.

Routing map for the remaining U-cluster rows (no content loss — each lands in its governed item): module-pin pre-resolution (zt102:7 family) → UPG-17 FB9; background-task detachment seat-facing contract (zt109:5) → UPG-17 FB4/GAP-5, service half → UPG-24; `rocqchk -o` print-ordering symptom row (zt108:2, kind=suggestion) → UPG-15 W1b.

## 8. Feedback-note records (UPG-26, UPG-27)

- **UPG-26 — capability_index summary-window demand: cured** (zb63:4, summary half): the face schema carries `mode=summary` and the ops seat live-fired it rc0 with the 88-line census render inside the harness window (first-hand, not inherited). Per SHARED §4 this note records the honest non-adoption of further change for this half with its anchor; the `tool=` half stays open and is carried by UPG-5. Arbitration: zb63:4 FACE-FIX (fb-zb63) vs FEEDBACK-NOTE (ops T1-R1) → FEEDBACK-NOTE governs the summary half (ARB-1, live cure verification); the row's demand is not lost (UPG-5 keeps the tool= half).
- **UPG-27 — positive baselines kept as notes**: the ledger item title reads "18 rows, cap-15 list + 3 noted"; its spec enumerates the 15-row governing list plus over-cap rows (zt107:2, zt111:4, zt114:9, zt114:10, zt114:11 named in the spec text). The title figure and the spec enumeration disagree on the over-cap count (3 vs 5 named); the ledger item is the authority, the divergence is registered here as observed at mirror time, and no reconciled count is invented. Substance: positive baselines and working-loop confirmations (prm_pack wave-root spec green, typed-refusal catches of hand-typed typos, anchor-value batteries, ledger merges, sticky-loop confirmations) whose assertions go no further than their cited events; the ones with cross-seat audit value were promoted to UPG-22/UPG-23 instead.

## 9. GAP volume references

- **Registry**: `design/gaps.md` (assembler-unified, v3 re-entry regeneration) — `GAP-[PRMFBUP]-[1..9]` carried verbatim from fb-cluster-ops T3 (the wave's canonical action-order feedstock, each routed: 1→UPG-12/13, 2→UPG-3, 3→UPG-2/1, 4→UPG-24/17, 5→UPG-24/17, 6→UPG-10, 7→UPG-10, 8→UPG-16, 9→UPG-17) and `GAP-[PRMFBUP]-[10..15]` registered by the assembler during arbitration and planning. This volume does not duplicate the registry; it cites it.
- **Volume-minted GAP-[PRMFBUP]-[16] — UPG-13 split-landing registration**: the docs seat's round-ask enumerates the `docs/CAPABILITY-INDEX.md`/`.zh.md` errata blocks only (ops mismatch-table hit lines T1-R2/T1-R3; T1-R1/T1-R4 are no-errata FEEDBACK-NOTE verdicts; T1-R5 rides UPG-5). UPG-13's remaining two halves — the `docs/census.md` cross-table refresh and the `docs/PRM-v1.5-upgrade-package-20261214.md` V-cluster erratum — did not run in this round. Explicit-open: carrier and timing owed by the wave's docs lane; the ledger item acceptance stays the authority.
- **Volume-minted GAP-[PRMFBUP]-[17] — fb-dedup-v14 seat output absent; registry fold-in owed**: `mined/dispositions/` enumerates 15 files, none from the rostered fb-dedup-v14 seat; the earlier-run registry carried this absence (its GAP-19) and the v3 registry (`1..15`) no longer does. The operative dedup layer is real (ARB-4 + cluster verdicts + fb-schema-audit 58 groups/155 occurrences — §2); what is owed is the registry's explicit registration of the seat-absence so the fold-in is not silent. Both volume-minted ids sit outside the assembler-owned 1..15 space; folding them into `design/gaps.md` is the next assembly round's duty.

## 10. Landing coordinates and self-certification slot pointer

- **This volume** (mint-new): clone `docs/PRM-fbup-upgrade-volume-20261220.md`.
- **Merged corpus** (task 3, mechanical): clone `docs/prm-feedback-fbup-20261220.jsonl` — 288 raw lines + 1 typed tail-note; byte-identical re-derivation verified (`scripts/impl-docs-repo-merge-v3.py --verify`).
- **Errata blocks** (task 2, append-only, dated): clone `docs/CAPABILITY-INDEX.md` + `docs/CAPABILITY-INDEX.zh.md` — ops-cluster mismatch-table hit lines only (T1-R2 census-absent-but-live distinction; T1-R3 cross-table census-scope row 70→88); original rows byte-preserved; marker-idempotent (`scripts/impl-docs-repo-errata-v3.py`).
- **Release-patch fragments** (task 4, append-only, application owned by the release-sync seat P6): `D:/ComplexAnalysis/attn/_prm-upgrade-20261220/release-patch/CHANGELOG.append.md` + `VERSIONING.append.md` (v1.7-fbup section); this seat writes nothing inside `D:/PRM-发行包/`.
- **Self-certification id slots**: the single canonical block is the `prmfb-selfcert-slots/1` JSON in `release-patch/CHANGELOG.append.md` (v1.7-fbup section) — six typed empty slots for the P4 five-point chain (prm_pack → blind prereg → independent judge → prm_score + prm_route → prm_ledger append, domain=PRM-FBUP-20261220, actor=oj-prm); `VERSIONING.append.md` references it by pointer only (no dual carriage). A slot left empty means that chain leg did not run; no id is ever pre-fabricated.
- **Calibration ledger duty** (P4): UPG-22 (7 rows) + UPG-23 (9 rows) land as eight-field records appended through the MCP prm_ledger face into clone `docs/prm-calibration-ledger.jsonl` (256-row base at mint time, read this run; the release-side snapshot `D:/PRM-发行包/data/prm-calibration-ledger.jsonl` reads 239 rows at mint time and stays untouched by this seat).

—— PRM-fbup-upgrade-volume-20261220 minted 2026-12-20 by impl-docs-repo · v3 true-lineage re-entry · LF ——
