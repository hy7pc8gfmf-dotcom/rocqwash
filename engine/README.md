# engine -- the openness contract (master copy)

This file is THE openness contract of the engine tree (`engine/`): what a
wave is, which stages run in which order, where plugins plug in, what a
carrier must implement, what the journal promises, and what this engine
honestly does not do.  Every stage below names its resolution order:
**registered plugin first, built-in fallback second**.  Sibling contract
faces: `README-rwf-run.md` (runner execution contract), `carriers/README.md`
(carrier-side master), `plugins/README.md` (plugin-registry master),
`rwf_spec.py` module docstring (spec-shape master), `VERSIONING.md`
(append-only face ledger), `docs/REPLICATION-MAP.md` (replication
alignment table).  When faces disagree, the newer module docstring wins
and both files are amended in the same change (the rule of
`carriers/README.md:42-44`, generalised).

## 0. Engine discipline (the non-negotiables)

- Pure stdlib; zero third-party dependency; zero network.
- `subprocess` at exactly two sites in the runner: gate execution
  (`rwf_run.py:572-578`) and PRM face invocation (`rwf_run.py:708-711`);
  one site in `plugins/prm_close.py` (face invocation, argv arrays);
  zero everywhere else (the registry loads in-process, both carriers and
  both coordination faces spawn nothing).
- Fail-loud with the two-form signature and named dotted fields:
  `RED <code> field=<dotted-path> :: <human form>` (wave red, rc 1) and
  `FAULT ...` (tool fault, rc 2); rc 0 green
  (`rwf_run.py:154-178`, `rwf_run.py:90-97`; `rwf_spec.py:135-140`,
  `rwf_spec.py:160-170`).  Faults never masquerade as artifact reds.
- ASCII filenames: `owner_file` basenames (`rwf_spec.py:334-341`), the
  receipt path (`rwf_run.py:933-941`), spool packet names
  (`dry_run.py:63-64`, `dry_run.py:375-378`), plugin script paths
  (`registry.py:41`).
- Every face ships a `selftest` whose exit code is 0 iff every vector
  passes; rc0 is the delivery gate for every change
  (`carriers/README.md:186-188`).  Battery and verdicts: section 8.
- Journals and ledgers are append-only (section 4); a byte-identical row
  is never appended twice.
- No clock in the logic: rows carry `ts_kind` KIND tokens, never
  wall-clock values (`rwf_run.py:52-56`, `rwf_run.py:123`;
  `task_ledger.py:31-37`).
- Change discipline: back up before editing an existing file
  (`cp <file> <file>.bak-pre-<version>-<date>`); this wave's companions
  are tagged `.bak-pre-v01-20261212` (`carriers/README.md:178-185`).

## 1. Stage x plugin-slot map (registry first, built-in fallback)

| stage | plugin slot | when it runs | resolution (first -> fallback) | registered now | built-in fallback |
|---|---|---|---|---|---|
| intake | `before_intake` | before spec validation (`rwf_run.py:980-986`) | `plugins/<face>.py` -> script path -> builtin | `task_intake.py` (`registry.json:4`) | `intake-note` (`rwf_run.py:460-461`) |
| intake | -- (validator) | in-process `validate_file`, never a subprocess (`rwf_run.py:988-992`) | no slot; the validator face owns it | -- | -- |
| gates | -- (no slot) | argv subprocess per declared gate (`rwf_run.py:1041-1101`) | no slot; gates are declared in the spec and run by the runner | -- | -- |
| dispatch | `ask_transform` | between ask rendering and carrier dispatch, per seat (`rwf_run.py:1157-1170`) | `plugins/<face>.py` -> script path -> builtin | (empty) | `ask-identity` (`rwf_run.py:462-463`) |
| dispatch | carrier | after rendering; the carrier gets one seat at a time (`rwf_run.py:1178`) | `plugins/carrier.py` -> `carriers/dry_run.py` (`rwf_run.py:539-556`) | (no carrier.py shipped) | `builtin.std` / `dry-run` / `dry_run` (`dry_run.py:179`) |
| dispatch | `after_route` | once after all seats dispatched (`rwf_run.py:1195-1199`) | `plugins/<face>.py` -> script path -> builtin | (empty) | `route-logger` (`rwf_run.py:394-400`) |
| adjudicate | `receipt_adjudicator` | before the receipt counts as counted (`rwf_run.py:1339-1349`) | `plugins/<face>.py` -> script path -> builtin | `prm_close.py` (`registry.json:7`) | `receipt-face` (`rwf_run.py:403-411`) |
| feedback | `feedback_sink` | at PRM close, for every face call made (`rwf_run.py:1313-1328`) | `plugins/<face>.py` -> script path -> builtin | (empty) | `feedback-jsonl` -- runs even on an empty slot (`rwf_run.py:1320-1328`) |

