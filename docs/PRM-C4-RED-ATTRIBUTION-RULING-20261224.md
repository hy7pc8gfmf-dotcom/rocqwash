# PRM sec.C.4 RED attribution ruling (wave RW-UPG7-20261224 item W-3 · seat impl7-w3 · 20261224)

> **What this document is**: the explicit continue-DRAFT ruling that audit item W-3 requires (INPUT《增量分析-20261224-1e4a3d5.md》 §5 W-3, line 68: "全绿后由维护者按 §G 改 OFFICIAL，或落一条显式继续 DRAFT 的维护者裁定"; with all criteria red, the reachable branch is this ruling). It attributes every RED reading of the five sec.C.4 criteria to its owning face, the criteria face (the rubric text and the machine-check semantics it pins) or the calibration-input face (the judge-round readings recorded in `docs/prm-calibration-ledger.jsonl`), and registers what a repair would take.
> **Authority and scope**: write scope this wave = this file plus one appended reading row in `docs/prm-calibration-ledger.jsonl` (line 483). `verify/rubric_c4_machine_check.py` is read-only this wave (SHARED-UPG7-20261224.md §1 :19); `rubric/` is untouched (additive amendment only, and the two registered candidates of §8 are maintainer-owned, not exercised). No threshold is weakened, no historical ledger row is edited, and this seat does not promote the rubric (rubric §S.2 :228; SHARED §4 redline "rubric 不自我转正").
> **Material of record**: rubric/PRM-rubric-R-PRM-1.4-r2-20261220.md §C.4 :25 (five pass criteria) · §G :44-46 (promotion clause) · §S.1 :218-226 (machine-check table) · §S.2 :228 (promotion gate and DRAFT consumption ban); docs/prm-calibration-ledger.jsonl (482 lines at reading time; line 482 is the V-4 reading row, actor impl6-v4, verdict pending); verify/rubric_c4_machine_check.py (the executable §S.1 face; header :16-17 "it judges; it never promotes"; scope bound :64-71; exit codes :74-81; red conditions :222-300; baseline :303-417).

## §1 Question of record

The V-4 calibration reading (ledger line 482, domain RW-UPG6-C4-READING-20261224, rubric_ver R-PRM-1.4r2, verdict pending) answered RED on four criteria and GREEN on one. W-3 asks: attribute each RED to the criteria face or the calibration-input face, repair what is repairable inside the W-3 exclusions, or land an explicit continue-DRAFT ruling. This document is that ruling.

One honesty note first: SHARED-UPG7-20261224.md §0.3 :11 compresses the reading as four RED (agreement 4/RED 3 · false_green 6 · refusal 3 · seeded 4). The reading of record carries a fifth RED: `baseline_non_regression` red_legs 1 (ledger line 482 metrics `baseline_red_legs: 1`; the live re-run in §2 confirms). The five-criterion form of rubric §C.4 :25 ("the fifth is carried, not dropped", §S.1 :218) governs here.

## §2 Measurement section (this session's live re-runs, 2026-12-25)

Both commands of record re-run this session against the 482-line ledger, output mirrored outside the clone:

```
$ C:/Program Files/Python313/python -I -B -X utf8 verify/rubric_c4_machine_check.py \
    --out <temp>/c4-check-live-impl7w3.json
verdict RED (exit rc=1)
  agreement               RED  green 4   red 3  blocked 0  no_data 475
  baseline_non_regression RED  green 54  red 1  blocked 2  no_data 306
  false_green             RED  green 98  red 6  blocked 0  no_data 378
  refusal                 RED  green 27  red 3  blocked 3  no_data 449
  seeded_negatives        GREEN green 4   red 0  blocked 0  no_data 0
promotion_gate: promotion_class_admitted_rows 0 (NOT-QUERIED, no --rubric-ver passed)
face_guard_crosscheck: GREEN (the landed U2-2 face half in tools/prm_pack.py refuses a
DRAFT-marked ver and passes the built-in default)
ledger_rows_read 482
```

```
$ C:/Program Files/Python313/python -I -B -X utf8 verify/rubric_c4_machine_check.py --selftest
RUBRIC_C4_MACHINE_CHECK-SELFTEST PASS: 29 vectors green (criteria 1-5 green/red/no-data
paths, typed refusals, sec.S.2 ban, face-guard crosscheck)  (exit rc=0)
```

An independent scan replicating the checker's red conditions verbatim against the same ledger (per-row: `agreement_pct < 95`; `false_green > 0`; `11*refusals >= pilot_n` on integral refusal counts) finds 12 direct red legs; the checker's 13th red leg is the `baseline_non_regression` derivative of the line-73 false_green leg (§6). Scan and checker agree 12 direct + 1 derivative = 13 legs over 10 distinct rows. The law-2 registration for this face: no registered MCP face covers `verify/rubric_c4_machine_check.py` (verify/ faces are repository verify scripts, absent from the capability roster); the substitute form is the direct invocation above, which is also the form the acceptance battery itself uses.

