# PRM stale-pending deferral — 2026-12-23 (wave RW-UPG4-20261223, item RL-01)

Status: executed. One pinned deferral pass over the PRM calibration ledger
`docs/prm-calibration-ledger.jsonl`, driven machine-side and landed strictly
through the ledger's own append face (`tools/prm_ledger.py --append`; the file
was never rewritten). This note carries the dated corrections required by
ledger item RL-01 (recon spec `rec4-perf.json` rec4-perf-5, steps S1-S8) and
the acceptance evidence for checks A1-A5.

## 1. What ran

- Seat `impl4-batchD-prm`, batch `RW-UPG4-20261223`, on the wave clone
  `D:/ComplexAnalysis/attn/_rw-upg4-20261223/clone` (branch
  `feat/rw-upg4-20261223`, base `ad6543395e`), execution date 2026-12-23 —
  before the first honest crossing (2026-12-26) and well inside the hard
  deadline (2026-12-29).
- Pinned reference time: `--now 2026-12-30` (spec S1: pinning at 12-30 takes
  the 12-15-ts domain into the cliff batch and leaves the domains whose last
  pending ts sits on 12-17..12-21 a live queue).
- Deferral driver: `../../scripts/deferral_driver_rwupg4.py` (wave workspace,
  outside the clone diff). Stdlib only, zero network, zero floats; it consumes
  the `--stale-pending` payload as machine input and never hand-copies a
  domain name.
- Batch: 173 deferral records, one `--append` call per record (S3); each
  record carries exactly the eight `RECORD_FIELDS` of `tools/prm_ledger.py`
  (`round`, `rubric_ver`, `domain`, `pilot_n`, `metrics`, `verdict`, `actor`,
  `batch`), with `metrics = {deferred: 1, prior_pending_ts: <verbatim prior
  ts>, stale_age_days: <integer>}`, `verdict=pending`, `pilot_n=0`,
  `actor=impl4-batchD-prm`, `batch=RW-UPG4-20261223`, and a family-tagged
  round marker `defer-rwupg4-20261223-<family>`. Integers only; the tool
  stamps the write-time UTC ts.
- Idempotence (S4): the identical second pass produced 173 duplicate-skip
  answers and zero new rows; the ledger md5 is unchanged across the second
  pass (`dc32b93e44c4562f9e1f82845490bef3`), and `git diff --stat` shows
  exactly one file, 173 insertions, no reflow (CRLF append law; the on-disk
  ledger stays LF-only and the C22 trailing-byte seam held: final byte is
  `\n`).

## 2. Corrected crossover curve (dated correction, GAP-[RWUPG4]-[20])

The audit master's disposition dates are superseded by the tool's own
midnight-pin semantics. `stale_face` ages each domain against whole days:
`(now - ts).days >= threshold` (`tools/prm_ledger.py:607-611`), so a domain
whose last pending ts carries a sub-midnight UTC time crosses one calendar
date later than a date-only reading predicts. Re-measured first-hand on
2026-12-23 against the byte-exact 308-row pre-deferral ledger
(`work-prm/ledger-prestate.jsonl`, the current ledger minus the 173 rows of
batch `RW-UPG4-20261223`):

| pinned `--now` | stale_count | reading |
|---|---|---|
| 2026-12-25 | 0 | the audit's "12-25 crossing" does not happen |
| 2026-12-26 | 3 | first honest crossing |
| 2026-12-27 | 13 | |
| 2026-12-28 | 41 | the audit's cohort date; already 131 rows behind |
| 2026-12-29 | 172 | the true cliff |
| 2026-12-30 | 173 | the batch pin (one 12-15-ts domain joins) |