Current registration state is `plugins/registry.json` (kind
`rwf-plugins/1`): `before_intake: ["task_intake.py"]`,
`receipt_adjudicator: ["prm_close.py"]`, the other three slots empty -- the
engine is fully usable with no plugin registered, every stage runs its
built-in (`plugins/README.md:31-35`).

Hook contract (uniform across all five slots): the module exposes a
module-level `HOOK(ctx)` returning `{"verdict": "ok"|"red", "note": str}`
(`rwf_run.py:501-530`).  A face name resolves registry first
(`engine/plugins/<face>.py`), then the builtin table; a name resolving to
neither is FAULT `RW-C7-PLUGIN-UNRESOLVED` naming the search order
(`rwf_run.py:496-500`).  A plugin crash is FAULT `RW-E-HOOK-CRASH` naming
plugin and slot (`rwf_run.py:515-518`); a red verdict is wave red
`RW-C7-HOOK-RED` naming the slot entry (`rwf_run.py:527-530`).  Script
plugins under the registry face use the `run(context) -> dict` protocol
instead (`registry.py:43-50`).  Every hook note records its provenance
(`registry|script|builtin`): a silent fallback is a false green and is
forbidden (`plugins/README.md:58-63`; `rwf_run.py:486-527`).

The dry-run plan resolves and shape-checks every hook without invoking it
(`rwf_run.py:507-510`): planning pays no side effects.

## 2. Carrier contract (how to add a third carrier)

A carrier serves a wave's seats without the runner knowing anything about
how.  One module carries BOTH binding surfaces (`dry_run.py:5-35`):

1. The carrier contract every third-party carrier implements:

       load(context)    -> dispatch packets (list of dicts, pure)
       collect(context) -> receipts        (list of dicts)

   `load` is the plan, `collect` is the sweep; full shapes in the module
   docstring (`dry_run.py:37-117`), the master copy of the openness
   claims is `carriers/README.md:17-45`.

2. The runner binding consumed by `rwf_run._resolve_carrier`
   (`rwf_run.py:539-556`, called at `rwf_run.py:1037`):

       CARRIER_NAMES = ("...", ...)   # face names this module serves
       def run_seat(entry):           # entry: {"seat.name", "phase.name",
                                      #        "ask_path", "ask_sha256"}
           return {"disposition": str, "model_seat": bool,
                   "receipt": path-or-None, "note": str}

   `run_seat` never raises: a malformed entry settles `skipped-honest`
   with the complaint in `note` (`dry_run.py:558-589`).  Disposition
   vocabulary is honest: `executed` means the seat's receipt exists;
   `skipped-honest` means not executed and WHY
   (`carriers/README.md:75-80`).

Resolution order: registered plugin first (`engine/plugins/carrier.py`
exposing `CARRIER_NAMES`), built-in fallback second
(`engine/carriers/dry_run.py`, serving `builtin.std`, `dry-run`,
`dry_run`), anything else FAULT `RW-C7-CARRIER-UNRESOLVED`
(`rwf_run.py:539-556`).

To add a third carrier (master copy `carriers/README.md:141-160`):

1. Write one Python file in `engine/carriers/` (pure stdlib, ASCII
   filenames) exposing `load`, `collect`, `run_selftest`, plus the runner
   binding `CARRIER_NAMES` + `run_seat`.
2. Point a wave at it: register the file as `plugins/carrier.py`
   (registered-plugin-first; creating that file overrides the built-in
   binding without touching the runner), and set `wave.carrier` in the
   spec to one of your `CARRIER_NAMES`.  Relying on the built-in fallback
   slot instead admits only `dry_run` today; a second built-in face means
   extending the fallback chain in the runner -- the one change this
   contract does not claim to avoid; registry admission avoids it
   (`carriers/README.md:146-154`).
