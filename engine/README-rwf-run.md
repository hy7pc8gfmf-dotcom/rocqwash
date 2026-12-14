# README - rwf_run wave runner (open contract)

This README is the open contract of the `rwf-wave/1` wave runner face
(`engine/rwf_run.py`).  Every stage below names its resolution order:
**registered plugin first, built-in fallback second**.  The validator face
(`engine/rwf_spec.py`) owns the spec shape contract and is not restated
here; this file covers execution.  Version ledger: `engine/VERSIONING.md`
(append-only).  Engine discipline: pure stdlib, no network, no build step;
subprocess appears at exactly two sites (gate execution, PRM face
invocation); ASCII filenames; fail-loud with named fields in the two-form
signature.

## Two-form signature and exit codes

    RED <code> field=<dotted-path> :: <human form>     wave red,  exit 1
    FAULT <code> field=<dotted-path> :: <human form>   tool fault, exit 2
    exit 0                                             wave green

Pathology families: `RW-C7-*` contract/shape (spec rejected at intake,
unresolved plugin/carrier/PRM face, unknown ask slot, journal or feedback
row shape), `RW-C9-*` reserved for replay divergences, `RW-E-*` execution
(gate rc mismatch, spawn failure, timeout, PRM face nonzero rc, hook crash
or red verdict), `RW-D-*` discipline (non-ASCII derived filename).  Spec
reds at intake print every rwf_spec RED line verbatim, then one FAULT line
`RW-C7-SPEC-REJECTED`, exit 2 -- the wave cannot start.

## CLI

    python -I engine/rwf_run.py run --spec PATH [--resume JOURNAL]
        [--dry-run] [--engine-dir DIR] [--gate-timeout S]
        [--prm-faces DIR] [--prm-ledger PATH]
    python -I engine/rwf_run.py selftest

Defaults: journal `<engine-dir>/journal/<wave-id>.jsonl`; receipt
`<engine-dir>/receipts/<wave-id>.md`; spool `<engine-dir>/spool/<wave-id>/`;
gate cap 600 s.  `--resume` points at an existing journal to replay and
then append to.  `python -I` matters: the runner imports `rwf_spec`, the
carrier and hook plugins by explicit file path (no `sys.path` use), so an
isolated interpreter is safe on any host.

## Stage contract (order is fixed)

1. **before_intake hooks** -- spec `plugins.before_intake` entries, run
   before validation.  Registry first (`<engine-dir>/plugins/<face>.py`),
   built-in fallback second (`intake-note`); a script-path entry is loaded
   from its path.  A face name resolving to neither is a FAULT
   `RW-C7-PLUGIN-UNRESOLVED` naming the search order.  Hook contract: a
   module-level `HOOK(ctx)` returning `{"verdict": "ok"|"red",
   "note": str}`; a crash is FAULT `RW-E-HOOK-CRASH` naming plugin and
   slot; a red verdict is wave red `RW-C7-HOOK-RED` naming the slot entry.

2. **intake** -- the spec is validated in-process through
   `rwf_spec.validate_file` (never a subprocess; the validator never
   executes gates).  Only a green spec proceeds.  The intake journal row
   hashes the raw spec bytes, `result_ref` `<spec basename>#GREEN`.

3. **journal** -- append-only JSONL; one row per settled step, exactly
   five keys: `step_id`, `kind` (`intake|gate|seat|prm|receipt`),
   `content_sha256`, `result_ref` (`<engine-relative path>#TAG`),
   `ts_kind` (constant `first-local-timestamped-event`).  No wall-clock is
   baked anywhere: a replayable volume carries no volatile values (the
   official engine rejects Date-now-style content; dynamic-workflows
   SKILL.md replay table).  Rows are only appended; a byte-identical row
   is never appended twice; the last row per `step_id` is the current
   settlement.  A foreign row (validator rows with `spec_sha256`, junk) is
   FAULT `RW-C7-JOURNAL-ROW` naming the line: keep validator journals in
   separate files.

