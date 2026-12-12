# engine/plugins -- the openness contract of the engine

This directory is THE openness contract: any tool, face, or plain function
can be embedded into a wave run by registering it here -- zero engine
change.  The registry file and this README are the whole contract; nothing
outside this directory needs to move to admit a new plugin.

Companion faces: the wave-spec face `engine/rwf_spec.py` checks plugin
entry FORM only (its rule R5) and points here for load-time semantics
("Every slot resolves registered-plugin-first with built-in fallback at
engine load; this face only checks entry FORM", and face names are "bound
through the engine plugin registry at load" -- rwf_spec.py module
docstring).

## 1. The registry file (`registry.json`)

One JSON object, strict shape (unknown keys are red):

```json
{
  "kind": "rwf-plugins/1",
  "slots": {
    "before_intake": [],
    "after_route": [],
    "ask_transform": [],
    "receipt_adjudicator": [],
    "feedback_sink": []
  }
}
```

It ships with all five slots EMPTY: the engine is fully usable with no
plugin registered (every stage runs its built-in).  JSON carries no
comment channel, so this README is the registry's voice; do not add
comment keys -- strict shape is the tamper-evident part of the contract.

Each slot maps to an ORDERED list of plugin entries.  Order is execution
order, first listed first run.  An entry is either:

- a **face name** matching `^[a-z][a-z0-9_-]*$` (same grammar as the spec
  face), bound in-process via `register_face(name, func)`; or
- a **script path**: a string containing `/` or `\` or ending in `.py`.
  Absolute paths are used as-is; relative paths resolve against the
  directory of `registry.json`.  The script file must exist on disk at
  validation time (same test as spec-face rule R5) and must be ASCII end
  to end (engine discipline: ASCII filenames).

## 2. The five stages -- registered plugin first, built-in fallback

| slot | runs | built-in fallback (when the slot is empty) |
|---|---|---|
| `before_intake` | pre-pass on the context before intake | `builtin` identity: context passes through untouched |
| `after_route` | post-pass after routing decides | `builtin` identity: context passes through untouched |
| `ask_transform` | rewrites the ask text a seat receives | `builtin` identity: ask stays exactly as issued |
| `receipt_adjudicator` | adjudicates a receipt against its schema | `builtin` identity, and the trace says **unadjudicated** -- the built-in never invents a verdict |
| `feedback_sink` | consumes feedback lines (PRM/MCP experiences) | `builtin` identity: nothing is written anywhere |

For every stage the rule is the same and is mechanical, not advisory:
**registered plugins run first and in list order; with no registration the
stage falls back to its built-in.**  The stage trace always records
`source=face|script|builtin` so a caller can tell "a plugin ran" from "the
built-in ran" -- a silent fallback is a false green, and this contract
forbids it.

To embed anything: edit `registry.json` (add one entry to the slot list)
and, for face names, call `register_face` in the process that runs the
engine.  No engine file changes.  A script path entry needs no import at
all.

Registered at this writing (see `registry.json`, the machine face of this
table): `before_intake` -> `task_intake.py` (section 7),
`receipt_adjudicator` -> `prm_close.py`; the other three slots run their
built-ins.

## 3. Script plugin protocol

A script plugin is one Python file.  The engine loads it in-process
(`importlib`; this face spawns no subprocess -- subprocess belongs to the
gate execution site) and calls:

```python
def run(context):
    # context: JSON-able dict in
    return {...}  # JSON-able dict out (the new stage context)
```

Missing module file, import-time exception, missing or non-callable
`run`, or a non-dict return is a loud red naming the plugin and the slot
(see below).  A plugin never gets a second chance inside a stage: fail
loud, fix the plugin, rerun.

## 4. Fail-loud discipline (pathology-library style)

Red lines use the engine's two-form signature, one line per red, none
suppressed:

```
RED <code> field=<dotted-path> :: <human form>
```

Pathology families (mirroring `engine/rwf_spec.py`):

| family | meaning |
|---|---|
| `PL-C7-*` | shape faults: bad `kind`, missing/unknown slot key, entry neither face name nor existing script path, script without callable `run()`, unbound face name |
| `PL-C9-*` | replay divergence: fresh verdict differs from the settled journal verdict on the same inputs |
| `PL-E-*` | value faults (non-string entry) |
| `PL-D-*` | engine-discipline faults (non-ASCII script path) |
| `PL-R-*` | runtime plugin faults (plugin raised, or returned a non-dict) |

Exit codes: `0` green, `1` red (all red lines printed), `2` tool-side
fault (`FAULT ...` on stderr: unreadable registry/journal/context, bad
usage).  Faults never masquerade as artifact reds.

## 5. Journal contract (append-only)

`--journal PATH --step-id ID` appends one JSONL row per validate/run:

```json
{"step_id": "...", "registry_sha256": "<input digest>",
 "result_ref": "<registry basename>#GREEN|#REDS=<n>", "verdict": "pass|red"}