3. Deliver: `run_selftest` rc0, then `python -I engine/rwf_spec.py
   validate <spec.json>` green, then hand the spec to the runner.
4. Never edit `rwf_run.py`, `rwf_spec.py`, or `plugins/registry.py` to
   admit a carrier; if that seems needed, it is a contract gap -- record
   it and take it to the runner seat (`carriers/README.md:158-160`).

Shared spool contract (`dry_run.py:50-80`, `carriers/README.md:82-101`):
one top-level `*.json` file = one seat receipt packet with the exact key
set `{"seat", "state", "evidence"}`, `state` in
`PASS|FAIL|SKIPPED-honest` (`dry_run.py:191`); name families
`*.receipt.json` (mechanical receipts, harvested by the runner,
`rwf_run.py:620-631`), `skip-<seat>-<sha12>.json` (content-addressed
honest skips, never overwritten on conflict,
`dry_run.py:484-498`), `_collect_ledger.jsonl` (the poller's ingest
ledger, invisible to every packet reader,
`receipt_collect.py:60-78`).  Built-in faces today: `dry_run` (the
no-model carrier: model seats marked SKIPPED-honest, mechanical receipts
read from the spool, executes nothing) and `receipt_collect` (the spool
poller: landed -> `executed`, not landed -> `skipped-honest`, never a
fabricated receipt, `receipt_collect.py:26-36`).

Honest boundary: a carrier that actually consults a model session is
pluggable through exactly this contract and ships not (section 7).

## 3. Spec schema summary (rwf-wave/1)

A wave spec is one JSON object with EXACTLY six top-level keys; missing
and unknown keys are both red, strict shape (`rwf_spec.py:190`,
`rwf_spec.py:267-276`):

    wave     { id: ^[a-z0-9][a-z0-9._-]*$, version: non-empty,
               budget: finite number > 0, carrier: non-empty }
    shared   non-empty path string, or null
    phases   [ phase... ]  (>= 1; a wave is its phase graph)
    plugins  { before_intake, after_route, ask_transform,
               receipt_adjudicator, feedback_sink }   (five fixed slots,
               each a possibly-empty array)
    prm      { enabled: bool, rubric_ver: ^R-PRM-[0-9]+\.[0-9]+$,
               domain: non-empty }
    holes    [ { name, type }... ]

    phase = { name, seats[], gates[], join: "all"|"seq" }
      ("all" = barrier for every seat result; "seq" = ordered pipeline
       hand-off.  Duplicate phase names are NOT red: the official engine
       collapses same-name markers into one node -- `rwf_spec.py:37-40`,
       mirrored from SKILL.md:473.)
    seat  = { name (unique across the whole wave), ask_template
              (no volatile values), result_schema_ref?, owner_file?
              (ASCII basename) }
    gate  = { name, cmd (argv ARRAY, never a shell string), expect_rc
              (int 0..255 -- a nonzero exit code is a value the gate
              declares), capture_stderr (bool) }
    hole  = { name, type }  (user-fill slots a resume replays and an
              amend revises)

Rule -> code table R1-R6 and the volatile-value screen (timestamp /
run-id / counter families, lexical and conservative:
`rwf_spec.py:207-212`) are documented in the validator
(`rwf_spec.py:94-119`).  Plugin entries are face names
(`^[a-z][a-z0-9_-]*$`) or existing script paths checked on disk at
intake (`rwf_spec.py:404-439`).  Malformed spec bytes are a red
(`PH-C7-JSONPARSE`, the artifact failed), not a fault
(`rwf_spec.py:168-170`, `rwf_spec.py:577-578`).

**Pointer**: the `rwf_spec.py` module docstring (`rwf_spec.py:10-170`)
is the master copy of the spec schema; this section only summarizes.

## 4. Journal and resume semantics

Runner journal: `<engine-dir>/journal/<wave-id>.jsonl` (or `--resume
PATH`, `rwf_run.py:996-997`, `rwf_run.py:1841-1843`).  One row per
settled step, exactly five keys, all non-empty strings
(`rwf_run.py:45-60`, `rwf_run.py:124`):

    {"step_id": ..., "kind": "intake"|"gate"|"seat"|"prm"|"receipt",
     "content_sha256": <hex of the step's deterministic content bytes>,
     "result_ref": "<engine-relative path>#<TAG>",
     "ts_kind": "first-local-timestamped-event"}