This corrects, as a dated correction: AUDIT-MASTER-20261222.md lines 144 and
182 ("2026-12-25 (12-11 domains) / 2026-12-28 (cohort)") and
SHARED-UPG4-20261223.md line 3/§2 batch D's "12-25 过阈" wording. The
mechanism is recorded in GAP-[RWUPG4]-[20]: the 12-11 cohort carries
sub-midnight ts values (04:01:50Z, 14:08:05Z, 23:43:53Z), and the 131-row
12-14 cohort carries evening stamps, so its whole-day age reaches 14 only on
12-29.

## 3. Deferral versus bulk adjudication: rejection rationale

Bulk adjudication (one real verdict per pending domain) was rejected for this
wave. An honest verdict requires a judge pass over the domain's own round
records against rubric evidence; 191 pending domains cannot be judged at
batch speed without fabricating verdicts, which the constructive red line
forbids. Per-family deferral is the audit's own alternative disposition
("batch processing or per-family deferral, decision before the crossover").
The deferral resets each deferred domain's clock through a fresh pending row
(the tool's state law: the last matching row in file order is the domain's
admission state), makes the queue state explicit, and leaves real
adjudication to the next PRM wave on the five-point chain.

## 4. The batch in numbers

- Rows: 308 → 481 (`--stats`: rows=481, total_domains=256). Row-level verdict
  tally: pending 228 → 401, admitted 66, not-admitted 14 (sum 481). Domain
  admission states after the pass: pending 191, admitted 55, not-admitted 10.
- `--stale-pending --now 2026-12-30` after the pass: `stale_count=0`,
  `pending_total=191` — the queue is explicitly governable, no clock runs
  unaccounted.
- Family histogram of the 173 deferred domains (round markers):
  qasm 56, other 20, prm 22, prm-route 12, prm-evolve 3, prm-review 3, zb 5,
  zt 5, and 13 `d<n>` families (d1/d2/d3/d5/d6/d7/d9/d11/d12/d13/d14/d15/d16,
  mostly 4 domains each; d14/d15 carry 3, d11 carries 1) — 21 distinct round
  markers in total. qasm is the largest family, as measured at recon.
- `rubric_ver=R-PRM-1.2` is the recorded value for the batch. It is the live
  ledger's modal rubric version (111 of 308 pre-state rows). The stale
  domains' last pending rows carry a mixed distribution (R-PRM-1.2 69,
  R-PRM-1.4r1 60, R-PRM-1.4 22, R-PRM-1.0 9, R-PRM-1.3-20261212 8,
  R-PRM-1.3 4, R-PRM-1.4r1-20261213 1 of 173); the next adjudication wave
  re-pins the rubric version per domain when it judges for real. The 12-14
  cohort's pack/route/score batch strings are not reused: every new row
  carries `batch=RW-UPG4-20261223` only (risk R3 of the spec).

## 5. The 18 domains intentionally left fresh

The domains whose last pending ts sits on 12-17..12-21 are not yet stale at
the 12-30 pin (whole-day ages 8-12) and were left out of the batch on
purpose. Their measured crossover dates (first pinned date at which the
pre-state ledger reports them stale) correct the spec's S6(c) date list by
one day each — the same midnight-pin arithmetic class as section 2:

| measured crossover | domains |
|---|---|
| 2027-01-01 | setci-rsi-observation |
| 2027-01-02 | papers-align, setci-rsi-integration |
| 2027-01-03 | SETCI-RSI-FIXUPLOAD-001, SKIRTFIX2-20261219, setci-wash4 |
| 2027-01-04 | SETCI-RSI-DOCREV-001, SETCI-RSI-MACOFF-001, SETCI-RSI-PROMOTE-001, SETCI-RSI-PUSH61-001, SETCI-RSI-QUEUE-001, SETCI-RSI-SEEDX-001, setci-docrev, setci-rsi-docrev-ciset, skill-dual-tree-recon, vmc-pr-audit |
| 2027-01-05 | SETCI-RSI-REPAIR43-001, paper-alignment-set-anchor |

Any run after 2026-12-29 must pin `--now` at the real run date (spec risk
R1); these 18 domains are the next wave's first intake.

## 6. Downstream warning

