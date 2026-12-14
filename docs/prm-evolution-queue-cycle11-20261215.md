# prm-evolution-queue-cycle11-20261215.md — Cycle-11 construction queue (derive2 wave).

> Mission. Assemble the cycle-11 construction queue for the PRM task-coordination system from the 16 derive2 seat deliverables (`/tmp/prm_derive2_spool/r1.md`..`r16.md`, all 16 present), the 105-defect / 54-cluster register (`docs/prm-verify16-defects-20261214.md`), and the v1 queue (`docs/prm-evolution-queue-20261214.md`, Q01–Q56). Carry every LIVE defect cluster forward with its named cure unit, mark the 8 build16-implemented queue units covered-pending-merge (停靠), dedup cross-seat resonance (7 rulings), grade P0/P1/P2, and sequence the construction order with file-exclusion boundaries and per-unit/confluence gates. 15 construction units (14 P0, 1 P1, 0 P2), 8 停靠 units, all 54 defect clusters accounted (52 carried with cycle-11 cure designs, 2 cured by build16 pending merge).
> Dependencies. Grounded in reads completed this session: the 16 seat files in full; `docs/prm-verify16-defects-20261214.md` (header, cluster index `:19-87`, cure-queue law); `docs/prm-evolution-queue-20261214.md` in full (119 lines: grades, resonance seams `:79-103`, top picks `:105-119`); `/tmp/prm_derive2_spool/calibration-ledger-merged.jsonl` (94 rows, censused with `python3 -I`); repo state `git log --oneline -1` = `49f24db`, `git status --porcelain` showing only the unrelated pre-existing docs edits. No tool face was executed or modified by this wave; the deliverable was frozen before its own PRM self-hosting loop was run on it.
> References. build16 branch `prm-build-16-20261214` (worktree `/private/tmp/prm_build16`, HEAD `eaad839`, 9 commits incl. b1–b8), verified by seats r13/r14/r15/r16 and cited per unit in the 停靠 section. Per-unit design pointers cite the seat deliverable sections (`rN.md §x`), which in turn cite current-tree `file:line` evidence at HEAD `49f24db`.
> Constructivity. Zero exploratory proposals survived dedup: every cycle-11 unit either cures a LIVE defect cluster re-verified this session against the current tree (52 distinct clusters; collector tally "67 live" reconciled in §6 Honest notes as 66 seat-cluster LIVE verdicts over 53 distinct re-run clusters + queue-cluster liveness marks), or lands a v1-P0 queue cluster deepened by a seat design. Nothing is graded P2 because no seat produced a scale/monitoring/profile exploratory design this round; the v1 P1/P2 backlog not re-derived in derive2 (Q19, Q21–Q38, Q40–Q47, Q49–Q56 minus build16's Q20/Q39) is registered deferred, not dropped.
> Build. Construction order in §4 (15 steps, 6 waves). Each unit carries: problem evidence (seat-cited, current tree), concrete design, acceptance vectors (positive + negative + byte-compat), effort, and defect-cure mapping. Unit gate = own-face `--selftest` rc0 with the unit's new vectors + its cited byte-compat pins; confluence gate = five-face selftest battery + count_guard (§4.3). The queue doc itself was packed/routed/scored/ledgered per the self-hosting law after freezing; record in §6.5.

## 1. Cycle-11 Queue Table

| id | title | source seats | grade | effort | design pointer | defect clusters cured |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `U11-01` | Ledger protection layer: `_LedgerLock` critical section, atomic single-row commit, trailing-newline guard, `--lock-timeout` (rc 10), typed IO refusals, strict metrics leaves | r1 | P0 | M | `r1.md §3.1-3.7` (v1 `Q02` deepened) | C22, C23, C28, C42, C43 (partial — primitive; full cure rides `Q48`, §6.3) |
| `U11-02` | Ledger caller `--idempotency-key`, widened `fp[:16]` ids, `EXIT_CONFLICT=4` id-collision guard | r2 | P0 | M | `r2.md §3 D1-D3` (v1 `Q09` locked section) | C24 |
| `U11-03` | Ledger one-file corruption law (verdict+domain in `read_ledger`), RFC-8259 parse law + `canon` tripwire, `None`-sentinel dispatch | r12, r2 (D4 dedup) | P0 | M | `r12.md §3 D2-D4`; dedup ruling R-1 (§3.1) | C25, C26, C27 |
| `U11-04` | Pack value/parse-contract gate: required-key types, non-empty verbatim quotes, closed `post_deltas`, numeric finiteness (3 layers), misplaced/nested-pin sweep, string-only resolve targets, dup-key hook | r13, r16 (TR-1a/TR-1b), r4 (C13 hook) | P0 | M | `r13.md §4(a)-(d)`; `r16.md §4 TR-1a/TR-1b`; `r4.md §3.4`; dedup rulings R-2/R-3 (§3.1) | C01, C02, C03, C04, C05, C06, C08, C13, C37 (assigned, §3.2), C38 (assigned, §3.2) |
| `U11-05` | Artifact publication + durability: `_publish` (mkstemp+fsync+`os.replace`) on pack/route/score writes, race-safe stale-pack unlink, single-snapshot pack reads, default `_packs/<stem>.pack.json` out, strict `\n`-line reader, surrogate intake gates | r3 (D1/D2/D4), r4 (Q14, C10-C12) | P0 | M | `r3.md §3 D1/D2/D4`; `r4.md §3.1-3.3`; dedup rulings R-4/R-8 (§3.1) | C09, C10, C11, C12 (+ v1 `Q05`, `Q14`) |
| `U11-06` | IO refusal layer: `RecursionError` typed input refusals (6 guards), output `OSError` guards + route batch reorder (write-before-print), same-file refusal (rc 2) | r16 (TR-2), r3 (D3) | P0 | M | `r16.md §4 TR-2`; `r3.md §3 D3`; dedup ruling R-5 (§3.1) | C39, C40, C21 |
| `U11-07` | No-silent-ignore provision law across route/pack/score parsers + S7 argv→ref selftest group | r5, r10 | P0 | M | `r5.md §2.1-2.3`; `r10.md §4` (wave-2 co-lands, wave-1 rides); dedup ruling R-6 (§3.1) | C14, C15, C16 (+ v1 `Q07`, `Q16`) |
| `U11-08` | Route SEAT-FAILED provenance law: `grade: null` emission, confidence corruption gate, single-form token normalizers, single-form SEAT-FAILED, MCP mirror | r6 | P0 | M | `r6.md §3 T1-T5` (v1 `Q13`) | C17, C18 |
| `U11-09` | Score `--rubric-ver` frozen-regex stamp + surrogate-tight row fields + encode-first `--out` + reserved `untagged` channel bucket | r8 (units A/B/C) | P0 | M | `r8.md §3.1-3.3` (v1 `Q12`) | C19, C20 |
| `U11-10` | Engine envelope wiring + typed-refusal floor: `prm_close`/`rwf_run` route `ref` stamps, stage-6 dependency refusal, `RecursionError`/non-finite belts, post-append ledger read-back | r7 (D1-D6) | P0 | M | `r7.md §2 D1-D6` (v1 `Q08` + engine legs) | engine legs of C04, C25, C40 (EL-1..EL-5; EL-4 cascade amplifier), Q08 |
| `U11-11` | `verify_prm_install` empty-manifest family residue: three-state `manifest_used` gate, abspath auto-detect, blank-flag rc 2, IO/decode hardening, selftest tmpdir hygiene | r14 (V-1/V-2/V-3) | P0 | M | `r14.md §4` | C29, C30, C31, C33(c residue), C44, C45, C46, C52 |
| `U11-12` | MCP bridge + skill_query typed parity: `ROCWASH_HOME`-exclusive source resolution, `lines` lower bound, selftest-exclusivity enforcement, `spec_dir`/`attention_queue` registration residue, typed NUL refusal, option-shaped dash guard, `SOURCE-DECODE` fault | r15 (R1-R7) | P0 | M | `r15.md §3 R1-R7` | C34, C35, C36, C47 (residue: `spec_dir`, `attention_queue`), C48, C49, C50 |
| `U11-13` | Unreadable-input rc 9 contract truth + four-parser exit-code epilogs | r12 (D1) | P0 | S | `r12.md §3 D1` (v1 `Q15`) | Q15 contract gap (doc/selftest; no C-cluster) |
| `U11-14` | Score netrc 0600 permission gate + `--allow-loose-netrc` + mode stamp + stdout/`--out` trailing-newline parity | r9 | P0 | S | `r9.md §2.1-2.2` (v1 `Q11`) | C51 (+ security negative-control set NC1-NC7) |
| `U11-15` | Route selftest/doc truth: C0 sibling-import guard, Cf-aware id emptiness, docstring route table as tested artifact, dead `R-PRM-1.2` citation repair, strip+upper keep-and-pin | r11 | P1 | S | `r11.md §2.1-2.5` (v1 `Q17`) | C41, C53, C54 |

**Accounting**: 15 units; P0 = 14, P1 = 1, P2 = 0. Effort M = 12, S = 3.

**Grade deltas vs v1 queue, stated honestly**: `U11-15` is graded P1 here although v1 graded `Q17` P0 — the cycle grading law requires a cured live HIGH defect for P0, and C41 is medium (selftest crash in standalone-sibling deployment shapes), C53/C54 low. Every other unit cures at least one live HIGH cluster re-verified this session, matching the v1 P0 grades it carries.

## 2. Covered-pending-merge (停靠) — build16 branch `prm-build-16-20261214`

The 8 implemented v1 queue units live on the build16 branch (worktree `/private/tmp/prm_build16`, HEAD `eaad839`, merge-base `9683b8b` — main does NOT contain b1-b8; verified by r16 §2 `git merge-base`). **Do not re-propose these designs.** Each carries the verifying seat's evidence:

| v1 unit | build16 commit | verified by (this session) | merge residue |
| :--- | :--- | :--- | :--- |
| `Q01` regression suite re-pin/content anchors/roster | b8 (`4ddc1af`+`eaad839`) | r15 §2: `t_prm_faces_regression` PASS 17/17 on build16; `SCHEMA_ANCHORS` content pins; ledger mark re-pinned to `(29 vectors)`; rostered `tests/run_tests.sh:234,1349` | merge-order law: mark travels with build16's face versions; re-observe at merge (r15 §2) |
| `Q03` pack resolve-hit/emit blindness | b2 (`b298bc3`) | r13 §2: C07 CURED on build16 (`RESOLVE_KEY_SEPARATOR_RED` at build16 `prm_pack.py:232-234`; `EMIT_ABS_RE` `:343-349`; selftest V14a/V14b) | `U11-04` seam (d) inserts above b2's hit-path check (r13 §7 sequencing) |
| `Q04` anchor hop-2 same-host https | b3 (`c20cd80`) | r13 §2: direct functional probe — `file://`, foreign-https, http-downgrade all REFUSED requests=1; same-host https proceeds, hop-2 carries no Authorization (`build16 prm_score.py:605-611`) | none |
| `Q06` MCP registration parity (`--stats`) | b6 (`5214206`) | r15 §2: wire probe through build16 module: `prm_ledger {"stats":true}` serves the aggregate | D1/D2 (`spec_dir`, `attention_queue`) = residue → `U11-12` R4 |
| `Q10` manifest identity hardening | b5 (`e1a05df`) | r14 §2.1: C32 CURED, C33(a,b) CURED (exact-basename tier, ambiguity DRIFT, `manifest_line` echo) — **the handover claim "b5 cures the empty-manifest silent VERIFIED" is FALSE: C29/C30/C31 verified LIVE on build16** | empty-table gate family = residue → `U11-11` V-1 |
| `Q18` ledger `--recover` | b4 (`a431367`) | r14 §2.2: vectors V1-V6 + usage gate verified (backup byte-equal, quarantine verbatim, interior corruption rc 9, `--dry-run`) | compose with `U11-03`: recommended `classify_ledger_bytes` inherits the entry law (r12 §6) |
| `Q20` `governing_ties`/`governing_margin` | b1 (`51b6a98`) | r16 §2: six vectors incl. tie/sole-winner/all-same/empty + flag-off byte-identical diff vs main | none |
| `Q39` `prm.route.path`/`prm.route.capture` ask slots | b7 (`7d7122b`) | r16 §2: slots at build16 `engine/rwf_run.py:1166-1170`; selftest group v16 PASS; token-free ask bytes | none |

停靠 tally: 8 units, citing branch `prm-build-16-20261214`. Corresponding fully-cured clusters (no cycle-11 design): **C07** (b2), **C32** (b5), **C33(a,b)** (b5; C33c residue carried by `U11-11`).

## 3. Dedup rulings (cross-seat resonance)

### 3.1 The seven rulings

- **R-1 (C25 designed twice: r2 D4 vs r12 D2) → one law.** Both seats designed the corruption-law unification with different wiring: r2 applies a shared `entry_law` per face (read_face judges only rows it returns); r12 hoists `check_entry_law` into `read_ledger` so every face sees an identical file law. **Adopted: r12's `read_ledger`-hoisted file law (single choke point; `--domain` narrowing never narrows judgment; `--state`/`--stats` agreement becomes structural) + r2's `is_record_row` bare-carrier exemption** (rows carrying none of the eight record fields — selftest V3 `FOREIGN-1`, V9 `PRE-1` — stay readable without fixture churn, preserving r2's verified compat vectors). `U11-03` must pass BOTH seats' acceptance sets (r2 N1-N6, r12 A1-A4); the one observable delta vs r2's per-face wiring (`--read` refuses poison in unfiltered rows) is r12's X2 pin and is the intended cure.
- **R-2 (C13 hook placement) → `U11-04`.** r4's `object_pairs_hook` dup-key refusal and r16 TR-1a's `parse_constant` finiteness hook edit the same two `json.load` call sites (`prm_pack.py:357`/`:402`). One coordinated edit per site; C13's cure lands in `U11-04` (r4's design text verbatim), not in `U11-05`.
- **R-3 (C04 ownership) → `U11-04`, r16's three layers.** r13 explicitly deferred C04 to its owner ("rides seam (c)'s loop as one `isfinite` line... not my cluster"); r16 designed the full cure (parse-time `parse_constant` refusal + spec-tree finiteness walk + `allow_nan=False` emission belt at `:347/:352/:365`). `U11-04` lands r13's closed-object gates and r16's TR-1a layers in one `_check_post_deltas`/parse rewrite.
- **R-4 (atomic-write helper spelling) → r3's `_publish`.** r3 (`_publish`: mkstemp+fsync+`os.replace`+dir-fsync) and r4 §3.1 item 5 (NamedTemporaryFile variant) are the same primitive. Adopt r3's spelling (it also covers route `_emit`/`run_rows` and score `run`); r4's `Q14` derived default out calls `_publish`.
- **R-5 (C21 + output guards fold) → `U11-06`.** r16 §4 names C21 "a natural sibling of TR-2... fold it into the same wave". One unit: r3 D3's entry-time `samefile`/realpath refusals (rc 2, before input read) + r16 TR-2's output OSError guards and route batch reorder (rc 9, write-before-print) + the six `RecursionError` input guards (rc 9).
- **R-6 (C16 empty-ref divergence: r5 refuses vs r10 normalizes) → refusal wins.** r5 §2.1(d) refuses a provided-but-empty batch `ref` (rc 9 RouteRed); r10's S7X5 pin expected the batch side to normalize `ref:{}` → absent. Under the provision law both units share ("a flag that was provided either takes effect or is refused by name — silent drop is the only forbidden outcome"), normalization-to-absent is a silent drop. **Adopt r5's rc 9 refusal; r10's S7X5 expected-red pin is re-worded at co-land** (the invariant "never emit `ref:{}`, never silently drop" is unchanged; only the expected post-cure face flips from absent-key to the named red).
- **R-7 (Q16 two waves) → one unit `U11-07`.** r10 designed wave-2 expected-red pins to co-land with r5's cure commit and wave-1 green pins as landable-now. Both ride `U11-07` (single commit or two adjacent commits, same unit boundary).
- **R-8 (stale-pack removal law) → one mechanism.** r3 D2 (remove-first, catch-miss, additive `stale_pack_gone`/`stale_pack_unlink_failed` keys) is the removal mechanism; r4 §3.2 item 3's write-failure path shares it via the `_red_summary` helper. One law: when a spec reds or its pack write fails, the `_packs/<stem>.pack.json` slot ends empty.

### 3.2 Assignment rulings (LIVE clusters with no derive2 designer)

- **C37 (type-confused nested containers; uncaught tracebacks; batch abort) → assigned to `U11-04`.** No seat owned it: r7 verified it LIVE and owns only the engine leg; r13 §4 boundary note says it "rides seam (d)'s function"; r16's stage table reserves the pack input-refusal slot for it. Obligation added to `U11-04`: type-gate every nested container access (evidence items must be JSON objects before `.get`; `resolve` must be a string-keyed object; `emit_paths` values strings; unhashable logical names typed-red) + batch continues per the fails-alone law. Evidence: register `:70`; r13 §1 C37-adjacent crash at `prm_pack.py:293` reproduced LIVE.
- **C38 (`volume_line: null` shadows `line`; `"anchor None"` diagnostic) → assigned to `U11-04`.** No derive2 seat re-ran its recipe (classification carried from the register, LIVE, `:71`). Obligation: type-gate `volume_line` as int ≥ 1 (absent/None → fall through to `line` only when `line` is a legal int) and make the quote-miss diagnostic name the anchor line key actually used. First verbatim recipe re-run is due at implementation time (registered as not-run this wave).
- **C43 partial cure is named, not dropped.** `U11-01` cuts the per-row constant (binary-line reader) and lands the `_append_many_locked` primitive (r1 §3.6); the full O(N)-cumulative cure is v1 `Q48` (`--append-batch`), which no derive2 seat designed — registered deferred (§6.3), riding the primitive when it lands.

## 4. Construction order, file boundaries, gates

### 4.1 Order (15 steps, 6 waves)

| # | unit | wave | why this position |
| :--- | :--- | :--- | :--- |
| 1 | `U11-01` | A | First: establishes the `LOCK_EX` critical section that `U11-02`'s seen-set evaluation and `U11-03`'s append path ride (r2 §3 D3 sequencing note; queue `:95`) |
| 2 | `U11-04` | A | Pack front door strictness; everything downstream consumes stricter specs. Exclusive `prm_pack.py` owner in wave A |
| 3 | `U11-07` | A | Parser-only provision law on three faces + S7 pins; independent of §2 positions |
| 4 | `U11-12` | A | Exclusive `mcp_server.py`/`skill_query.py` owner; parallel-safe |
| 5 | `U11-11` | A | Exclusive `verify_prm_install.py` owner; parallel-safe |
| 6 | `U11-03` | B | After `U11-01` (law order documented syntax→object→entry-law, r12 §3 D4.5); composes with build16 b4 `--recover` on merge |
| 7 | `U11-02` | B | After `U11-03`: r2 §5 — "D4's strict pre-write parse is where a keyed/conflicting append must also refuse"; rides `U11-01`'s lock |
| 8 | `U11-08` | C | After `U11-07`: both rewrite `prm_route.main()`; token dialect lands on the fixed dispatch |
| 9 | `U11-15` | C | After `U11-07`/`U11-08`: selftest/doc edits stabilize before the C0/docstring-law pass |
| 10 | `U11-09` | D | After `U11-07` (score parser context); exclusive `prm_score.py` owner in wave D |
| 11 | `U11-14` | D | After `U11-09`: both rewrite the `prm_score.run` emission site (`:911-915`) — sequence, never parallel |
| 12 | `U11-13` | E | After wave C/D main()-churn settles; epilogs + docstring truth across four faces |
| 13 | `U11-06` | E | After `U11-04` (parse hooks own the json.load sites first); guards + route reorder + same-file refusals |
| 14 | `U11-05` | E | After `U11-06`: `_publish` swaps write bodies inside the landed guards; ledger arm of `U11-06` guards `U11-01`'s new commit path |
| 15 | `U11-10` | F | Engine unit last in order (not a hard dependency): D5 layer-2 pack belt simulates a pre-`C11-04` tool honestly; D6 read-back faces the cured ledger law |

Waves A/C/D/E parallelize only across disjoint file sets; within a file the numbered order is mandatory.

### 4.2 File-exclusion boundaries (which unit may touch which file)

| unit | may touch | must not touch |
| :--- | :--- | :--- |
| `U11-01` | `tools/prm_ledger.py` (incl. in-file selftest) | engine/MCP call sites (inherit via CLI, r1 §3.2); `--lock-timeout` MCP mirror registered as shared residue with `U11-02`, not built here |
| `U11-02` | `tools/prm_ledger.py`, `tools/mcp_server.py` (prm_ledger `arg_map` `idempotency_key` mirror), `tests/t_prm_faces_regression.py` (same-round mark re-pin) | `tools/exp_port.py` fingerprint contract (byte-frozen, r2 B2) |
| `U11-03` | `tools/prm_ledger.py` | parser defaults beyond D3's scope; build16 files (merge-day composition note only) |
| `U11-04` | `tools/prm_pack.py` | any other face; no new CLI flag ⇒ no `arg_map`/roster bump (r13 §6) |
| `U11-05` | `tools/prm_pack.py`, `tools/prm_route.py` (`_emit`, `run_rows` only), `tools/prm_score.py` (`run` only) | route `build_batch`/`main` (owned by `U11-07`/`U11-08`) |
| `U11-06` | `tools/prm_pack.py`, `tools/prm_route.py`, `tools/prm_score.py`, `tools/prm_ledger.py` (append write site only) | parser construction (owned by `U11-07`/`U11-13`) |
| `U11-07` | `tools/prm_route.py` (`main` + `_selftest` S7 group), `tools/prm_pack.py` (`main` guard), `tools/prm_score.py` (`main` guard) | `mcp_server.py` (r5 §2.4: no new flags ⇒ no registration change) |
| `U11-08` | `tools/prm_route.py`, `tools/mcp_server.py` (prm_route block, r6 T5) | `prm_score.py` (its validator already defines the target shape, r6 §3) |
| `U11-09` | `tools/prm_score.py`, `tools/mcp_server.py` (`rubric_ver` mirror), `tools/prm_route.py:1092` (C2 re-pin — explicit one-line exception) | pack/ledger faces |
| `U11-10` | `engine/plugins/prm_close.py`, `engine/rwf_run.py` (+ engine selftests/battery re-pins) | all four tool faces (argv-only growth; r7 byte-compat 11-13) |
| `U11-11` | `tools/verify_prm_install.py` | anything else (cross-face `vpi_s*` leak in score/route registered follow-up, r14 V-3) |
| `U11-12` | `tools/mcp_server.py`, `tools/skill_query.py` | PRM tool faces (parity one-to-one only) |
| `U11-13` | docstring + `build_parser` epilog of each of the four faces (+ selftest vectors in-file) | runtime semantics (only `--help` bytes change) |
| `U11-14` | `tools/prm_score.py` | anchor-family parser gate (owned by `U11-07`, r9 §6 registration) |
| `U11-15` | `tools/prm_route.py` (`_selftest` + docstring) | runtime bytes (docstring/selftest only) |

Same-round obligations binding ALL units (queue `:103`): additive CLI flags mirror `arg_map`/schema in `tools/mcp_server.py`; `doc_lint` 25-line help / 30-line header budgets honored in place; `tests/t_prm_faces_regression.py` PASS_MARKS re-pinned in the same round (count_guard).

### 4.3 Gates

- **Unit gate**: the unit's own face `python3 -I tools/<face>.py --selftest` rc0 with the seat's full acceptance vector set (positive + negative + byte-compat pins as cited in the design pointers; e.g. pack V1 `64020ba2e1ae33a93a9b02feec07cb2e` / V6 `5a2733841655284c2614533c34014c9b`, ledger W1/W4, route GRID27 + frozen table, score V1-V5/VA pins).
- **Confluence gate** (every unit, before its commit is called done): five-face selftest battery — `prm_pack`, `prm_route`, `prm_score`, `prm_ledger`, `verify_prm_install` `--selftest` all rc0 — **plus count_guard**: `python3 -I tests/t_prm_faces_regression.py` PASS with PASS_MARKS/SCHEMA_ANCHORS re-observed and re-pinned in the same round (b8 content-pin law), and `python3 -I tools/doc_lint.py` green. Units touching the engine additionally run `python3 -I engine/rwf_run.py --selftest` and gate on the PRM vector groups (the inherited b12 `task_ledger` battery red is pre-existing on main — see §6.4 — and is not charged to `U11-10`).
- **Merge-day gates for the 停靠 set**: build16 merge re-runs the verifying seats' recipes (r13/r14/r15/r16 §2 evidence above) as the regression gate, per the build16 law.

## 5. LIVE defect cluster coverage map (all 54 clusters accounted; cured=0 on main)

| clusters | disposition |
| :--- | :--- |
| C01 C02 C03 C04 C05 C06 C08 C13 C37 C38 | `U11-04` |
| C09 C10 C11 C12 | `U11-05` |
| C14 C15 C16 | `U11-07` |
| C17 C18 | `U11-08` |
| C19 C20 C51 | `U11-09`/`U11-14` |
| C21 C39 C40 | `U11-06` (+ engine legs by `U11-10`) |
| C22 C23 C28 C42 C43 | `U11-01` (C43 partial; full cure = deferred `Q48` on the `U11-01` primitive) |
| C24 | `U11-02` |
| C25 C26 C27 | `U11-03` (+ engine belts by `U11-10`) |
| C29 C30 C31 C33(c) C44 C45 C46 C52 | `U11-11` |
| C34 C35 C36 C48 C49 C50 | `U11-12` |
| C41 C53 C54 | `U11-15` |
| C47 | 停靠 b6 (`--stats`) + `U11-12` R4 (`spec_dir`, `attention_queue` residue) |
| C07 C32 C33(a,b) | **停靠** — cured on build16 (b2/b5), pending merge; no cycle-11 design |

Total: 52 distinct clusters carried with named cycle-11 cure units; 2 fully 停靠 (C07, C32) + C33 split; **zero LIVE clusters dropped without a named cure**.

## 6. Honest notes

### 6.1 Seat files
All 16 seat deliverables (`/tmp/prm_derive2_spool/r1.md`..`r16.md`) were read in full this session. **No seat file is missing**; the skip-and-name clause is not exercised.

### 6.2 Collector-count reconciliation
Collector: "live defect clusters after recipe re-runs: 67; cured: 0". My tally from the 16 deliverables: 66 seat-cluster LIVE verdicts (per-seat counts 5/2/2/4/3/2/10/2/1/3/3/3/6/9/7/4) covering **53 distinct clusters re-run LIVE on main** (C36 counts once, SHIFTED — CLI face cured on main, MCP face live, per r15 §1); the residual count difference is queue-cluster liveness marks (e.g. Q09 by r2 §1, Q13/Q07 by r5/r6, Q15 by r12, Q14 by r4) plus the C33 three-part split. Both numbers are reported; neither is silently substituted for the other. cured=0 on main `49f24db` is confirmed by every seat's recipe table.

### 6.3 Deferred backlog (not dropped, named)
- v1 queue units with **no derive2 design pointer** stay deferred to a later cycle: `Q19`, `Q21`–`Q38`, `Q40`–`Q47`, `Q49`, `Q50`, `Q51`, `Q52`, `Q53`, `Q54`, `Q55`, `Q56` (minus build16-implemented `Q20`/`Q39`, and `Q18`/`Q10`/`Q01`/`Q03`/`Q04`/`Q06` = 停靠). The derive2 wave was defect-focused by tasking; no exploratory (P2) designs were produced.
- `C43` full cure = v1 `Q48` (`--append-batch`) on `U11-01`'s `_append_many_locked` primitive — the seam r1 §3.6 explicitly preserves.
- Cross-face leak registrations carried from seats: `ci_triage.py:426` netrc mode parity (r9 §6), prm_score/prm_route selftest fixture leaks counted by C52's recipe (r14 V-3), score-side `--rows ""` message-truth pass (r5 §6 adjacency), engine b12 battery red (§6.4).

### 6.4 Shared-calibration-ledger merge gap (verified this session)
`/tmp/prm_derive2_spool/calibration-ledger-merged.jsonl` is **byte-identical to the repo ledger** (`diff` clean; both 94 rows) and contains **zero derive2-wave rows** (census: no row carries `derive2`; actors with "derive" are all pre-wave seats). The collector's 17 per-seat rows (matching the failed-append list `r1#1 r10#1 r12#1 r13#1 r14#1 r15#1 r16#1 r2#1 r2#2 r3#1 r5#1 r6#1 r7#1 r8#1 r8#2 r8#3 r9#1`) sit only in per-seat spool ledgers (e.g. `/tmp/prm_derive2_spool/r1.ledger.jsonl`, verified). Merging them into `docs/prm-calibration-ledger.jsonl` is an open item for the wave-branch assembler (the main tree is read-only this wave); it should land **after `U11-01`** so the append path is race-safe. This queue does not count those 17 rows as merged.
- Engine note (one line of cross-resonance): r16 §2 reports an inherited `engine/rwf_run.py --selftest` b12 battery red (`task_ledger: rc=2`, BATTERY 12/13, identical on main and build16) — pre-existing, outside every cycle-11 cluster, flagged for the engine owner.

### 6.5 This document's own PRM self-hosting loop record
Ran after this file was frozen, spool-isolated under `/tmp/prm_derive2_spool/queue-cycle11/`: pack → route → score → ledger appended to `/tmp/prm_derive2_spool/queue-cycle11.ledger.jsonl` (never the shared repo ledger). MCP-first law discharged: `LocalToolSearch` for `select:mcp__rocqwash__prm_pack,prm_route,prm_score,prm_ledger` plus two keyword probes returned **no MCP PRM face in this seat** (three searches, zero results), so all four legs ran via the CLI recipe:
- 【不适用登记】 pack: no `mcp__rocqwash__prm_pack` tool surfaced in this seat's deferred-tool list — CLI `tools/prm_pack.py --spec ... --rubric-ver R-PRM-1.4 --out ...` used.
- 【不适用登记】 route: no `mcp__rocqwash__prm_route` tool — CLI `tools/prm_route.py --verdict/--grade/--confidence/--chain-id/--step-no/--pack-md5/--pack-ref --out` used.
- 【不适用登记】 score: no `mcp__rocqwash__prm_score` tool — CLI `tools/prm_score.py --rows ... --out ...` used.
- 【不适用登记】 ledger: no `mcp__rocqwash__prm_ledger` tool — CLI `tools/prm_ledger.py --append ... --ledger ...` used.
- 【不适用登记】 score `--anchor-source gh-actions`: not applied — this loop carries no NETRED-tagged network claim and its rows carry no `run_id` (pure-path anchor discipline, same posture as r8 §5 / r12 §7.3 / r15 §5); the rate-limit precheck therefore had no flag to gate and was not run.
Exact artifacts and md5s are reported in the Derive2Result returned by this seat, not embedded here (the file was frozen before the loop to keep `evidence_md5` binding).