`ts_kind` is a constant: no wall-clock is baked anywhere -- a replayable
volume carries no volatile values (`rwf_run.py:52-56`).  Append-only
rules: rows are only ever appended; a byte-identical row is never
appended twice (`rwf_run.py:299-313`); the last row per `step_id` is the
current settlement (`rwf_run.py:291-296`); a foreign row (validator
rows, junk) is FAULT `RW-C7-JOURNAL-ROW` named by line -- keep validator
journals in separate files (`rwf_run.py:251-288`).

**Resume = replay of settled steps.**  On start the journal is read into
a settled map.  A step whose fresh deterministic content hash equals its
settled row is SKIPPED-settled: the gate does not re-pay its subprocess,
the carrier is not re-consulted, the PRM face is not re-invoked; the
settled `result_ref` is reused (`rwf_run.py:330-355`; gate replay
`rwf_run.py:1059-1079`; seat replay `rwf_run.py:1136-1151`; PRM replay
`rwf_run.py:1266-1283`).  Changed content (a moved spec generation) runs
fresh and appends a new row.  The receipt reports the honest counts --
settled rows / skipped-settled / fresh / appended
(`rwf_run.py:827-843`) -- and lists settled evidence missing on disk
instead of inventing bytes (`rwf_run.py:925-927`).  A dry-run plans and
hashes everything, executes nothing, appends nothing, and a repeated
dry-run stays side-effect free on the volume (selftest v01, v12).

Separate volumes per face family; a mixed volume is a discipline breach
(`rwf_run.py:58-60`): the validator journal (four-key rows carrying
`spec_sha256`, `rwf_spec.py:142-158`), carrier journals (four-key rows
whose `content_sha256` covers the full input state, `dry_run.py:118-136`),
the registry journal (`registry.py:81-95`), the PRM ledger and the
feedback rows (`rwf_run.py:1010-1011`, `rwf_run.py:1213-1214`).  Inside
each volume a replay divergence (same hash, different verdict) is the C9
family and nothing is appended (`PH-C9-REPLAY-DIVERGE`
`rwf_spec.py:152-158`; `dry_run.py:129-135`; `PL-C9-REPLAY-DIVERGE`
`registry.py:127-131`).

Official alignment: a restart resumes where it waited with the finished
steps replayed from the journal, and unchanged asks settle from cache
(patterns.md:727-728; SKILL.md:803-807) -- mirrored here as content-hash
replay.  Contract only; no implementation copied (section 6).

## 5. Native integrations and the coordination system

Three native plugin faces ship under `plugins/` (registered through
`plugins/registry.json`):

- **`task_intake.py`** -- the `before_intake` plugin, zero-LLM: pure
  index lookup plus mechanical assembly, deterministic (same inputs ->
  byte-identical output), no clock (`task_intake.py:6-10`).  It matches
  the task card against the coordination corpus index and emits the
  zeroth-step four-gate block (1 skills, 2 cards, 3 docs, 4 constraints
  -- the last ending in the typed declaration template
  skillsLoaded / cardsRead / standards; a missing or fabricated
  declaration rejects the order mechanically) plus a channel proposal
  plus one `task_ledger` row (`task_intake.py:60-76`;
  `plugins/README.md:241-273`).  Index resolution: `--index` > env
  `ROCWASH_TASK_INTAKE_INDEX` > `DEFAULT_INDEX`, the round-3 corpus
  index under the task coordination vault (`task_intake.py:116`,
  `task_intake.py:162-165`, `task_intake.py:301-307`).  An index that is
  absent or unusable is NOT a crash: the block ships with status
  `SKIP-GAP`, the reason, and a GAP row; exit 0 either way -- a skip is
  a value, not a failure (`plugins/README.md:310-319`).  Known gaps are
  registered inside every emitted block (`GAP-[ROUND3]` rows: the A/B/C
  constraint-family binding rule, the sixth exception check) so no
  consumer mistakes them for corpus-grounded law
  (`task_intake.py:78-96`; `plugins/README.md:280-308`).