Deferral rows are pending rows. Any downstream consumer that reads pending as
"not admitted" will see pending rows rise 228 → 401. The wave adds no new
verdict value: the vocabulary stays `(admitted, not-admitted, pending)`
(`tools/prm_ledger.py:154`, GAP-[RWUPG4]-[22]) and the deferral signal is the
`defer-rwupg4-20261223-<family>` round marker plus the integer
`metrics.deferred=1` with the verbatim `prior_pending_ts`. Consumers must
filter on the round marker, not on a verdict literal that does not exist.

## 7. RL-03 companion: the MCP read face is wired (GAP-[RWUPG4]-[21])

The four missing registrations landed in `tools/mcp_server.py` inside the
`prm_ledger` TOOL_SPECS block: `stats` (`--stats`), `stale-pending`
(`--stale-pending`), `threshold-days` (`--threshold-days`), `now` (`--now`),
each with its schema key (booleans, non-negative integer, ISO date or UTC
stamp string), and the face description now points at selftest vectors
V22-V26. Acceptance A4 evidence: the spawned clone server
(`tools/mcp_server.py --home <clone>`, stdio JSON-RPC) lists the four
parameters on the wire in `tools/list`; `tools/call prm_ledger
{"stale-pending": true, "now": "2026-12-30"}` answers exit code 0 with a
payload byte-identical to the CLI stdout line
(`rocqwash-prm-ledger-stale/1`, stale_count=0, pending_total=191,
total_rows=481, now_basis=pinned). `grep -c "stale-pending"
tools/mcp_server.py` = 7. Tool name unchanged, so `EXPECTED_TOOLS` in
`tests/t_mcp_face.py` needed no edit (no per-tool argument freeze exists for
`prm_ledger` in the suite). Three-reading one-number check after the edit:
server `--selftest` roster 83 specs PASS; `tests/t_mcp_face.py` 83
capabilities PASS; `capability_index --mode summary` renders 103 censused
tools with `prm_ledger` at 1 MCP face. Note: until the served home aligns
(GAP-[RWUPG4]-[23]), the session MCP connection keeps serving the older
six-parameter contract; the clone face is the canonical post-S7 shape.
Environment note: on this host the env value `ROCWASH_HOME` does not survive
the spawn hop (the ZB59:21 two-hop case), so the spawn used the `--home`
injection flag — the gate's own declared escape hatch, semantics unchanged.

## 8. N-4 machine-check face consumer leg

`verify/rubric_c4_machine_check.py` (wave file-plan entry U3-6, item N-4)
reads this ledger. After the batch: `--selftest` 29 vectors green; the live
read over the post-deferral ledger returns verdict RED with agreement,
false_green, refusal and baseline_non_regression RED and seeded_negatives
GREEN. The same face over the byte-exact pre-deferral ledger returns the
same verdict pattern (RED) — the RED is the pre-existing calibration state
(adopted rows lacking the sec.S.1 metric readings), not a deferral
regression. The batch's own 173 rows land in the designed no-data bucket
(agreement no-data legs 301 → 474): a pilot_n=0 deferral row carries no
metric readings and is never silently green (sec.S.1). Promotion judgment
stays the calibration line's act in the next PRM wave; this face judges and
never promotes.

## 9. Next wave pointer

Real adjudication of the deferred queue rides the five-point chain with
`domain=RW-UPG4-20261223` and the judge seat as actor (SHARED-UPG4
§5/§8 convention). The 173 deferred domains enter that wave with their
pre-deferral clocks preserved verbatim in `metrics.prior_pending_ts` and
`stale_age_days`; the 18 fresh domains of section 5 cross during
2027-01-01..05 and are the wave's first intake. Whether the vocabulary
gains a typed `deferred` verdict value or a governance key is GAP-[RWUPG4]-[22],
owned by that wave.

## 10. Execution evidence