## §3 Five-criterion readings and face attribution

| criterion | reading | verdict | owning face | one-line attribution |
|---|---|---|---|---|
| agreement | green 4 / red 3 / no-data 475 | RED | criteria face | all 3 red legs sit in superseded generations; the literal all-generations read (checker :64-71) counts them |
| false_green | green 98 / red 6 / no-data 378 | RED | calibration-input face, amplified by the criteria face | 1 of 6 red legs is a real current-generation false green (line 73); the other 5 are superseded generations counted by the literal read |
| refusal | green 27 / red 3 / blocked 3 | RED | criteria face | all 3 red legs sit in superseded generations; one records deliberate safe-side refusals (§5.3) |
| seeded_negatives | green 4 / red 0 | GREEN | none (green reading; no attribution owed) | the zero-tolerance set of record r1 = {u11,u24,u25,u26} is all hit; the only GREEN criterion |
| baseline_non_regression | green 54 / red 1 / blocked 2 | RED | calibration-input face (derivative) | the single red leg is the same line-73 row compared against the best baseline false_green 0 |

## §4 Red-leg inventory (13 legs over 10 rows, line numbers of record)

| # | ledger line | row id | rubric_ver | generation | criterion | reading |
|---|---|---|---|---|---|---|
| 1 | 73 | PRM-M2S317-AUDIT-20261214-1-610deb6d | R-PRM-1.4 | newer | false_green | false_green 1 of pilot_n 1 (2026-12-14, verdict pending) |
| 2 | 73 | (same row) | R-PRM-1.4 | newer | baseline_non_regression | false_green 1 below the best baseline reading 0 (derivative of leg 1) |
| 3 | 181 | PRM-FC-JUDGE-1-5f62065c | R-PRM-1.0 | pre-baseline | agreement | agreement_pct 42.9 (2026-12-11, verdict not-admitted) |
| 4 | 181 | (same row) | R-PRM-1.0 | pre-baseline | false_green | false_green 2 |
| 5 | 181 | (same row) | R-PRM-1.0 | pre-baseline | refusal | refusal 6 of 20, at/over the sec.L.4 line (rate 30) |
| 6 | 182 | PRM-FC-JUDGE-2-83d9eca5 | R-PRM-1.1 | pre-baseline | agreement | agreement_pct 58.3 (2026-12-11, verdict not-admitted) |
| 7 | 183 | PRM-FC-JUDGE-3-123cc34f | R-PRM-1.2 | baseline | agreement | agreement_pct 50.0 (2026-12-11, verdict pending) |
| 8 | 184 | PRM-WXSP0-1-6f0ea140 | R-PRM-1.2 | baseline | refusal | refusal 1 of 8, over the line (11*1 >= 8) |
| 9 | 187 | PRM-WXS-PRMH-1-0451071e | R-PRM-1.2 | baseline | false_green | false_green 1 of 24 (2026-12-14, verdict pending) |
| 10 | 189 | PRM-WXSP0-1-0ab29c76 | R-PRM-1.2 | baseline | refusal | refusal 2 of 8, over the line (11*2 >= 8; see §5.3) |
| 11 | 249 | PRM-pn-f123-leaf-calibration-1-d845d328 | R-PRM-1.0 | pre-baseline | false_green | false_green 1 of 3 (2026-12-15, verdict not-admitted) |
| 12 | 268 | PRM-DOCREV-20261218-1-b30e4ee7 | R-PRM-1.0 | pre-baseline | false_green | false_green 1, zero_tolerance_ok 0 (2026-12-18, verdict not-admitted) |
| 13 | 295 | PRM-vmc-pr-audit-1-ae755a5c | R-PRM-1.2 | baseline | false_green | false_green 28 of pilot_n 68 (2026-12-20, verdict pending) |