- **`task_ledger.py`** -- the append-only coordination task ledger
  (schema `rocqwash-task-ledger/1`).  Idempotent seen set per the
  `exp_port` contract: the explicit `task_id` axis plus a fingerprint
  over the four carrier fields (`goal_ref`, `route`, `budget`,
  `ts_kind`), so retries land as loud no-ops echoing the existing row,
  rc0, zero writes (`task_ledger.py:33-46`).  Read verification is
  fail-loud rc9: a row that is not JSON, violates the exact key set, or
  whose stored fingerprint does not match the recomputed one (a
  hand-edited ledger) refuses the whole read (`task_ledger.py:60-67`).
  Ledger path: `--ledger` > env `ROCWASH_TASK_LEDGER` >
  `<cwd>/docs/task-ledger.jsonl` (`task_ledger.py:52-57`).
- **`prm_close.py`** -- the `receipt_adjudicator` plugin: the five-point
  PRM chain run natively, failing loud at the first red
  (`prm_close.py:3-60`; `plugins/README.md:149-239`).  (1) pack build:
  evidence quotes regenerated byte-exact from receipt files on disk,
  md5 pins, logical names + `resolve` map + `emit_paths`, `post_deltas`
  limited to the four vocabulary keys with scalar values, chain in
  object form; (2) `prm_pack` face call with pack-md5 verification;
  (3) pack-only blind judge hook mapped through `prm_route` (no judge
  declared = leg skipped and named honestly); (4) `prm_score` on
  spec-declared labels + one eight-field `prm_ledger` record (verdict
  vocabulary `admitted|not-admitted|pending` -- admission is never
  fabricated); (5) fail loud on any face rc != 0 with the verbatim
  stderr.  Face resolution: `context.faces_dir` (authoritative when
  declared) > `plugins/prm_faces.json` (registry first) > repository
  `tools/` (`plugins/README.md:209-214`; `prm_faces.json:1-7`).

The runner's own PRM close (stage 6, `rwf_run.py:1204-1333`) assembles
its pack from the run's own artifacts -- journal first lines, gate
captures, rendered asks -- with a `resolve` map of logical names, and
omits `post_deltas`: a mechanical runner claims no advance
(`rwf_run.py:736-790`; an empty evidence set is FAULT
`RW-C7-PRM-PACK-EMPTY`, `rwf_run.py:768-770`).  A blind-judge verdict
file in the spool is read when present; absent a judge the honest
refusal form routes `INSUFFICIENT / G3 / LOW` (`rwf_run.py:1225-1244`);
the ledger record is verdict `pending` -- nothing is admitted
mechanically (`rwf_run.py:1245-1256`).  An enabled PRM whose faces do
not resolve has no honest skip: FAULT `RW-C7-PRM-FACE-UNRESOLVED`
(`rwf_run.py:664-702`; selftest v08).  PRM face resolution order in the
runner is the registry file `plugins/prm_faces.json` first (when it
names all three faces), then `--prm-faces DIR`
(`rwf_run.py:674-697`).  [Known doc discrepancy: `README-rwf-run.md:112-114`
states the opposite order; the code is authoritative -- flag logged for
the runner seat.]

**PRM feedback law** (PRM-FEEDBACK v1.0): every PRM/MCP face call lands
one nine-field row -- `call_point / rubric_ver / kind / what / evidence /
suggestion / seat / actor / batch`, `kind` from
`worked|broken|doc-gap|missing-feature|feature-request` -- appended to
`<engine-dir>/journal/<wave-id>.feedback.jsonl` by the built-in sink
(`rwf_run.py:127-132`, `rwf_run.py:728-733`, `rwf_run.py:1294-1312`;
nine-key validation in the sink `rwf_run.py:414-456`; `suggestion` is
the only field allowed empty, on a worked row).  The sink slot resolves
registry first; with no registered sink the built-in JSONL sink runs
anyway -- the law is not optional (`rwf_run.py:1313-1328`).

