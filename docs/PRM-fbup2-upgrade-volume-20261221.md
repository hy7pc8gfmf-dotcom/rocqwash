# PRM-FBUP2-20261221 Upgrade Volume

> **Schema**: `prmfb-upgrade-volume/1` · **Wave**: PRM-FBUP2-20261221 (second PRM feedback upgrade wave) · **Date**: 2026-12-21 · **Seat**: impl2-docs (P3, docs implementation)
> **Lineage**: wave clone `D:/ComplexAnalysis/attn/_prm-fbup2-20261221/clone`, branch `feat/prm-fbup2-20261221`, HEAD `3f9990ba64af48551820c6b1abc344c0370744a2` (main tip + #250, the wave-1 landing PR; the bypass-bridge fetch and the tree assertion passed per wave ops, SHARED section 6). The wave-1 lineage record (`D:/ComplexAnalysis/attn/_prm-upgrade-20261220/`, branch `feat/prm-fbup-20261220`, base `1f0f179`) is the prior generation this wave consumes.
> **Standards**: zero compile (no coqc/rocq/coqchk/ocaml anywhere); zero network (gh api read-only exempt, none used); `python -I` full path only (`C:/Program Files/Python313/python.exe`), integer arithmetic only, zero floats; statistics live-read from the data faces at mint time, never transcribed from prose; append-only errata discipline; paths-not-contents (this volume cites the governing faces and carries only what the wave design routes through it); constructive red-line: no axioms, no admissions, no skips, every routed item lands an artifact or an explicit registration.
> **Governing faces**: `design/upgrade-ledger2.json` (`prmfb-upgrade-ledger/2`, 39 items U2-1..U2-39, fb2-assembler) · `design/gaps.md` (assembler-unified GAP registry) · `design/file-plan.json` (`prmfb-file-plan/1`) · `design/closure-matrix-source.json` (`prmfb-closure/1`, 1050 rows) · `mined/AGGREGATE.json` (`prmfb-aggregate/3`) · `mined/BATCHES.json` (`prmfb-batches/1`) · `mined/dispositions/` (20 files: 16 batch seats, 3 cluster seats, fb2-schema-audit) · `SHARED-COMMON-prmfb2-20261221.md`.

## 1. Data-face statistics (live-read from `mined/AGGREGATE.json`)

All figures in this section were read from `mined/AGGREGATE.json` (`prmfb-aggregate/3`) and `mined/BATCHES.json` (`prmfb-batches/1`) during this mint; those files are the single sources and this section only indexes them.

- **Total feedback rows**: 762 from the 31 return zips at the D-drive root (aggregate `total_rows` = 762; schema variants: legacy 747 / canon 15, the canon form starting at the zt115 generation).
- **Origin split**: top-level 431 / nested 14 / wave1-dup 317 (aggregate row accounting; the wave1-dup class is marked by the extract mechanical step against the wave-1 hash reference `clone docs/prm-feedback-fbup-20261220.jsonl`).
- **Duplicate census**: 115 duplicate fingerprint triples / 265 duplicate row occurrences across the corpus (`duplicate_triples` / `duplicate_row_occurrences`); the raw lines are carried verbatim in the merged per-package corpora and de-duplication happens at the disposition layer (section 3), never by dropping lines.
- **Wave-1 duplicate rows**: 317, hash-matched 317/317 to the wave-1 landed lines (closure-matrix checks, zero unmatched).
- **Typed skip (non-silent)**: 2 skipped nested rows, both in zt123, member `work/zt123/extract/zt99/work/zt99/prm-feedback-zt99.jsonl` and its `scripts/s05-cross-lane_extract/` twin, line 1 each, `no-schema-match`; recorded in the aggregate `skipped_nested_rows`, never dropped silently.
- **Evidence-missing rows**: 1 (aggregate `evidence_missing_rows`).
- **Kind census**: 41 distinct kinds, sum 762; the largest: doc-gap 335, worked 215, broken 44, missing-feature 42, feature-request 23, behavior-gap 18, friction 10, then dedup 3, packaging-gap 3, limitation 3, feature 2, canonical-stale-value 2, wording-digit 2, not_applicable 2, good 2, and 24 further kinds at 1-5 rows each (full map in the aggregate `kind_counts`).
- **call_point census**: 149 distinct raw values, sum 762 (`call_face_counts`); the highest-frequency named faces: numeric_probe 127, prm_pack 40, statement_probes 27, mcp-install 25, rocq_build 18, mcp__rocqwash__numeric_probe 17 (a literal-prefixed double count of the same face), capability_index 16, i18n_verify 13, chain_graph 10; the `other` bucket carries 128. Full map in the aggregate.
- **Per-batch row census** (`mined/BATCHES.json`, b00..b15, each batch 2 packages except b15 with 1):

| Batch | Packages | Rows | wave1-dup |
|---|---|---|---|
| b00 | zt115, zt116 | 12 | 0 |
| b01 | zt117, zt118 | 9 | 0 |
| b02 | zt119, zt120 | 175 | 147 |
| b03 | zt122, zt123 | 67 | 55 |
| b04 | zt124, ZB100 | 120 | 104 |
| b05 | ZB101, ZB50 | 16 | 0 |
| b06 | ZB52, ZB53 | 41 | 0 |
| b07 | ZB55, ZB56 | 33 | 0 |
| b08 | ZB57, ZB58 | 47 | 0 |
| b09 | ZB59, ZB60 | 39 | 0 |
| b10 | ZB61, ZB63 | 30 | 11 |
| b11 | ZB93, ZB94 | 34 | 0 |
| b12 | ZB95, ZB96 | 44 | 0 |
| b13 | ZB97, ZB97v2 | 56 | 0 |
| b14 | ZB98, ZB98v2 | 32 | 0 |
| b15 | ZB99 | 7 | 0 |

- Batch sums re-checked this mint: rows 762, wave1-dup 147+55+104+11 = 317; both equal the aggregate readings one-for-one.
- **First-wave anchor**: `clone docs/prm-feedback-fbup-20261220.jsonl` reads 289 lines this mint (288 raw wave-1 rows ordered by `src` plus one typed tail-note record); it is the governing landed ledger every wave1-dup and dedup-to-existing verdict points at.

## 2. Schema three-generation slot ledger (SHARED section 2; fb2-schema-audit governance)

The corpus carries three schema generations side by side. The slot-normalization dictionary below is carried verbatim from `SHARED-COMMON-prmfb2-20261221.md` section 2 (the fb2-schema-audit seat owns it); every row keeps its own keys, extra keys ride along in-row at the provenance position, and no row is dropped.

| Slot | legacy | canon v1.0 (zt115+) | zt116 form | ZB60 form | ZB61 form | ZB55 form |
|---|---|---|---|---|---|---|
| call_point | call_point | face | face | phase | face | face |
| kind | kind | category | kind | kind | category | class |
| what | what | verdict | symptom | detail | claim | problem |
| suggestion | suggestion | suggest | suggestion | suggestion | suggestion | suggestion |

- **Generation account**: generation 1 is the legacy form (747 rows, pre-canon); generation 2 is the canon v1.0 nine-key schema cast 2026-12-11 (`PRM-FEEDBACK` spec v1.0: the five verdict kinds worked/broken/doc-gap/missing-feature/feature-request and the nine-field strict row schema; in-repo canonical copy landed this round, section 7); generation 3 is this wave's own emission schema (the fb2-schema-audit lineage, `prmfb-feedback-row` successor). The generation-3 kind merge dictionary (`kind_norm_map`) landed in-corpus this wave and is consumed by the U2 items' kind naming (gap registry B-11, closed-by-run); the 41-kind raw census above is the pre-merge vocabulary, carried verbatim.
- **Row-id scheme**: source ids are the seats' own emission, top-level `<tag>:<n>` and nested `<tag>/nested/<src>#<k>:<n>`; wave-1 GAP-[PRMFBUP]-[10] registered the dual-scheme debt and this wave's ledger consumes the seats' ids verbatim (`upgrade-ledger2` `id_scheme_note`). The emission schema pins no gap-id minting rule; the three-way id-space collision of this wave is arbitrated in `design/gaps.md` and its standing cure is unified GAP 24 (an emission-schema id law).

## 3. Dedup accounting

- **Four anchor layers** (SHARED section 3), with this wave's readings:
  1. **Wave-1 consumed**: 317 rows marked `origin=wave1-dup` by the extract mechanical step, hash-matched 317/317 to the wave-1 landed lines (`clone docs/prm-feedback-fbup-20261220.jsonl`, zero unmatched); `dedup_status=dup-of-consumed`, anchor `PRM-FBUP-20261220`, governed by U2-37. Relabel attempts by a copying seat (zt124) do not govern: the original consumption governs, the relabels are seat-local labels only (ledger arbitration, wave1-dup row class).
  2. **In-corpus duplicates**: 115 triples / 265 occurrences (section 1). The two full-copy pairs ZB97/ZB97v2 and ZB98/ZB98v2 are same-batch and seat-self-judged `duplicate-of` with the first-arriving slot governing; the remaining cross-batch duplicates are adjudicated by the fb2-schema-audit `duplicate_map` fingerprints.
  3. **Wave-1 three originals**: `D:/PRM-发行包/docs/PRM-v1.4-升级执行卷-20261212.md` (T1-T13), `ITERATION-LOG-zt21-C1C9.md` (C1-C9), and the wave-1 `design/upgrade-ledger.json` UPG-n items; `dedup-to-existing` and `partial` verdicts name these anchors.
  4. **True-tree state**: the wave-1 landed cures ride the clone through #250 (rubric 1.4-r2, the wave-1 upgrade volume, the wave-1 CAPABILITY-INDEX errata block at lines 1117-1125, byte-preserved); the clone's current readings govern. The one landing-state conflict met this wave (wave-1 UPG-3's exp-readback cure is not present at clone HEAD) is arbitrated tree-state-governs: U2-18 re-tickets the demand, and whether UPG-3 landed and regressed or never landed is recorded as not determinable from wave-2 reads, never guessed (ledger arbitration, exp ledger readback landing state).
- **Row-level dedup census** (ledger `row_accounting`): new 294 / duplicate-of 101 / dup-of-consumed 317 / dedup-to-existing 19 / partial 31; sum 762.
- **Item-level dedup distribution** (computed from the 39 ledger items this mint): new 17 / partial 18 / mixed 1 (U2-28, whose governing rows split classes) / dup-of-landed 2 (U2-5, U2-14: the cures landed wave-1 and the live surface closes at alignment) / dup-of-consumed 1 (U2-37).
- **Arbitration rules of record** (ledger `arbitration_rules`): ARB-1 cluster-seat verdicts govern over single-package labels; ARB-2 the repo-reachable disposition that lands a durable artifact with acceptance criteria beats UPSTREAM-REQUEST; ARB-3 positive confirmations arbitrate to LEDGER-ROW only where the substance is a calibration increment (the U2-35/U2-36 split, seat labels preserved in the matrix). Six conflict arbitrations are recorded in the ledger (`conflict_arbitrations`): the GAP id space, the exp-readback landing state, the rubric_ver drift rows (U2-2 face guard + U2-34 FB13 wording half), the positive rows labeled DOC/FACE by their seats, the wave1-dup class relabels, and the templates/ whitelist (the wave-2 whitelist governs; the clause-file mint defers with GAP-[PRMFBUP2]-[26]).

## 4. Disposition master table (references `design/upgrade-ledger2.json`)

The ledger is the authority for titles, specs, seven-field chains, source rows, dedup statuses, and cluster coverage; this table is the wave's one-glance index into it. Distribution (computed this mint): FACE-FIX 16 (+1 dual RUBRIC-AMEND+FACE-FIX) · DOC-FIX 9 · FEEDBACK-NOTE 5 · UPSTREAM-REQUEST 3 · TEMPLATE-ITEM 2 · LEDGER-ROW 1 · RUBRIC-AMEND 1 = **39 items**; 762 fbup2 rows are governed by exactly one item each (machine-checked by the assembler at assembly time; the item `governing_total` column re-sums to 762 this mint, U2-1 excluded: it additionally owns the matrix face over all 1050 matrix rows). Over-cap source lists are capped at 15 per item by design; the full per-row assignment lives in `design/closure-matrix-source.json`.

| Item | Disposition | Landing face | Dedup | Governing rows | One-line subject |
|---|---|---|---|---|---|
| U2-1 | DOC-FIX | design/closure-matrix-source.json (P2 half) + clone docs/prm-feedback-closure-matrix.jsonl (docs half, this round) | new | 1050 matrix rows | Feedback closure matrix as a standing machine artifact (proposal sec.2.1.4) |
| U2-2 | RUBRIC-AMEND + FACE-FIX | rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md + tools/prm_pack.py | partial | 9 | Rubric sec.C.4 machine-check + DRAFT rubric_ver consumption guard (proposal sec.2.1.1) |
| U2-3 | FACE-FIX | tools/prm_score.py | new | 0 (proposal-driven) | prm_score --anchor-required controlled-audit mode (proposal sec.2.1.2) |
| U2-4 | FACE-FIX | tools/prm_ledger.py | new | 0 (proposal-driven) | prm_ledger --stale-pending queue-governance query (proposal sec.2.1.3) |
| U2-5 | FEEDBACK-NOTE | no new diff (wave-1 cure landed: mcp_server.py:4125) | dup-of-landed | 10 | numeric_probe --ledger-out MCP exposure: closes at home alignment |
| U2-6 | FACE-FIX | tools/mcp_server.py + tools/numeric_probe.py | partial | 14 | numeric_probe claim/grammar description set |
| U2-7 | FACE-FIX | tools/mcp_server.py + tools/numeric_probe.py | partial | 10 | numeric_probe band semantics lines (eq exact-point-only, banded operands) |
| U2-8 | FACE-FIX | tools/numeric_probe.py | new | 6 | parse_entry big-integer ingest: typed UNPARSED, not a crash |
| U2-9 | FACE-FIX | tools/numeric_probe.py | partial | 5 | operator/claim-kind vocabulary (gt/ge forms, kinds) |
| U2-10 | FACE-FIX | tools/numeric_probe.py | new | 2 | rc1 ergonomics: red-row ordinal + claim-kind indicator |
| U2-11 | DOC-FIX | tools/mcp_server.py + tools/numeric_probe.py | partial | 6 | path-base line: caller-named paths resolve against the server cwd |
| U2-12 | DOC-FIX | tools/mcp_server.py + docs/mcp.md | partial | 8 | chain_graph records-object contract line |
| U2-13 | FACE-FIX | tools/vacgen.py + tools/mcp_server.py | partial | 10 | Statement-face Coq acceptance: DECL_LINE_RE capitalized forms + from-v enumeration |
| U2-14 | FEEDBACK-NOTE | no new diff (wave-1 cure landed: mcp_server.py:4177) | dup-of-landed | 3 | statement_probes caller-named out root: closes at alignment |
| U2-15 | DOC-FIX | docs/CAPABILITY-INDEX.md + .zh.md + docs/mcp.md + docs/census-tools.json | partial | 22 | Census/roster count-face residue: dated errata blocks + census regen + refusal-text pointer |
| U2-16 | FACE-FIX | tools/mcp_server.py | partial | 6 | Home-gate family: W/Q header sweep + near-miss diagnostics |
| U2-17 | UPSTREAM-REQUEST | this volume section 8 (registration) | partial | 10 | Session MCP connection absence: platform readiness gate + shared spawn snippet |
| U2-18 | FACE-FIX | tools/mcp_server.py + tools/exp_port.py | partial | 6 | exp/gap face family: ledger-row readback + familyId ingress |
| U2-19 | FACE-FIX | tools/mcp_server.py (prm_route spec) | new | 2 | prm_route MCP schema: ref-envelope params exposed or refusal-worded |
| U2-20 | FACE-FIX | tools/verify_prm_install.py | partial | 12 | utf-8 errors=replace on captured pipes + bounded manifest auto-detect |
| U2-21 | FACE-FIX | tools/norm_lint.py | new | 7 | norm_lint: MCP selftest standalone + .ts face set + package-context artifacts |
| U2-22 | FACE-FIX | tools/ai_flavor_detect.py | new | 1 | tree mode: undecodable file becomes a per-file error row |
| U2-23 | FACE-FIX | tools/net_diag.py | new | 1 | pool-state awareness + budget knobs (net-gated discipline kept) |
| U2-24 | FACE-FIX | tools/mcp_server.py + docs/mcp.md | new | 1 | tools/call receipt: exit-code prefix line documented |
| U2-25 | DOC-FIX | tools/mcp_server.py | partial | 1 | i18n_verify face-contract residue: file-only verify_target line |
| U2-26 | UPSTREAM-REQUEST | this volume section 8 (registration) | new | 2 | Exact-claim expressiveness: Q(sqrt2)-pair endpoints, definition-absent faces |
| U2-27 | TEMPLATE-ITEM | this volume sections 9/10 + data/minemap-paths pointer rows (dispatcher half) | partial | 17 | Cross-lane carrier registry: mint-time carrier validation |
| U2-28 | DOC-FIX | D:/PRM-发行包/白皮书 (READ-ORDER-ONLY) + this volume section 9 (record) | mixed | 0 (C3 carrier) | Whitepaper semantic addendum W2 lines registration |
| U2-29 | DOC-FIX | this volume section 10 | partial | 7 | Wave-process entries UV10/UV11 + exact-ln SOP + header caps + referent pinning |
| U2-30 | RUBRIC-AMEND | rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md | new | 2 | Rubric clause candidates: receipt scale-label recomputation |
| U2-31 | DOC-FIX | this volume section 7 (dated errata registration) | partial | 24 | Canon-content errata: values, literals, oracle labels, record hygiene, citation drift |
| U2-32 | DOC-FIX | clone docs/PRM-FEEDBACK-spec-v1.0-20261211.md + this volume section 7 erratum | new | 6 | PRM-FEEDBACK spec v1.0 in-repo canonical copy (unreachable citation cured) |
| U2-33 | UPSTREAM-REQUEST | this volume section 8 (registration) | partial | 2 | PRM kit mirrors: upstream header/byte revision ticket |
| U2-34 | TEMPLATE-ITEM | this volume section 11 (record); templates/ mint DEFERRED (GAP-[PRMFBUP2]-[26]) | partial | 95 | Wave-minting clause set FB11-FB29 |
| U2-35 | LEDGER-ROW | docs/prm-calibration-ledger.jsonl (P4-executed appends, PENDING until P4) | new | 41 | Calibration ledger appends: wave-2 positive calibration set |
| U2-36 | FEEDBACK-NOTE | this volume section 12 | new | 90 | Positive baselines and working-loop confirmations kept as notes |
| U2-37 | FEEDBACK-NOTE | governed by the wave-1 landed ledger (per-row lines in the matrix) | dup-of-consumed | 317 | Wave-1-consumed rows under anchor PRM-FBUP-20261220 |
| U2-38 | FACE-FIX | tools/doc_lint.py; repo cw.sh case block DEFERRED (GAP-[PRMFBUP2]-[27]) | new | 5 | doc_lint tool-table landing gate + audited-repo precondition |
| U2-39 | FEEDBACK-NOTE | design/gaps.md GAP 25 + design/file-plan.json defer notes | new | 2 | Out-of-whitelist deferral record: verify/ gate4 coverage cure |

Landing-status notes (honest, fail-loud; at this volume's mint time the wave tree carries this seat's files plus the concurrent lanes' in-flight diffs):

- The FACE-FIX items (tools/), the RUBRIC-AMEND file, the census regen, and the LEDGER-ROW appends are their own lanes' deliverables (impl2-faces, impl2-rubric, P4); their acceptance criteria live in the ledger items and are not restated here. The impl2-faces numeric_probe vectors landed mid-round (the `SELFTEST_VECTOR_COUNT` reading advanced 57 to 70 during this seat's round; see the CAPABILITY-INDEX errata block (d) for the first-hand reading).
- U2-15 is a four-face item; this round's ask enumerated the `docs/CAPABILITY-INDEX.md`/`.zh.md` errata blocks only (ops mismatch-table hit lines). The `docs/mcp.md` dated errata and the census regen did not run in this round: the mcp.md half is volume-minted **GAP-[PRMFBUP2]-[29]** (section 13), the census regen is the impl2-faces file-plan row.
- The three out-of-whitelist cure faces (templates/ clause-file mint, verify/ gate4 coverage, cw.sh case block) are deferred with GAP-[PRMFBUP2]-[26]/[25]/[27] per the ask's boundary rule; none is planned as a write this wave.

## 5. Proposal sec.2.1 four-item fulfillment ledger (the four PRM-family reinforcements)

The wave consumes `D:/ComplexAnalysis/rocqwash-修复与增强建议-20261221.md` section 2.1 (the four PRM-family items); each demand maps to one ledger item with its own acceptance criteria of record.

| Proposal item | Demand (one line) | Wave item | Lane | Acceptance of record |
|---|---|---|---|---|
| sec.2.1.1 | rubric 1.4-r2 sec.C.4 promotion criteria become machine-checkable; a DRAFT rubric_ver is refused as pack consumption; promotion needs a ledger verdict=admitted row | U2-2 | impl2-rubric (rubric block) + impl2-faces (prm_pack guard) | a misused draft answers RED; post-promotion the TBD thresholds freeze and the ledger row exists |
| sec.2.1.2 | external anchor moves from opt-in to a controlled audit mode: `tools/prm_score.py --anchor-required` makes anchor-unavailable RED for CI and release gates; default stays zero-network | U2-3 | impl2-faces | audit mode returns non-zero when the anchor is unreachable; the online mode consumes at least one real run |
| sec.2.1.3 | admission queue governance: a `--stale-pending` query marks domains pending past threshold, machine-readable, so pending is never cited as admitted | U2-4 | impl2-faces | the query result is machine-readable; the stale rule is re-computable |
| sec.2.1.4 | feedback closure tracking: a four-column matrix (row id, disposition, landing file:line, verification vector) so every feedback row traces to closure evidence | U2-1 | fb2-assembler (P2 raw material, done) + impl2-docs (docs face, this round) | the matrix covers all rows or explicitly lists the unconsumed; zero silent drops |

Scope notes (honest): the proposal's sec.2.1.4 evidence cites the wave-1 volume's 288-row record; this wave extends the matrix to a standing artifact over both waves, 1050 rows (288 fbup1 + 762 fbup2), with the wave column separating the generations. The closure matrix's own acceptance checks all pass (`closure-matrix-source.json` `checks`: 288/288 elementwise match, 762 = AGGREGATE total, 317/317 wave1-dup hash matches, 1050 total). U2-3 and U2-4 are proposal-driven items with zero governing feedback rows: the demand itself is the source. The out-of-scope proposal items (U-1/U-2b/U-3b/U-5b/U-6/U-7 and sections 2.2-2.4) are other lanes by SHARED section 4 and are not consumed here.

## 6. Disposition-class vocabulary and the seven-field chain form

The disposition classes follow the wave-1 vocabulary: RUBRIC-AMEND / FACE-FIX / DOC-FIX / TEMPLATE-ITEM / UPSTREAM-REQUEST / LEDGER-ROW / FEEDBACK-NOTE. Every ledger item carries the seven-field chain (claim / source / cert / prior / bound / gaps / chain type SOURCE+CERT+PRIOR+BOUND); the chains are carried in `design/upgrade-ledger2.json` verbatim and are not duplicated here (paths-not-contents). A skipped chain link is forced into the open as GAP-[PRMFBUP2]-[n] (the unified registry, section 13); this seat minted no new chain-link GAP this round.

## 7. Canon-content errata registrations (U2-31) and the feedback-spec canon copy (U2-32)

**U2-31, dated errata registration, 2026-12-21.** The canonical faces are dispatcher-owned write-backs; this wave registers dated errata and does not rewrite any canonical face. The nine registration families, each with its governing rows in the ledger item:

1. The dp15 jump string 2.713787980779406 is excluded under both print semantics (trunc15 ...407 / HALF_UP15 ...408), the CL-29 erratum per adjud-tri2-20261215.md:43 (ZB61:6/8, ZB60:1/7/16, ZB59:11, ZB50:13 fourth-implementation support).
2. SHARED:11 arithmetic literal 68=9+60 (ZB60:17).
3. The synthesis-4gen density wording 106666/200000 = 8/15 is false; the difference is exactly 1/300000 (ZB61:9).
4. The oracle receipt key mu_ZZ_reproduced_35dp carries 39 decimals under a 35dp label (ZB97:18), plus the rounding-family meta field demand (ZB60:8/11).
5. Claim-construction trap doc lines (ZB97:17), the floor31 notation pin (ZB93:4), and the RECAST "exact" wording (ZB55:14).
6. The percent-pair data authority line without a scale marker (ZB56:13).
7. The canon dual-tree byte-identity wording (ZB100:3, ZB94:19: 556 vs 843 lines, five constants agree numerically).
8. Record-counts facet hygiene: the zt76 grade-48 registry transplants ZB31 adjud numbers under grade-facet key names (zt124:3, CL-28).
9. The CHK7 anchor face-sensitivity line (ZB93:14: ceil(tau_h*ZZ31)=N holds; the exact closed-form operand gives a different N).

**U2-32, feedback-spec canon copy, landed this round.** The erratum of record: the feedback-row canon was cited only by a Windows-literal absolute path (the ZB22 package path), unresolvable on macOS seats and absent repo-wide (three probes, zero hits, ZB95:3); five waves of eight-key ask wording ran against the nine-field spec. The cure: the in-repo canonical copy `clone docs/PRM-FEEDBACK-spec-v1.0-20261211.md` is minted this round, transcribed byte-exact from the source face the spec itself cites, md5 `e3411a3e2c34c18d6452f009cc20d3d4`, 2578 bytes. Cross-check measured this session: four package copies (`D:/工作流包/` ZB21, ZB22, ZT20E, ZT21, each at `PRM/feedback/PRM-FEEDBACK-规范-v1.0-20261211.md`) and the release-package copy `docs/feedback-spec-v1.0-from-20261111.md` are md5-identical to the pin, five-for-five. The eight-key ask wording half cures via U2-34's FB20 clause.

## 8. Upstream application face (U2-17, U2-26, U2-33; service and platform authority, registration only)

Typed seven-field chains carried from the ledger items; no clone file changes; these are demands on authorities outside this wave's reach.

1. **Session MCP connection absence** (U2-17, UPSTREAM-REQUEST): register the launcher readiness gate (auto-register or hold-until-ready the mcp__rocqwash__ connection at session start), ship one shared stdio spawn-driver snippet (home gate + newline-delimited JSON-RPC framing) in the pack or wave INDEX, and preset the spawn alternative form as one line in the SHARED quick-route table. Evidence: four-plus seats per wave find zero faces at ask start and each hand-casts its own scaffold (ZB52:1/11, ZB56:9, ZB58:1/27, ZB59:1/4/7/8, ZB61:1/10/13/16); the canonical substitute works every time but is re-minted.
2. **Exact-claim expressiveness** (U2-26, UPSTREAM-REQUEST): claim kinds for certified comparisons whose endpoints are r + s*sqrt2 pair numbers (ZB50:7: the seat verified by two independent implementations instead), and the six definition-absent faces registered-not-adjudicated (ZB50:12: UP(-1,-2,-1,4) and siblings, canonical-slot reading vs geometric reading both stated).
3. **PRM kit mirrors** (U2-33, UPSTREAM-REQUEST): one upstream revision ticket covering the nine PRM kit faces (five-field English header canon + byte normalization); 7 of 9 mirrors lack the header canon and 3 carry Han/em-dash bytes (ZB95:6, ZB94:8); packages inherit the defect bit-for-bit at pack time, so the cure is upstream-owned.

## 9. Whitepaper semantic addendum W2 registration record (U2-28)

Carrier status: the release whitepaper (`D:/PRM-发行包/白皮书-PRM调用与理解-20261212.md`) is READ-ORDER-ONLY for this wave; this volume is the in-repo registration record and the release-side edit input. The eight semantic lines of record: eq band-coincidence vs point-in-band; banded-operand strict comparisons; the chain_graph records-object contract; the from-statements := requirement; the big-int crash-vs-UNPARSED contract; the scale-typo vacuous-pass hazard; the server-cwd path base; sibling-face preconditions. The governing rows live in U2-6/U2-7/U2-8/U2-11/U2-12 (the face items own the rows); this record owns the release-side registration line set so no row is double-governed. Cert set: ZB53:4 (exact-point equality false on byte-identical decimals), zt124:4 (vacuous PASS), zt116:5 (typed refusals). Prior anchors: the wave-1 volume section 6 (W1a-W1d), the ITERATION-LOG rows, and the wave-1 landed cures UPG-1/2/4/9/10/11/14.

## 10. Wave-process entries, UV set (U2-29)

Five volume entries governed by ledger item U2-29 (its src_rows are exactly these families):

- **UV10, typed done-flag consumption contract** (zt120:2): the canon names 797/797+DONE while the line ran 419/797 mid-flight; three seats re-derived the flag; GAP-[zt101]-[s02-4] re-hit. Entry: a typed done-flag consumption face or schema on both sides, so consuming seats stop re-deriving the flag from a mid-flight snapshot. Prior: wave-1 UV3.
- **UV11, background-task detachment protocol** (zt120:1): tracked tasks are killed `reason=session_closed` at run close. Entry: canonize the detachment protocol (fire-and-detach with an owner-named watcher), the service half registered at section 8. Prior: GAP-[ZT120]-[1].
- **Exact-ln two-route SOP entry**: an exact-decimal reading names its print route (truncation or HALF_UP) at consumption time; the dp15 jump-string family (section 7, registration 1) is the worked cert family.
- **Header-line-cap counting convention** (ZB56:7/ZB56:10): opener/closer/blank handling unpinned, so a one-line delta flips a verdict. Entry: pin the counting convention (what counts as a header line) wherever a cap is enforced.
- **Referent-face pinning for hook-digit tickets** (ZB100:4, ZB100:9, ZB94:16): the hook digits read true on the CHK7 quotient face and false on mu_Q; the tickets name no referent. Entry: a hook-digit ticket pins its referent face.

Routing map for the remaining process rows (no content loss): the dispatcher write-back halves ride the wave INDEX and SHARED texts (dispatcher authority, registration only); the canon errata halves ride U2-31 (section 7).

## 11. Templates record FB11-FB29 (U2-34)

Landing coordinate: this record (in-whitelist carrier). The designed carrier `templates/prm-fbup-clauses-20261221.md` is out of this wave's whitelist (SHARED section 6 omits templates/) and defers with GAP-[PRMFBUP2]-[26]; the wave-1 mint (UPG-17, FB1-FB10) is still owed and its lane stays alive. Nineteen paste-ready clauses from the fresh corpus, each with its row families in the ledger item:

| Clause | Subject |
|---|---|
| FB11 | pack-of-record single canonical face (third-plus consecutive wave) |
| FB12 | MANIFEST derived-state rules: mint last, re-mint after amendments, preflight isfile on the gen_manifest pointer, declare helper faces, seat-count literal sweep |
| FB13 | rubric_ver derives from SHARED + mechanical count words (wording half; the machine-checkable half is U2-2) |
| FB14 | @@UPWAVE@@/LAW substitution + template lint |
| FB15 | re-dispatch protocol: RECEIPT-guard create-only refresh or fire-suffixed rN incarnation paths |
| FB16 | shared PRM feedback sinks append-mode-only with before/after assertions |
| FB17 | prereg/rerun lifecycle: rerun blind prereg lands in-domain and re-pins the live pack; pack rebuilds keep bytes stable or mint a new round; prereg schema key universe frozen |
| FB18 | gap-id space law: seat-qualified gap ids (this wave's own three-way collision is the live case) |
| FB19 | SHARED byte-copy law (four sections re-paraphrased vs canon) |
| FB20 | eight-key ask wording retired for the nine-field row |
| FB21 | chain-type four-class enumeration |
| FB22 | citation shape: md5 citations carry exact paths; append-only volume line-drift law |
| FB23 | ruling-excerpt evidence carried in-package |
| FB24 | cast-time header gate |
| FB25 | statement-face basenames valid as Rocq identifiers |
| FB26 | in-package spec copy + pack anatomy single-form |
| FB27 | findings namespace single-root |
| FB28 | SHARED header self-date vs filename law |
| FB29 | seat SOP print-semantics pre-consumption check |

Arbitration notes carried by the item: the rubric_ver rows are governed by U2-2 (machine-checkable face) with FB13's wording half recorded here; the U2-2/U2-34 lane split is recorded in both rationales.

## 12. Feedback-note records (U2-36, U2-35 pointer)

- **U2-36, positive baselines kept as notes (90 rows)**: FEEDBACK-NOTE-class rows and non-calibration confirmations: typed-refusal teaching loops, exact-arithmetic gate positives, sticky-loop idempotency receipts, builtin read-face first-shot services, law-2 non-applicable registrations with substance (ZB50:9/10), adversarial constructive assets (ZB56:15/16), negative-control patterns (ZB57:5/6/7, ZB97:23/25/26), cross-seat confirmations, and the designed-red discipline confirmations. Representative certs: zt116:3 (13/13 exact p/q PASS), ZB58:8 (idempotent replay returned the existing id), ZB99:5 (three builtin read faces first-shot). Recorded so the notes are accounted, not dropped.
- **U2-35, calibration ledger appends (41 rows), landing plan**: the wave-2 positive calibration set lands as append-only rows in `clone docs/prm-calibration-ledger.jsonl` through the MCP prm_ledger face, `domain=PRM-FBUP2-20261221`, `actor=oj2-prm-judge`, executed by P4; landing PENDING until P4 runs. The base reads 256 rows at mint time; the release-side snapshot `D:/PRM-发行包/data/prm-calibration-ledger.jsonl` reads 239 rows and stays untouched by this wave (calibration domain zero-touch). The positive-arbitrated DOC/FACE-class confirmations (zt118:2, ZB96:10/11/24) ride the same append with the seat labels preserved in the matrix (ARB-3).

## 13. GAP volume references

- **Registry**: `design/gaps.md` (assembler-unified, produced by fb2-assembler this wave): the B register (fb2-cluster-broken, verbatim ids 1..11 = unified 1..11), the O register (fb2-cluster-ops T3, verbatim 1..7, unified 12..18), the R register (fb2-b07 named-not-read priors, verbatim 1..5, unified 19..23), and the assembler-registered unified 24..28 (the emission-schema id law, the verify/ gate4 defer, the templates/ defer, the cw.sh case-block defer, the wave-1 UPG-3 landing-state contradiction). The three-way verbatim id-space collision has zero content overlap (verified by pairing claim texts) and is kept under seat-qualified citation (B-n/O-n/R-n); renumbering would break the 20 upstream outputs' citations (the wave-1 precedent kept 1..9 verbatim for the same reason). This volume does not duplicate the registry; it cites it.
- **Volume-minted GAP-[PRMFBUP2]-[29], U2-15/U2-16/U2-24 doc-face half not enumerated this round**: this round's ask enumerates four tasks and its errata scope is the CAPABILITY-INDEX bilingual blocks only; the `docs/mcp.md` dated errata block (the 68/74/42 count-face lines plus the spawn recipe line and the receipt-form line) was not cast this round. The mismatch readings themselves are recorded first-hand in the CAPABILITY-INDEX errata block (d) (section 4 landing notes), so the record exists and the file edit is the open half. Explicit-open: carrier and timing owed by this seat's docs lane at the next enumerated round; the face halves (mcp_server description increments, U2-16/U2-24) belong to impl2-faces. No literal id in any upstream output is rewritten.
- **Carried closures**: the wave-1 GAP-[PRMFBUP]-[16] C1/C2 halves are consumed this wave (C1 to U2-15, C2's errata-half execution counted in U2-31); GAP-[PRMFBUP]-[1] (census backfill) closed at the wave-1 UPG-12 landing, whose clone census generation this block reads (section 4 landing notes). GAP-[PRMFBUP]-[12] (census absorb-vs-annotate policy) stays with the census owner. The wave-1 GAP-[PRMFBUP]-[17] seat-absence registration resolved at this wave's assembly: the wave-2 accounting counts 15 wave-1 disposition files on disk against the rostered 16 (fb-dedup-v14), already registered wave-1 (registry accounting note).

## 14. Landing coordinates and self-certification slot pointer

- **This volume** (mint-new): clone `docs/PRM-fbup2-upgrade-volume-20261221.md`.
- **Closure matrix** (task 2, mechanical): clone `docs/prm-feedback-closure-matrix.jsonl`, 1050 lines, one row object per line, sorted by the wave column (fbup1 lines 1-288, fbup2 lines 289-1050), rows carried verbatim with their own key sets (478 rows carry `dup_governing`, 572 do not, exactly as the source emits them); byte-identical re-derivation from `design/closure-matrix-source.json` verified this mint (`scripts/impl2-docs-matrix-mint.py --verify`). The 445 fbup2 `PENDING` landings are the implementation seats' open deliverables and are PENDING verbatim, never filled with plausible values.
- **Errata blocks** (task 3, append-only, dated): clone `docs/CAPABILITY-INDEX.md` +16 lines / `docs/CAPABILITY-INDEX.zh.md` +14 lines, 0 deletions, the wave-1 block (lines 1117-1125) byte-preserved, ops T1-R1/T1-R2/T1-R3 hit rows only, all measurements first-hand this session (`scripts/impl2-docs-errata.py`, marker idempotent, prefix and suffix byte-verified).
- **Feedback-spec canon copy** (U2-32): clone `docs/PRM-FEEDBACK-spec-v1.0-20261211.md`, md5-pinned at landing (section 7).
- **Release-patch fragments** (task 4, append-only, application owned by the release-sync seat P6): `D:/ComplexAnalysis/attn/_prm-fbup2-20261221/release-patch/CHANGELOG.append.md` + `VERSIONING.append.md` + `RELEASE-NOTES.md` (v1.8-fbup2 section); this seat writes nothing inside `D:/PRM-发行包/`. The v1.7-fbup fragments of wave-1 are still pending P6 application; P6 applies them in order (v1.7, then v1.8).
- **Self-certification id slots**: the single canonical block is the `prmfb-selfcert-slots/1` JSON in `release-patch/CHANGELOG.append.md` (v1.8-fbup2 section), six typed empty slots for the P4 five-point chain (prm_pack, blind prereg before the judge, independent judge, prm_score + prm_route, prm_ledger append with domain=PRM-FBUP2-20261221 and actor=oj2-prm-judge); `VERSIONING.append.md` references it by pointer only (no dual carriage). A slot left empty means that chain leg did not run; no id is ever pre-fabricated.

== PRM-fbup2-upgrade-volume-20261221 minted 2026-12-21 by impl2-docs · LF ==