4. **resume = replay** -- on start the journal is read into a settled map.
   A step whose fresh content hash equals its settled row is
   **SKIPPED-settled**: gates do not re-run their subprocess, seats do not
   re-consult the carrier, PRM faces are not re-invoked; the settled
   `result_ref` is reused and the receipt reports the honest counts
   (settled rows / skipped-settled / fresh / appended).  Changed content
   (a moved spec generation) runs fresh and appends a new row.  Spool
   evidence of a replayed step may be absent (ephemeral workspace); the
   receipt lists such paths under settled-row notes instead of inventing
   bytes.

5. **gates** -- each gate `cmd` is an argv array run via subprocess with
   stdout and stderr captured into **two separate spool files** (a mixed
   capture once hid a coqchk false negative behind the success stream).
   `capture_stderr` is recorded in the step content; both streams are
   always captured regardless.  `rc == expect_rc` is MATCH; anything else
   is wave red `RW-E-GATE-RCMISMATCH` naming phase, gate, rc, expect_rc
   and the stderr tail.  Spawn failure or cap breach (`--gate-timeout`)
   is FAULT `RW-E-GATE-SPAWN` / `RW-E-GATE-TIMEOUT`; the cap never widens
   silently.  Gate cwd is the spec file's directory.

6. **seats** -- `ask_template` renders `{{slot}}` tokens from a slot map
   that carries **paths and ids only, never file contents**
   (paths-not-contents): `wave.id/version/budget/carrier`, `shared.path`,
   `spec.path/name/sha256`, `journal.path`, `spool.path`, `receipts.dir`,
   `prm.domain/rubric_ver`, `prm.route.path/capture`, plus per-seat `seat.name`,
   `phase.name`, `phase.join`, optional `seat.result_schema_ref`, `seat.owner_file`.
   An unknown token is wave red `RW-C7-ASK-SLOT-UNKNOWN` naming the
   dotted field.  The rendered ask is staged under spool `asks/`.  The
   carrier resolves **registered plugin first**
   (`<engine-dir>/plugins/carrier.py` exposing `CARRIER_NAMES` and
   `run_seat(ctx)`), **built-in fallback second**
   (`<engine-dir>/carriers/dry_run.py`, serving `builtin.std`, `dry-run`,
   `dry_run`); anything else is FAULT `RW-C7-CARRIER-UNRESOLVED`.  The
   built-in dry-run carrier runs no model, no network, no subprocess:
   model seats settle **SKIPPED-honest**, never fabricated executions.
   Mechanical receipts are collected from the spool as `*.receipt.json`
   paths with sha256 (honest empty set when none exist).  `ask_transform`
   hooks sit between rendering and dispatch; `after_route` hooks run once
   after dispatch (built-in fallback `route-logger`).

7. **prm close** -- when `spec.prm.enabled` is true: the three faces
   `prm_pack`, `prm_route`, `prm_ledger` are invoked as
   `python -I <face> ...` subprocesses.  Face resolution order:
   `--prm-faces DIR`, then the registry file
   `<engine-dir>/plugins/prm_faces.json` (logical name to path), else
   FAULT `RW-C7-PRM-FACE-UNRESOLVED` naming the search roots -- an
   enabled PRM that cannot resolve its faces has no honest skip.  The
   pack spec is assembled from the run's own artifacts: evidence pins
   quote real first lines of the journal, gate captures and rendered
   asks with a `resolve` map of logical names, md5 pins carry the same
   digests, `post_deltas` is omitted (a mechanical runner claims no
   advance).  The route call reads a judge verdict from spool
   `prm/judge-verdict.json` when a blind judge produced one; absent a
   judge it routes the honest refusal form
   `--verdict INSUFFICIENT --grade G3 --confidence LOW` (full-audit,
   human reads).  The ledger call appends one eight-field record
   (`round/rubric_ver/domain/pilot_n/metrics/verdict/actor/batch`,
   verdict `pending` -- nothing is admitted mechanically) to
   `--prm-ledger` (default `<engine-dir>/journal/<wave-id>.
   prm-ledger.jsonl`; the engine never writes into a distribution
   package).  A face exiting nonzero is wave red `RW-E-PRM-FACE-RC` with
   the verbatim output tail.  When `prm.enabled` is false the stage is
   skipped and the receipt says exactly that.