**Coordination-system relationship.**  The rocqwash system is four
layers: (a) **faces** -- tool faces, including the four PRM faces
`prm_pack / prm_route / prm_score / prm_ledger`, which live in the
repository `tools/` directory, outside this tree (`prm_faces.json:1-7`);
(b) **PRM** -- the pack/route/score/ledger chain plus the feedback law,
upgraded by rubric generations (`R-PRM-x.y`); (c) the **engine** (this
tree) -- `rwf_spec` + `rwf_run` + carriers + plugins, the mechanical
shell that validates, routes, gates, receipts, and closes the PRM chain
when the spec enables it; (d) the **index** -- the round-3 coordination
corpus index (the Phase-1 data layer of the task coordination vault),
which `task_intake` consumes and `task_ledger` records into
(`task_intake.py:162-165`).  Content lives in faces and the index; the
engine carries none of it.  Background provenance: the coordination
corpus Phase-1 build (272 atoms, eight sources) and the Phase-2
thin-engine plan whose first face is `task_intake` are recorded in the
memory card `mu-gap-verdict-20261210` (sections "workflow task-package
construction" and "coordination round-3 corpus"), the named card of the
ask that produced this file.

## 6. Replication alignment note (official contract docs, read-only)

Source of truth for the official engine contract, consulted read-only:
`C:/Program Files/ZCode/resources/glm/packages/bundled-skills/skills/
dynamic-workflows/` -- `SKILL.md` (1631 lines), `patterns.md` (794),
`examples.md` (1110).  Rule: contract mirrored, no implementation copied
(same statement as `README-rwf-run.md:179-186`).  Key alignment points:

- phase graph: two markers with the same name are one node
  (SKILL.md:473, SKILL.md:1458) -> duplicate phase names are not red
  (`rwf_spec.py:37-40`);
- the gate: command a compile-time literal, variables into the args
  array, a nonzero exit code is a value (SKILL.md:242-244, SKILL.md:237)
  -> gate `cmd` argv array + `expect_rc` (`rwf_spec.py:60-70`, rule R3);
- no volatile values in replayable content: interpolating a script
  constant into ask text purges the resume cache (SKILL.md:830) -> the
  volatile screen (`PH-C9-VOLATILE`, `rwf_spec.py:109-119`) plus the
  `ts_kind` constant (`rwf_run.py:52-56`);
- resume replays finished work (patterns.md:727-728; SKILL.md:803-807)
  -> content-hash replay (section 4);
- holes (SKILL.md:894-937) -> the spec `holes[]` user-fill slots
  (`rwf_spec.py:89-92`).

The full ten-mechanism mapping table with dispositions (replicated /
abstracted-as-plugin / host-side) is `docs/REPLICATION-MAP.md`.

## 7. Versioning and honest boundaries

**Versioning.**  Engine package version **v0.1** (this wave; the backup
companions of every file edited this wave carry the tag
`.bak-pre-v01-20261212`, `carriers/README.md:178-185`).  The face
ledger is `VERSIONING.md`, append-only: new waves append rows, never
rewrite, and the selftest column cites the exact command and its verdict
as run on the machine (`VERSIONING.md:1-11`).  Face versions current:
`rwf_spec.py` 1.0.0, `rwf_run.py` 1.0.0, `carriers/dry_run.py` 1.0.0,
`README-rwf-run.md` 1.0.0 (all dated 2026-12-12, `VERSIONING.md:8-11`).
`README.md` (this file) and `docs/REPLICATION-MAP.md` are new faces of
this wave; their `VERSIONING.md` rows belong to the versioning seat --
this seat's write scope is `engine/README.md` + `engine/docs/` only, so
no row was appended here.  That is a stated boundary, not a silent
omission.

**Boundaries, stated plainly:**

1. **The model-session carrier is pluggable, not replicated.**  The
   official engine's `agent(...).ask(...)` face has no counterpart here;
   the built-in carrier executes nothing and settles model seats
   SKIPPED-honest (`dry_run.py:558-589`).  A carrier that consults a
   model host is one file away via section 2, and ships not.
2. **The host confirmation UI is host-side.**  The official engine shows
   the script's command set at user confirmation (SKILL.md:242-244,
   SKILL.md:1447-1448) and draws the confirmation dialog one node per
   phase (SKILL.md:415-418).  This engine has no host, no dialog, no
   interactive approval.  The wave spec is the reviewable artifact -- it
   must carry the full argv command set (shell strings are rejected,
   `rwf_spec.py:351-357`) -- and launching the runner is the
   confirmation act.