| check | command (true interpreter, `-I`, offline) | result |
|---|---|---|
| A1 pinned query | `python -I tools/prm_ledger.py --stale-pending --now 2026-12-30 --ledger docs/prm-calibration-ledger.jsonl` | rc 0, stale_count=173, pending_total=191, rows=308, total_rows=308 |
| S3 append | driver `--apply` (one `--append` call per record, 173 calls) | rc 0, appended=173, failures=0 |
| S4 idempotence | driver `--apply` again | rc 0, duplicate_skip=173, appended=0; ledger md5 unchanged (`dc32b93e44c4562f9e1f82845490bef3`); git diff --stat = 1 file, +173 |
| S5 post-state | `--stale-pending --now 2026-12-30` and `--stats` | stale_count=0, pending_total=191; rows=481, tally 401/66/14 |
| A4 MCP parity | spawned clone server, `tools/call prm_ledger {"stale-pending": true, "now": "2026-12-30"}` | exit code 0; payload byte-identical to CLI; four registrations on the wire |
| A4 roster | `--selftest` / `tests/t_mcp_face.py` / `capability_index --mode summary` | 83 specs / 83 capabilities / 103 tool lines, agreeing |
| A5 count faces | `python -I -B tools/count_guard.py --repo .` | red=4, all on tool-count faces owned by other items (shell_gate.py, rsi_state.py sync legs pending in the assembly); no calibration-ledger count exists in count_guard — the ledger append is count-neutral |
| tool selftests | `prm_ledger --selftest`; `t_prm_faces_regression.py` | PASS (26 vectors); PASS (17/17) |
| N-4 face | `rubric_c4_machine_check.py --selftest`; live over pre-state and post-deferral ledgers | 29 vectors PASS; RED both sides, verdict unchanged by the batch |

Wave battery (A6: full suite + Rocq 9.3.0 pinned path + ratchet advisory
GREEN) is the P4 leg judged on the assembled tree by the assembler; this
seat ran the faces its own bytes touch and leaves the full battery to P4.

## 11. Queue re-verification - implB-prm-queue (2026-12-23)

A fresh queue-governance re-read over the landed post-deferral ledger (481
rows, md5 `dc32b93e44c4562f9e1f82845490bef3` unchanged across the pass -
zero new rows: the disposal holds and no bulk adjudication was triggered),
ridden through the canonical spawned-server MCP form
(`tools/mcp_server.py --home <clone>`; driver
`../../work-prm/spawn_queue_read_implB.py`, stdlib only, read-only). The
three-reading one-number check was re-run green before consuming:
`mcp_server.py --selftest` PASS roster 83 specs, `t_mcp_face.py` PASS
(20 probe groups, 83 capabilities, 60 live-call spot checks),
`capability_index --mode summary` renders `prm_ledger` at 1 MCP face.

| pinned `--now` | stale_count | reading |
|---|---|---|
| wall clock 2026-12-23 | 0 | the queue is clean today (no clock value embedded, ages in whole days) |
| 2026-12-25 | 0 | the item's named threshold date passes with zero crossings |
| 2027-01-01 | 1 | first fresh-18 crossing (the section 5 list) |
| 2027-01-06 | 191 | deferral batch (173) expired plus the fresh 18: the whole 191-domain pending queue reads stale by this date |

Every stale-pending payload was byte-identical to a fresh CLI run of the
same query (MCP/CLI parity on all four calls), the four RL-03 registrations
were again exposed on the wire (`tools/list` prm_ledger properties:
append, domain, ledger, now, read, selftest, stale-pending, state, stats,
threshold-days), and the stats face folded 481 rows over 256 domains.
Section 9's next-wave pointer gains a hard horizon from the last pin: real
adjudication of the deferred queue must begin before 2027-01-06, or the
queue reads stale again in full. Evidence: driver rc 0 (SPAWN-QUEUE-READ
DONE), ledger md5 before == after, `git status --porcelain` count unchanged
at 36 paths, ledger tail byte `\n` intact (C22 seam).