8. **feedback law** -- every PRM/MCP face call this runner makes lands
   one feedback row (PRM-FEEDBACK v1.0: nine strict fields `call_point /
   rubric_ver / kind / what / evidence / suggestion / seat / actor /
   batch`; kind from `worked|broken|doc-gap|missing-feature|
   feature-request`; `suggestion` is the only field allowed empty, on a
   worked row).  Rows go to `<engine-dir>/journal/<wave-id>.
   feedback.jsonl`.  The sink resolves registry first
   (`plugins.feedback_sink` entries), built-in fallback (`feedback-jsonl`)
   when the slot is empty -- the law is not optional, an empty slot never
   silently drops rows.

9. **receipt** -- deterministic eight-section markdown to
   `<engine-dir>/receipts/<wave-id>.md`: 1 Intake, 2 Loaded faces and
   modules, 3 Journal and resume (honest counts, every SKIP/FRESH line),
   4 Gates (rc/expect/streams), 5 Seats (dispositions, ask paths+sha),
   6 Mechanical receipts, 7 PRM close, 8 Evidence and not covered (the
   reds, what actually executed, and what stayed unexecuted).  The
   `receipt_adjudicator` hook adjudicates before the receipt counts:
   built-in fallback `receipt-face` requires the eight headings in
   order.  Dry-run receipts are marked `VERDICT=PLAN`.

## Dry-run

`--dry-run` plans and hashes everything (slots, hooks resolved and
shape-checked, carrier and PRM faces resolved) but executes nothing:
no gate subprocess, no carrier dispatch, no PRM face, no hook side
effects, no journal row.  The receipt is written marked PLAN.  A second
dry-run is byte-stable on the volume: still zero rows.

## Registered-plugin surfaces (registry first, built-in fallback)

| Surface | Registry | Built-in fallback |
|---|---|---|
| carrier | `plugins/carrier.py` (`CARRIER_NAMES`, `run_seat`) | `carriers/dry_run.py` |
| before_intake | `plugins/<face>.py` or script path | `intake-note` |
| after_route | `plugins/<face>.py` or script path | `route-logger` |
| ask_transform | `plugins/<face>.py` or script path | `ask-identity` |
| receipt_adjudicator | `plugins/<face>.py` or script path | `receipt-face` |
| feedback_sink | `plugins/<face>.py` or script path | `feedback-jsonl` (runs even on an empty slot) |
| PRM faces | `plugins/prm_faces.json` registry | `--prm-faces DIR` (no silent default; fail-loud) |

## Write scope and contract sources

The runner writes only under its engine dir: `journal/`, `receipts/`,
`spool/`.  Passing `--prm-ledger` at a caller-owned path is the caller's
decision.  Contract sources consulted for this face: the official engine
contract (dynamic-workflows SKILL.md resume/replay/journal semantics,
patterns.md journal chain resume line 727 -- contract mirrored, no
implementation copied), the PRM release package faces CLI contract
(`prm_pack` strict top-level keys and pins, `prm_route` deterministic
routing table with INSUFFICIENT=full-audit refusal, `prm_ledger`
eight-field rc-9 strict rows) and PRM-FEEDBACK v1.0 nine-field row
schema.  Version ledger: `engine/VERSIONING.md`.
- `rwf_run selftest`（或 --selftest）：12/12 spec 向量＋8/8 runner 向量 rc0