3. **Mid-run escalation is host-side** (SKILL.md:864-892).  The engine's
   counterpart is fail-loud named reds and faults; nothing parks
   waiting for an answer.
4. **Channels, futures and the agent facade are not replicated**; the
   phase graph's declared `join: all|seq` is the abstracted form
   (`rwf_spec.py:43-47`).  Fan-out parallelism belongs to the
   orchestration host.
5. **Run amendment/supersession is abstracted as content-hash replay**:
   unchanged steps settle from the journal, changed steps run fresh
   (selftest v03, v06).  There is no run supersession.
6. **Caps reject rather than truncate** (SKILL.md:212 mirrored by the
   strict-shape discipline throughout); the gate cap never widens
   silently (`rwf_run.py:583-587`).
7. **Everything content-bearing lives outside this tree** -- PRM faces,
   the coordination index, ledger content; the engine resolves
   registry-first and fails loud when absent (selftest v08).  The
   engine carries no math, no corpus, no verdict of its own.

## 8. Commands and the selftest battery

    python -I engine/rwf_spec.py selftest
    python -I engine/rwf_run.py selftest
    python -I engine/carriers/dry_run.py selftest
    python -I engine/carriers/receipt_collect.py selftest
    python -I engine/plugins/registry.py selftest
    python -I engine/plugins/task_ledger.py selftest
    python -I engine/plugins/task_intake.py selftest
    python -I engine/plugins/prm_close.py selftest

Runner CLI (`rwf_run.py:1842-1881`):

    python -I engine/rwf_run.py run --spec PATH [--resume JOURNAL]
        [--dry-run] [--engine-dir DIR] [--gate-timeout S]
        [--prm-faces DIR] [--prm-ledger PATH]
    python -I engine/rwf_run.py selftest

The `--selftest` flag chains the built-in vectors with the frozen
battery under `engine/selftest/battery.py` -- rc0 iff every vector and
every battery case passes (`rwf_run.py:1830-1839`; battery face and
fixtures shipped by the runner seat at `engine/selftest/`).

`python -I` matters: modules load by explicit file path, no `sys.path`
use (`rwf_run.py:226-240`).  Battery verdict as run on this machine,
2026-12-12 (this session): rwf_spec 14/14, rwf_run 12/12, dry_run 10/10,
receipt_collect 10/10, registry 9/9, task_ledger 14/14, task_intake
14/14, prm_close PASS -- every face rc0.

## 9. Contract-face map and known discrepancies

Master-copy ownership:

| claim | master face |
|---|---|
| openness contract, stage map, versioning, boundaries | this file |
| spec schema shapes | `rwf_spec.py` module docstring (this file summarizes) |
| runner execution contract | `rwf_run.py` module docstring + `README-rwf-run.md` |
| carrier-side openness claims | `carriers/README.md`; shapes in the carrier docstrings |
| plugin-registry claims | `plugins/README.md`; shapes in `registry.py` docstring |
| replication alignment table | `docs/REPLICATION-MAP.md` |
| face ledger | `VERSIONING.md` |

Known discrepancies observed while writing this contract (named for the
owning seat; not editables from this seat's write scope):

1. `README-rwf-run.md:112-114` states PRM face resolution as
   `--prm-faces DIR` first, registry file second; the code resolves the
   registry file `plugins/prm_faces.json` first (when complete) and
   `--prm-faces DIR` second (`rwf_run.py:674-697`).  The code is
   authoritative; section 5 documents the code behavior.
2. `carriers/README.md:49-95` cites runner line numbers that have
   drifted (e.g. `_resolve_carrier` now at `rwf_run.py:539-556`, cited
   as `:523-539`; the default journal path now at `rwf_run.py:996-997`,
   cited as `:986`).  Cosmetic staleness; per `carriers/README.md:42-44`
   the docstrings win and the README is amended in the owning seat's
   next change.
3. `rwf_run.py` was amended mid-wave while this contract was being
   written (runner seat: the `--selftest` battery wiring,
   `rwf_run.py:1830-1839`, plus `engine/selftest/battery.py`); the
   `VERSIONING.md` row for `rwf_run.py` still cites the plain
   `selftest` subcommand only (`VERSIONING.md:9`).  The versioning seat
   appends the row; section 8 documents both invocation forms.