```

- the run digest covers registry bytes + slot + canonical context JSON, so
  a settled row pins the exact inputs;
- rows are only ever appended; this face never rewrites or truncates a
  journal it did not write;
- replay: a settled row with the same digest whose fresh verdict differs
  is red `PL-C9-REPLAY-DIVERGE` and nothing is appended (resume = replay
  of settled entries; a derived verdict that diverges from the settled one
  is a divergence, not progress);
- idempotency: a byte-identical row is not appended twice.

## 6. Command line

```
python -I engine/plugins/registry.py validate [--registry PATH] [--journal J --step-id ID]
python -I engine/plugins/registry.py run --slot SLOT [--context CTX.json] [--registry PATH] [--journal J --step-id ID]
python -I engine/plugins/registry.py selftest
```

`run` prints `STAGE ...` plus one `TRACE slot[i] entry source=... changed=...`
line per plugin -- that trace is the order proof.  `selftest` runs the
vector battery (registry shape, entry forms, order proof, fail-loud proof,
script protocol, built-in fallback honesty, journal replay rules, and the
slot-tuple identity with the spec face) and exits 0 iff every vector
passes.

## 7. The `receipt_adjudicator` plugin `prm_close.py` (five-point PRM chain)

Registered entry: `receipt_adjudicator: ["prm_close.py"]` (script path,
resolved against this directory).  The stage rule of section 2 applies
unchanged: registered plugin first, built-in fallback second -- empty the
slot in `registry.json` and the built-in identity runs again, trace says
`unadjudicated`.

`prm_close.py` runs the PRM five-point chain natively, in order, failing
loud at the first red:

1. **pack build** -- assembles the PRM pack spec from the wave receipts:
   evidence quotes are regenerated byte exact from the receipt files on
   disk (never from a rendered copy); every receipt is pinned by md5; the
   evidence name slot carries logical names only (a path separator in a
   logical name is the pathology-case-three red `PC-C7-LOGICAL-SEPARATOR`);
   every logical name gets a `resolve` entry (absolute path) and an
   `emit_paths` entry (the caller's rename, else the logical name);
   `post_deltas` accepts only the four vocabulary keys
   (`wound_closed`/`gates_delta`/`ledger_delta`/`artifact_delta`) with
   bool/number/null values; `chain` is the object form.  Absent
   `post_deltas` is omitted (no advance is claimed by default).
2. **pack face** -- `[python, -I, prm_pack.py, --spec S, --out P]`; rc != 0
   is a loud red carrying the face's verbatim stderr; the face-reported
   `pack_md5` is verified against the emitted pack bytes.
3. **judge + route** -- the context's `judge_hook` script is the pack-only
   blind judge: it receives `--pack <pack path>` and nothing else, and must
   print one JSON object `{verdict, grade[, confidence]}`.  The triple is
   mapped through the `prm_route` face.  With no `judge_hook` declared the
   judge leg is skipped and named honestly -- no verdict is invented.
4. **score + ledger** -- the `prm_score` face runs only on labels declared
   in the context (`labels` rows, or a single boolean `label` for the live
   judge row); the label source is spec-declared, never this plugin.  One
   round record (eight strict fields) is appended through the `prm_ledger`
   face; the verdict is the caller's declared override, else
   `not-admitted` when the score shows a false green (zero-tolerance
   mechanical edge), else `pending` (admission is never fabricated).
5. **fail loud** -- any face rc != 0, any vocabulary break, any shape red,
   and any journal replay divergence raises; the CLI prints the engine
   two-form red lines followed by the verbatim face stderr, exits 1
   (faults exit 2).

Stage context keys consumed by this plugin (strict on each; all other
top-level keys of the shared stage context pass through untouched):
`receipts` (required for adjudication: `[{logical, path, header_lines?,
note?}]`; absent or empty receipts settle as `skipped-honest`, nothing is
fabricated), `chain`, `action`, `post_deltas`, `pre_state`, `emit_paths`,
`judge_hook`, `labels`, `label`, `verdict`, `actor`, `batch`,
`rubric_ver`, `ledger`, `faces_dir`, `work_dir`, `journal`,
`feedback_path`, `timeout_s`, `step_id`, `wave_id`.  Builtin fallbacks
(documented derivations, never invented facts): `chain` derives
`{chain_id: wave_id|step_id, chain_type: "wave", step_no: 1, round: 0}`;
`action` derives a mechanical no-advance action naming this plugin.

Protocol surfaces (one implementation, three doors): `adjudicate(context)
-> {pack_md5, route, ledger_id, ...}` (the slot contract), `run(context)`
(the section-3 script protocol; merges the result under `"prm_close"` and
appends its feedback rows to `context["feedback_rows"]`; raises on red),
`HOOK(ctx)` (the runner hook protocol; returns `verdict ok|red`).

Face resolution order: `context.faces_dir` (authoritative when declared --
a missing face there is a red, never a silent substitution), then
`plugins/prm_faces.json` (registry first), then the repository `tools/`
directory.  Subprocess appears at exactly one site: face invocation as
argv arrays (`[sys.executable, "-I", <face.py>, ...]`), never a shell
string.

Journal (append-only, same replay discipline as sections 4-5): rows are
exactly `{"step_id", "content_sha256", "result_ref", "verdict"}` with
`verdict` in `pass|red`; the digest pins the adjudication inputs plus each
receipt's content md5, so a receipt edit is a new generation while a
plumbing-only change (journal/work dir/timeout) replays settled entries;
a settled row whose fresh verdict differs is red `PC-C9-REPLAY-DIVERGE`
and nothing is appended; a byte-identical row is not appended twice.

Feedback law: every face call lands one nine-field row (`call_point`,
`rubric_ver`, `kind`, `what`, `evidence`, `suggestion`, `seat`, `actor`,
`batch`; `kind` from `worked|broken|doc-gap|missing-feature|
feature-request`), returned in `feedback_rows` and appended to
`context.feedback_path` when the caller names one.

CLI:

```
python -I engine/plugins/prm_close.py run --context CTX.json [--journal J --step-id ID] [--ledger P] [--work-dir D]
python -I engine/plugins/prm_close.py selftest
```

`selftest` runs the 23-vector battery end to end through the real faces
(pack, judge-hook fixtures, route, score, ledger, journal replay) and
exits 0 iff every vector passes.

## 8. The `before_intake` plugin `task_intake.py` and the `task_ledger` face

`task_intake.py` is the coordination-native intake registered under
`before_intake` (see the registration note in section 2).  Zero LLM: pure
index lookup + mechanical assembly, deterministic (same inputs ->
byte-identical canonical JSON), no clock in the logic.  Contract:

    SLOT   = "before_intake"
    intake(task_card) -> {"zeroth_step_block", "channel", "ledger_row_id"}

The script-plugin protocol face is `run(context)` (section 3 protocol):
context carries `{"task_card": {...}}` plus optional `{"index", "ledger",
"top"}`; the return is the new stage context extended with the result
fields.  A bad context raises the usage-error family, which the registry
reports as the loud `PL-R-*` red naming this plugin and the slot.

The zeroth-step four-gate block it assembles, in fixed gate order:

1. **skills** -- matched skill records + the `skills` fields of every
   matched record + matched routing scenarios; carries the fixed
   skills_get fallback note (Skill tool first; rocqwash `skills_get` MCP
   face as the fallback; both failed = register the missing load loudly,
   never silent).
2. **cards** -- top-matched records of category `card`, each with
   `abs_path` + `source_path` (path+line) + `md5`.  A card is not truth:
   disk wins over the card face and the conflict is named.
3. **docs** -- the task card's own named `read_paths` (passthrough) +
   top-matched records of categories `doc` / `process` / `terminology`.
4. **constraints** -- corpus constraint atoms grouped by artifact-type
   families A/B/C, ending with the typed declaration template
   (`skillsLoaded` / `cardsRead` / `standards`; a missing or fabricated
   declaration rejects the task order mechanically).

Task card (strict shape, unknown keys are rc2 usage faults): required
`task_id` (non-empty ASCII `^[A-Za-z0-9][A-Za-z0-9._-]*$`) and `goal`;
optional `symptoms`, `keywords`, `text`, `artifact_types` (subset of
A/B/C), `read_paths`, `budget` (finite number > 0 or the literal string
`unspecified`), `ts_kind` (a KIND token, never a timestamp value; default
`runtime-utc`), `channel_hints`.

Constraint family provenance (honest registration): the A/B/C labels are
named by the dispatching ask and NO on-disk canonical defines them (the
corpus class-form scan at the writing increment found zero hits; the only
A/B/C tokens in the corpus are confidence and AI-flavor grades,
unrelated).  The binding rule is `FAMILY_RULES` in `task_intake.py`, keyed
on the constraint atoms' own keyword faces: A = code faces (.v / .Lean /
.py: statement, carrier, axiom, Admitted/admit/sorry, kernel, header,
leaf, extraction face), B = book and roster faces (roster, registry,
order.txt, _CoqProject, manifest, register book), C = prose and
output-text faces (language gate, CJK, English, comment, jargon, AI
flavor, filler, output text, header).  Atoms may bind several families;
coverage of every atom is asserted in the selftest, and an atom binding
none would land in the honest `unassigned_ids` list, never dropped
silently.  The rule is registered as `GAP-[ROUND3]-INTAKE-ABC-FAMILY`
inside every emitted block so no consumer mistakes it for corpus-grounded
law.

Channel proposal: the workflow form is the default (`workflow-mode.jsonl`
WFM-R3-01, CreateWorkflow mandated) plus the six exception checks of the
dispatch ruling (WFM-R3-02).  Five checks are corpus-grounded
(single-point Q&A; pure-verdict free-seat; receiver-environment no-local
launch; resumable in-flight resume-not-rebuild; probe-grade zero-model
execution).  The ruling header counts six while the corpus ask names five
and the sixth criterion has no on-disk canonical text: registered as
`GAP-[ROUND3]`, its check can never match until a canonical text lands
(selftest v09 pins this).  Each check reports `matched` / `matched_on`
mechanically from the card's hints and task text; the dispatcher owns the
final route call.

Index resolution: `--index` > env `ROCWASH_TASK_INTAKE_INDEX` > the
built-in `DEFAULT_INDEX` (the round-3 corpus index under the task
coordination vault, schema `cw.techdoc-vault-index/2.1`; the path is
written via \uXXXX escapes in the ASCII source and pinned by selftest
v00).  Index absent / unreadable / unusable is NOT a crash: the block
ships with status `SKIP-GAP`, the reason, and a
`GAP-[ROUND3]-INTAKE-INDEX` row; the channel and scaffolds stay complete;
the ledger row still lands with the route suffix
`+GAP-ROUND3-INTAKE-INDEX`.  A skip is a value, not a failure (exit 0 in
both GREEN and SKIP-GAP).

`task_ledger.py` is the append-only coordination task ledger the intake
calls in-process (a library face, not a slot plugin).  Schema
`rocqwash-task-ledger/1`; row = `task_id, goal_ref, route, budget,
ts_kind` plus `schema` and `fingerprint`.  Idempotent seen set per the
`tools/exp_port.py` contract: the explicit `task_id` axis and the
fingerprint over the four carrier fields; a duplicate is a loud no-op
returning the existing id (rc0, zero writes); resume = replay of settled
rows, a settled row is never appended twice.  Ledger path: `--ledger` >
env `ROCWASH_TASK_LEDGER` > `<cwd>/docs/task-ledger.jsonl` (the PRM
ledger-face default precedent; run from the repo root the ledger lands at
`docs/task-ledger.jsonl`).  Read verification is fail-loud rc9: a row
that is not JSON, violates the exact key set, or whose stored fingerprint
does not match the recomputed fingerprint of its own carrier fields (a
hand-edited ledger is a divergence-family fault) refuses the whole read.

Exit codes both faces: `0` green/skip-as-value, `2` usage fault (field
named), `9` ledger-side fault.

```
python -I engine/plugins/task_ledger.py selftest          # 14 vectors
python -I engine/plugins/task_ledger.py append --task-id ID --goal-ref G --route R --budget 30 --ts-kind runtime-utc [--ledger P] [--dry-run]
python -I engine/plugins/task_ledger.py read [--ledger P]
python -I engine/plugins/task_intake.py selftest          # 14 vectors
python -I engine/plugins/task_intake.py intake CARD.json [--index P] [--ledger P] [--top N]
```

Selftest v08 of `task_intake.py` validates the spec-face entry form via
`engine/rwf_spec.py` in-process (spec green with this file registered,
`PH-C7-PLUGIN-ENTRY` on a ghost path); v13 loads the real
`registry.json` and runs the `before_intake` stage in-process through
`registry.py` (`trace source=script`, block + ledger row in the returned
context) -- the end-to-end registration proof.  At the writing increment:
task_ledger 14/14, task_intake 14/14, registry 9/9, rwf_spec 14/14, all
rc0.