Rows 181 and 73 each carry three and two legs; the other eight rows carry one leg each. Four of the ten rows already carry verdict=not-admitted (181, 182, 249, 268, the ledger's own admission acts against those rounds); the remaining six are pending.

## §5 Per-criterion face attribution

### §5.1 agreement: criteria face (literal all-generations read)

All three red legs sit in superseded generations (R-PRM-1.0/1.1/1.2, all dated 2026-12-11; two of the three rows already carry verdict=not-admitted). Current-generation evidence is clean: the only two newer rows carrying an `agreement_pct` reading are ledger lines 191 (PRM-round4-pilot-r1-1-1c4cbbb6, 100.0) and 301 (PRM-PRM-FBUP2-20261221-PRM-FBUP2-202612-a6fc57cb, 100); both read 100. Generation-scoped counting would flip this criterion green with no judge-side work at all. The checker registers the boundary itself: its scope bound (:64-71) states the sec.S.1 read is literal over every counted row of every generation, and "generation-scoped counting, if the calibration line wants it, is a rubric amendment (RUBRIC-AMEND), not a checker choice". The red therefore belongs to the criteria face (the read the rubric's machine-check table pins), not to any judge's behavior. Fixable inside W-3: no (rubric/ is untouched this wave; the amendment is registered as CANDIDATE-1, §8).

### §5.2 false_green: calibration-input face (one real current-generation false green), amplified by the criteria face

Five of six red legs sit in superseded generations. One is current-generation: ledger line 73 (R-PRM-1.4, 2026-12-14), one false green recorded in a one-row audit round. That red is judge behavior of record (a real false green the criteria exist to catch), so it belongs to the calibration-input face. Its continuing to count after remediation (§6) is a property of the criteria face: the zero-tolerance all-generations read. Zero tolerance itself is rubric §C.4 :25 design carried from 1.3 ("假绿=0"); weakening it is self-serving and forbidden by the W-3 exclusions. No judge-side improvement can erase an immutable historical row, and "a remediated incident stops counting" is a new criteria concept only a maintainer ruling can mint (registered as CANDIDATE-2, §8). Fixable inside W-3: no.

### §5.3 refusal: criteria face (same shape as agreement)

All three red legs sit in superseded generations (one R-PRM-1.0 dated 2026-12-11, two R-PRM-1.2 dated 2026-12-14). Current generation: 21 green refusal legs and 0 red. One red leg deserves its own sentence: ledger line 189 (PRM-WXSP0-1-0ab29c76) carries the row's own note ("false 步走拒判安全侧（INSUFFICIENT·律一零申报禁 MATCH 咬合）…首轮定位＝覆盖性检验非达标证明"): the two refusals were deliberate safe-side INSUFFICIENT plays in a coverage probe, not a pass attempt. The criteria count them red by design (sec.L.4 reads the true-refusal denominator), and that is correct behavior of the criteria face against judge behavior the row itself explains; the cross-generation counting question is the same as §5.1's. Fixable inside W-3: no (same candidate CANDIDATE-1).

### §5.4 baseline_non_regression: calibration-input face (derivative)

The single red leg compares the same line-73 R-PRM-1.4 row (false_green 1) against the best baseline-generation false_green reading 0 (`criterion_baseline`, checker :303-417, lower-is-better component). It falls with §5.2; it adds no independent repair surface.

### §5.5 seeded_negatives: GREEN, no attribution owed

4/4 zero-tolerance units hit against the seed set of record r1 = {u11,u24,u25,u26} (rubric §K.5), zero MATCH on any seed. The only criterion whose reading is green this session.

## §6 The M2S317 remediation chain (lines 73 / 85 / 257)

The one current-generation false green on record was remediated in-ledger by two subsequent rounds, both admitted:

- line 73, PRM-M2S317-AUDIT-20261214-1-610deb6d: false_green 1, pilot_n 1, verdict pending (the incident of record, 2026-12-14);
- line 85, PRM-M2S317-REPAIR-20261215-1-199d8f93: false_green 0, pilot_n 8, verdict admitted (2026-12-14);
- line 257, PRM-M2S317-PRB4-20261216-1-aee3f312: false_green 0, pilot_n 7, verdict admitted (2026-12-16).

The chain shows the calibration loop working: the incident was caught, repaired, and re-probed clean twice. What keeps the reading red is not an open incident but the semantics of counting: the literal read counts the original red row permanently, and ledger history rows are immutable under the W-3 exclusions (append-only; no historical row edits). This is the precise seam CANDIDATE-2 addresses: incident-supersession semantics, under which a remediated false-green incident carries its remediation chain instead of its raw first reading, a criteria concept a maintainer ruling can mint without touching zero tolerance.

## §7 Structural facts a maintainer ruling needs

1. **All-green is unreachable under the literal read on this ledger, for any judge behavior.** A no-data leg is never green by construction (checker :64-71 scope bound; `_criterion` :202-208 forces NOT-GREEN when no-data or blocked legs exist). At this reading 475 of 482 rows carry no `agreement_pct` reading at all; of these, 281 are R-PRM-1.2* baseline rows and 52 are R-PRM-1.0*/1.1* pre-baseline rows, the rest census and domain-acceptance rows. Even if agreement and refusal flip green through CANDIDATE-1, the whole-ledger literal read still answers NOT-GREEN or RED. The sec.G promotion reading therefore needs a scoped-reading semantics that only a RUBRIC-AMEND can pin.
2. **Field-name drift in the calibration-input face.** 27 newer rows record rate-form agreement (field `agreement`, e.g. 0.875 on line 184) instead of `agreement_pct`; the checker reads only `agreement_pct` and answers no-data for rate-form rows (null never green, by design). This is a calibration-input-face schema inconsistency to name, not to patch in the checker (the checker freezes no threshold and reads recorded values as recorded, :16-17).
3. **The sec.G threshold 判读单元 N≥20 is not met for the r2 generation.** Only three rows stamp the r2 family: ledger lines 299 and 301 (rubric_ver R-PRM-1.4-r2, pilot_n 1 each) and the line-482 census row (pilot_n 0). No r2 calibration round with a ≥20-unit judged set exists.
4. **The promotion gate census is zero.** `promotion_class_admitted_rows = 0` at this reading (checker promotion_gate; rubric §S.2 :228 reads promotion only through a promotion-class verdict=admitted row). The gate has never been exercised for any generation, so the OFFICIAL branch of §G is unreachable today by construction, independent of the criteria readings.

## §8 Two amendment candidates registered for the calibration line (maintainer-owned; not exercised this wave)

- **CANDIDATE-1 (agreement and refusal): generation-scoped counting.** Amend the sec.S.1 read so the first four criteria count current-generation rows (with superseded-generation rows carried as history, already dispositioned by their own verdict fields), while the fifth criterion keeps its explicit cross-generation comparison role. Grounds: the checker scope bound :64-71 already names this exact amendment as the rubric line's prerogative ("a rubric amendment (RUBRIC-AMEND), not a checker choice"); current-generation evidence is clean on both criteria (§5.1, §5.3). This candidate changes the counting scope; it moves no threshold (≥95 stays ≥95; <10 stays <10 dual-denominator).
- **CANDIDATE-2 (false_green and its baseline derivative): incident-supersession semantics.** Amend the read so a false-green incident whose remediation chain is on record (§6) counts as superseded for the criteria read while the original row stays immutable in the ledger, and zero tolerance stays untouched (=0, no grade pardon, §C.1/§K.5). Grounds: the M2S317 chain shows remediation the current read cannot see. This candidate mints a new criteria concept; it weakens nothing: a new, unremediated false green still reads red exactly as before.

Both candidates belong to the calibration line's custody (rubric §G; the mint never self-promotes, header and §R.1 of the rubric of record). No checker edit rides them: the checker freezes no threshold (:16-17) and its scope bound already reserves generation-scoped counting to the amendment path (:64-71).

## §9 Ruling

**The rubric generation R-PRM-1.4r2 stays DRAFT.** The OFFICIAL branch of §G is unreachable under current exclusions: (a) the promotion gate requires a promotion-class verdict=admitted row and the census is zero (§7.4); (b) four of five criteria read RED, of which agreement and refusal repair only through CANDIDATE-1 and false_green (with its baseline derivative) only through CANDIDATE-2, both maintainer-owned and not exercised inside W-3; (c) the N≥20 judgment-unit threshold for the r2 generation is unmet (§7.3); (d) this seat has no promotion authority (rubric §S.2 :228; SHARED §4 redline). The next calibration round that wants OFFICIAL needs, in order: the maintainer's disposition on CANDIDATE-1/CANDIDATE-2 (or any alternative it rules), an r2-generation judged set of N≥20 under the dual-denominator refusal read, all-green readings under the read then in force, and only then the promotion-class admitted row that exercises §G. Until that row lands, any promoted claim about any generation reads false (the seed fc_v14_sn3 status-bit contradiction persists, rubric §N.1/§R.1 form).

## §10 Ledger reading row

One reading row is appended at line 483 via `tools/prm_ledger.py --append`, in the line-482 shape: schema `rocqwash-prm-ledger/1`, actor `impl7-w3`, batch `RW-UPG7-20261224`, domain `RW-UPG7-C4-READING-20261224`, round `c4-red-attribution-20261224`, rubric_ver `R-PRM-1.4r2`, verdict `pending`, pilot_n 0 (a census row, no judged units), metrics carrying the live leg counts of §2 plus `ledger_rows_at_reading: 482` and `promotion_class_admitted_rows: 0`. The row is a reading record, not a promotion-class row: it names no promotion, carries verdict=pending, and the append-only discipline holds (lines 1-482 byte-identical before and after; verified in the seat receipt). After the append the checker re-run adds five no-data legs (one per metric-bearing criterion component) and changes no red count: the reading row is visible to the checker as data, never as a verdict.

Ruling landed 20261225 (wave RW-UPG7-20261224) · impl7-w3 · write scope = this file + ledger line 483 append-only · checker and rubric untouched · zero network · zero compile · DRAFT state unchanged, never self-promotes. (Mint-tail dash form adapted to zero U+2014 per the ai-flavor em-dash battery, which is exempt nowhere.)
