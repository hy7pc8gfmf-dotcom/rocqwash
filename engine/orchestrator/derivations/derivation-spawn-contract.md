# derivation-spawn-contract -- the native-embedding seat-spawning contract

Derivation face of the coordination engine (`engine/orchestrator/derivations/`).
It derives, from the shipped engine faces only, what exactly is injected at
seat birth and the host-agnostic driver interface that lets the engine drive
model sessions on any host: `spawn(seat_packet) -> typed receipt`, with the
zcode-bridge driver as the first implementation.  This face derives a
contract; it changes no engine file.  Write scope of the deriving seat:
this directory only.

Deriving increment: 2026-12-12.  Method: criteria table first (each
criterion with its basis anchor), clause-by-clause contract, conclusion as
the natural reading of the criteria; conflicts recorded two-sided and merged
by the documented priority order.  All anchors are `path:line` into the
engine tree as read this session; every check listed in section 7 was run
this session.

## 0. Inputs read (the derivation's material)

- `engine/plugins/task_intake.py` (full, 1116 lines) -- the `before_intake`
  plugin: zeroth-step four-gate block, channel proposal, task ledger row.
- `engine/rwf_spec.py` (full, 877 lines) -- rwf-wave/1 validator; seat shape
  incl. `result_schema_ref`.
- `engine/rwf_run.py` (1886 lines: module docstring + run_wave + selftest
  head) -- the eight-stage runner.
- `engine/plugins/ask_transform.py` (docstring + constants) -- candidate
  injection, cap 8.
- `engine/plugins/registry.py` (docstring + protocol) -- rwf-plugins/1.
- `engine/plugins/prm_close.py` (docstring + constants) -- five-point PRM
  chain, receipt_adjudicator slot.
- `engine/carriers/dry_run.py` (docstring + `CARRIER_NAMES`) and
  `engine/carriers/receipt_collect.py` (third-carrier note, `:21`).
- `engine/README.md`, `engine/carriers/README.md`,
  `engine/plugins/README.md`, `engine/docs/REPLICATION-MAP.md`,
  `engine/VERSIONING.md`, `engine/plugins/registry.json`,
  `install/hooks/rwf_live_hook.py` (head).
- Card `mu-gap-verdict-20261210` (memory card, sections "PRM four-face
  first embed", "door-A/B sandboxes", "rwf v0.1/v0.2 collection") -- PRM
  field precedents and the facade lesson cited in 4.6.

## 1. Criteria table (cast first; each criterion carries its anchor)

| # | criterion | basis anchor | verdict |
|---|---|---|---|
| C1 | The zeroth-step pre-install is FOUR gates in fixed order: 1 skills, 2 cards, 3 docs, 4 constraints, ending in the typed declaration template | `task_intake.py:60-76` (docstring), assembly at `task_intake.py:605-624` | held |
| C2 | Gate 1 skills come from the index `skills` fields of matched records plus matched `mcp_routing` scenarios; loading is three-stage: Skill tool first, rocqwash `skills_get` MCP face as fallback, both failed = loud registration, never silent | gate build `task_intake.py:436-457`; fallback note `task_intake.py:198-202` | held |
| C3 | PRM judgment sits at CLOSE, not at birth or dispatch; birth/dispatch are mechanically gated (zero-LLM assembly, declaration gate), and the judge is fed only after the pack lands (an early-window judge with no pack is correctly `INSUFFICIENT`, per the field precedent) | stage order `rwf_run.py:13-41`; five-point chain `prm_close.py:5-19`; judge vocabularies `prm_close.py:98-100`; card mu-gap-verdict-20261210 ("PRM four-face first embed": premature window judged INSUFFICIENT x3, logged as honest, not failure) | held |
| C4 | Constraint atoms are grouped by artifact-type families A/B/C per the face's documented binding rule `FAMILY_RULES`; the labels have NO on-disk canonical and the rule ships inside every emitted block as a standing GAP row | rules `task_intake.py:172-196`; grouping `task_intake.py:460-503`; provenance note `task_intake.py:78-101` | held |
| C5 | Candidate cards are capped at 8 as a HARD ceiling: a cap request above 8 is a usage fault, never a silent clamp (caps reject rather than truncate) | `ask_transform.py:44-48`, `ask_transform.py:147`; caps discipline `engine/README.md:412-414` | held |
| C6 | The typed declaration gate rejects mechanically: a missing or fabricated first-reply declaration (skillsLoaded / cardsRead / standards) rejects the task order | `task_intake.py:204-210`; `engine/README.md:256-258` | held |
| C7 | `result_schema_ref` is shape-checked only and is carried into the ask slots; mechanical result-schema checking is NOT implemented -- adjudication lands in the `receipt_adjudicator` slot instead | shape check `rwf_spec.py:327-331`; slot carry `rwf_run.py:1113-1114`; honest note `engine/docs/REPLICATION-MAP.md:33` | held |
| C8 | A model-session driver is the THIRD carrier form: admitted by dropping one file plus the registry binding, with zero runner change; the honest boundary states it is pluggable, not replicated | `dry_run.py:18-22`; `carriers/README.md:140-160`; `engine/README.md:117-133`, `engine/README.md:389-393` | held |
| C9 | The settlement currency is the spool packet: exact key set `{"seat","state","evidence"}`, `state` in `PASS|FAIL|SKIPPED-honest`; an unreachable or refused session is SKIPPED-honest with the reason in evidence, never a fabricated receipt; `collect` returns receipt records extended with `file` + `sha256` | `dry_run.py:59-72`, `dry_run.py:110-116`; poller honesty `engine/README.md:142-147` | held |
| C10 | Seat settlement is content-hash replay: same ask sha + same carrier replays the settled row and the carrier is NOT consulted again -- so an in-flight async seat must not be frozen as a settlement unless that settlement is final | seat content `rwf_run.py:1132-1134`; replay branch `rwf_run.py:1136-1151` | held |
| C11 | Injection is paths-not-contents: the slot map carries paths and ids only; the ask file is staged in the spool and the driver resolves bytes on its own host | slot map `rwf_run.py:1022-1035`; stage of rendered asks `rwf_run.py:1125-1131` | held |
| C12 | The issued ask bytes are pinned (ask_sha256) BEFORE hooks run; ask_transform appends only -- the issued ask stays a prefix of the received ask | `rwf_run.py:1129-1131`; append-only contract `ask_transform.py:30-39` | held |
| C13 | Every PRM/MCP face call lands one nine-field five-class feedback row; the sink slot runs even when empty -- the law is not optional | `rwf_run.py:66-75`, `:127-132`, `:1294-1312`, `:1320-1328`; `engine/README.md:315-324` | held |
| C14 | Registration state today: `before_intake -> task_intake.py`, `receipt_adjudicator -> prm_close.py`, other three slots empty; every stage runs its built-in with no registration | `engine/plugins/registry.json` (read this session); `engine/README.md:58-62` | held |

## 2. Contract, part 1 -- the zeroth-step four gates (pre-install spec)

**SPC-1 (gate order, fixed).**  A spawned seat is born with exactly this
pre-install bundle, assembled zero-LLM as a deterministic function of
(task_card bytes, index bytes, ledger bytes) (`task_intake.py:9-12`):

- **Gate 1 -- skills list.**  Ordered skill union over matched records' 
  `skills` fields plus the skills of every matched `mcp_routing` scenario,
  each entry carrying `{skill, via:[record ids]}` and the count of routing
  scenarios hit (`task_intake.py:436-457`).  Loading is THREE-STAGE
  (SPC-1a): (i) the Skill tool first; (ii) when the Skill tool cannot load
  it (sub-agent skill-listing gap), fetch the skill face through the
  rocqwash `skills_get` MCP tool as the fallback; (iii) when both fail,
  register the missing load loudly in the reply -- never silent
  (`task_intake.py:198-202`).
- **Gate 2 -- cards.**  Top-matched records of category `card` (cap:
  `top_n`, default 6, `task_intake.py:588-597, 611-613`), each with
  `abs_path` + `source_path` (path+line) + `md5` + score + matched_on
  (`task_intake.py:419-429`).  A card is not truth: disk wins over the
  card face and the conflict is named (`plugins/README.md:264-266`).
- **Gate 3 -- docs.**  The task card's own named `read_paths`
  (passthrough) plus top-matched records of categories
  `doc` / `process` / `terminology` (`task_intake.py:614-620`).
- **Gate 4 -- constraints.**  Corpus constraint atoms grouped by
  artifact-type families A/B/C (SPC-2 below), ending with the fixed typed
  declaration template (SPC-3) (`task_intake.py:621-622`).

The block additionally carries `block_version` ("task-intake-zeroth-step/1"),
`slot`, `status` (`GREEN` | `SKIP-GAP`), `index_ref`, and the `gaps` list
(`task_intake.py:605-631`).  Index absent/unreadable/unusable is NOT a
crash: the block ships `SKIP-GAP` with a `GAP-[ROUND3]-INTAKE-INDEX` row and
the ledger route gains the suffix `+GAP-ROUND3-INTAKE-INDEX` -- a skip is a
value, exit 0 either way (`task_intake.py:119-131`, `:835-853`).

**SPC-2 (constraint atoms by artifact-type).**  `artifact_types` on the
task card selects a non-empty subset of `{A, B, C}` (default all three;
`task_intake.py:567-573, 602-603`); the family filter honors the card
(selftest v12, `task_intake.py:1044-1053`).  The binding rule
(`FAMILY_RULES`, `task_intake.py:178-187`), keyed on the atoms' own keyword
faces:

- **A -- code faces** (.v / .Lean / .py): statement face, carrier, Reals,
  Prop, axiom, Admitted / admit / sorry, kernel, header, leaf, extraction
  face.
- **B -- book and roster faces**: roster, registry, order.txt,
  _CoqProject, manifest, register book.
- **C -- prose and output-text faces (language gate)**: language gate,
  CJK, English, comment, jargon, AI flavor, filler, output text, header.

An atom may bind several families; every atom must bind at least one --
an unassigned atom lands in the honest `unassigned_ids` list, never
dropped silently (`task_intake.py:460-503`; coverage asserted by selftest
v07/v11, `:937-951`, `:1015-1040`).  The A/B/C labels are named by the
dispatching ask and NO on-disk canonical defines them; the rule ships as
`GAP-[ROUND3]-INTAKE-ABC-FAMILY` inside every emitted block
(`task_intake.py:78-101`, `:188-195`; `plugins/README.md:281-296`).

**SPC-3 (typed declaration gate).**  The first reply of a spawned seat
must declare "zeroth step: skills loaded + cards read" with the typed
fields `skillsLoaded` (actual load result per skill, misses loud),
`cardsRead` (card paths + read dates, misses loud), `standards` (skill
criteria adopted + card paths + dates).  A missing or fabricated
declaration rejects the task order mechanically
(`task_intake.py:204-210`).  The declaration template is emitted as part
of gate 4 and survives even on the SKIP-GAP path (selftest v10,
`task_intake.py:999-1011`).

**SPC-4 (candidate cards, <=8, ask_transform form).**  At dispatch, per
seat, the `ask_transform` slot may append one mechanical candidate block
to the issued ask (append-only, SPC anchor C12).  Contract:

- Sourcing order three-stage (`ask_transform.py:41-55`): (1) the unified
  corpus index; (2) if the index is absent/unreadable/unusable, the
  routing atoms (`round3 corpus atoms/routing.jsonl`), same matching, same
  cap, one card per routing record; (3) if both are unavailable, an honest
  empty block plus `GAP-[ROUND3]-ASKTRANS-CANDIDATES` rows -- an empty
  result sourced from a loaded source is status `EMPTY` (a sourced zero,
  no GAP row); only absent sources produce GAP rows.
- Card shape, strict, exactly four keys (`ask_transform.py:57-71`):
  `{"name": record id, "kind": "face"|"skill"|"channel",
    "activation": call form, "why_now": stage + matched_on}`.  Kind
  mapping is mechanical: `mcp_tools` non-empty -> channel; else
  `skills` non-empty or category `skill` -> skill; else face.
- Cap: 8 candidates, hard ceiling (`MAX_CANDIDATES`, `ask_transform.py:147`);
  a cap request above 8 is a usage fault, never a silent clamp
  (`ask_transform.py:44-48`).
- Matching: containment both directions; symptom hit +2, skill hit +2,
  tool hit +1; rank score desc then name asc (`ask_transform.py:73-88`).
- The block dict carries `block_version` ("ask-transform-candidates/1"),
  `slot`, `stage`, `status` (`GREEN|EMPTY|EMPTY-GAP`), `source`,
  `source_ref`, `cap`, `candidates`, `gaps`, and `rendered` -- the exact
  text appended between the fixed block markers
  (`ask_transform.py:90-103`, `:132-133`).

**SPC-5 (PRM checkpoint positions -- which stages get judged).**  A
spawned seat's lifecycle has three judgment bands:

- **Band M (mechanical, at birth).**  The four gates + channel proposal +
  ledger row are assembled before spec validation (stage 8a,
  `rwf_run.py:980-986`) by a zero-LLM face.  NOT PRM-judged: the birth
  gate is the mechanical declaration gate (SPC-3); judging a deterministic
  assembly would add no information.  The task_ledger row is the durable
  bookkeeping of the attempt, replay-idempotent
  (`task_intake.py:121-123`, `plugins/README.md:321-334`).
- **Band D (dispatch).**  Ask rendering + ask_transform injection +
  carrier `run_seat` are mechanical; NOT PRM-judged inline
  (`rwf_run.py:1103-1199`).
- **Band P (PRM, at close) -- the two judged checkpoints:**
  - **P1, seat/receipt level** -- the `receipt_adjudicator` slot runs the
    five-point chain (`prm_close.py:5-19`): (1) pack build with evidence
    quotes regenerated byte-exact from receipt files on disk, md5 pins,
    logical names + `resolve` map + `emit_paths`, `post_deltas` limited to
    the four vocabulary keys with scalar values, chain in object form;
    (2) `prm_pack` face call with pack-digest verification; (3) pack-only
    blind judge hook -- it receives the pack path and NOTHING else, and
    its triple maps through `prm_route`; with no judge declared the leg is
    skipped and named honestly; (4) `prm_score` on spec-declared labels
    plus one eight-field `prm_ledger` record; (5) fail loud on any face
    rc != 0 with the verbatim stderr.  Judge vocabulary:
    `MATCH|MISMATCH|INSUFFICIENT` x `G1|G2|G3` x `HIGH|MED|LOW`
    (`prm_close.py:98-100`); ledger verdict vocabulary
    `admitted|not-admitted|pending` -- admission is never fabricated
    (`prm_close.py:96-97`).
  - **P2, wave level** -- runner stage 6 when `spec.prm.enabled`
    (`rwf_run.py:1204-1333`): the pack is assembled from the run's own
    artifacts (first settled journal row, first two gate captures, first
    two rendered asks) with a `resolve` map; `post_deltas` omitted -- a
    mechanical runner claims no advance; empty evidence set = FAULT
    `RW-C7-PRM-PACK-EMPTY` (`rwf_run.py:736-790`).  A judge-verdict file
    at `spool/prm/judge-verdict.json` is read when present; absent a
    judge the honest refusal form routes `INSUFFICIENT / G3 / LOW`
    (`rwf_run.py:1225-1244`); the ledger record settles verdict
    `pending` (`rwf_run.py:1245-1256`).
- **Band F (feedback, per call).**  Every PRM/MCP face call lands one
  nine-field row (`call_point / rubric_ver / kind / what / evidence /
  suggestion / seat / actor / batch`; kind in
  `worked|broken|doc-gap|missing-feature|feature-request`) appended by
  the sink slot, which runs even when empty (`rwf_run.py:66-75`,
  `:127-132`, `:1320-1328`).

Checkpoint placement ruling (from C3): the judge is fed only after the
pack lands; a judge called on a pack-less window rules `INSUFFICIENT` --
that is the correct verdict per the evidence law, logged honestly, never
retried by fabricating a pack (field precedent, card
mu-gap-verdict-20261210, "PRM four-face first embed": premature window
INSUFFICIENT x3, `prm_pack` fail-loud on zero citations).

## 3. Contract, part 2 -- typed-result schema rules
   (`result_schema_ref` -> validator)

**SPC-6 (shape and propagation).**  `result_schema_ref` is an optional
non-empty string on a seat; the spec face checks shape only
(`rwf_spec.py:53-55`, `:327-331`).  The runner carries it into the seat's
slot map, so templates may reference `{{seat.result_schema_ref}}`
(`rwf_run.py:1113-1114`; slot list in `README-rwf-run.md:95`).  The
fixture face name in the shipped specs is `faces-intake-result`
(`rwf_spec.py:624`; `engine/selftest/fixtures/mini-wave.json:12`).

**SPC-7 (honest state: carried, not checked).**  Mechanical
result-schema checking is NOT implemented; adjudication lands in the
`receipt_adjudicator` slot instead (`engine/docs/REPLICATION-MAP.md:33`,
honest note; criterion C7).  The docstring claim "resolved by the engine
at load" (`rwf_spec.py:54-55`) is therefore a not-yet-implemented
forward-declaration, registered here as **GAP-SPAWN-R2**.

**SPC-8 (derived validator binding).**  Until a mechanical validator face
lands, the contract binds the ref end-to-end and names the validator
binding point:

1. The spawn driver MUST carry `result_schema_ref` unchanged from the
   seat packet into the typed receipt (the ref is part of what the
   adjudicator later reads; a dropped ref is a broken chain).
2. The validator binding point is the `receipt_adjudicator` slot
   (registry state: `prm_close.py`, `registry.json`).  Resolution order
   mirrors the PRM faces: a registry file naming `ref -> script` first,
   then a context-declared faces dir (`prm_close.py:60-62`;
   `engine/README.md:293-295`).
3. The driver MUST NOT self-adjudicate its own receipt as schema-valid:
   the built-in adjudicator never invents a verdict
   (`plugins/README.md:55`); a self-verdict is the false-green family
   (fail-loud discipline, `engine/README.md:24-28`).
4. Verdict vocabulary stays `admitted|not-admitted|pending`; nothing is
   admitted mechanically (`prm_close.py:96-97`; wave-level record settles
   `pending`, `rwf_run.py:1245-1256`).

## 4. Contract, part 3 -- the spawn-driver interface
   (`spawn(seat_packet) -> typed receipt`)

**SPC-9 (position in the architecture).**  The runner knows nothing about
how a seat is served (`dry_run.py:5-7`).  A carrier serves a wave's seats
through two binding surfaces: the carrier contract `load(context) ->
dispatch packets` and `collect(context) -> receipts`
(`dry_run.py:10-22`; `carriers/README.md:19-45`), plus the runner binding
`CARRIER_NAMES` + `run_seat(entry)`
(`carriers/README.md:62-80`; resolution `rwf_run.py:539-556`).  The
spawn driver is the THIRD carrier form the contract already names: "a
ZCode-host adapter ... added by dropping one file in engine/carriers/
and naming it from the wave spec -- the runner is never touched"
(`dry_run.py:18-22`; `carriers/README.md:5`, `:140-160`; honest boundary
`engine/README.md:389-393`).  This derivation fixes its seat-birth
primitive and packet.

**SPC-10 (the seat packet -- what exactly is injected at seat birth).**
`spawn` consumes ONE seat packet per seat.  Strict key set; unknown keys
are a usage fault (the strict-shape discipline,
`engine/README.md:412-414`).  Key table with provenance:

| packet key | source anchor |
|---|---|
| `seat.name`, `phase.name`, `phase.join` | `rwf_run.py:1109-1112`, `:1157-1158` |
| `wave.id`, `wave.version`, `wave.budget`, `wave.carrier` | slot map `rwf_run.py:1025-1035` |
| `ask_path`, `ask_sha256` | staged ask `rwf_run.py:1125-1131`; sha pinned before hooks (C12) |
| `spool_dir` | `rwf_run.py:1002-1009` |
| `zeroth_step_block` | `task_intake.intake()` result, `task_intake.py:646`; gates per SPC-1 |
| `channel` | `task_intake.py:646`, proposal per `:506-530` |
| `ledger_row_id` | `task_intake.py:646`; task_ledger row, `plugins/README.md:321-334` |
| `candidate_block` | `ask_transform.transform()` result (`ask_transform.py:13-16`); cards per SPC-4 |
| `result_schema_ref` | `rwf_spec.py:53-55`; propagated `rwf_run.py:1113-1114` |
| `receipt_expectation` | packet name family + state registry, `dry_run.py:67-72` |

The packet is paths-not-contents (C11): it carries the ask file PATH and
sha, never the ask bytes; the driver resolves bytes on its own host.  A
receiver-host seat ships the env-shaped form instead of a local launch
(exception check EXC-3, `task_intake.py:233-240`; field form in card
mu-gap-verdict-20261210).

Honest wiring note (**GAP-SPAWN-WIRE**): in the shipped engine the
zeroth-step block is assembled once per TASK CARD at wave intake (stage
8a, `rwf_run.py:980-986`) and the carrier entry is the four-key dict
`{"seat.name","phase.name","ask_path","ask_sha256"}`
(`rwf_run.py:1157-1158`) -- the per-seat threading of
`zeroth_step_block` / `channel` / `ledger_row_id` / `candidate_block` /
`result_schema_ref` into the entry is NOT wired today.  SPC-10 is the
driver-side composition contract; the wiring change belongs to the
runner seat and must not be done by editing a carrier to reach around
the runner (`carriers/README.md:158-160`).

**SPC-11 (the typed receipt).**  `spawn` returns the settlement currency
of the spool contract (C9):

    {"seat": str, "state": "PASS" | "FAIL" | "SKIPPED-honest",
     "evidence": str, "file": <packet basename>, "sha256": <hex>}

- `state` semantics: `executed` means the seat's receipt exists;
  `skipped-honest` means not executed and WHY -- never a fabricated
  receipt (`carriers/README.md:77-80`; `engine/README.md:142-147`).
- An unreachable host, refused session, or timeout settles
  `SKIPPED-honest` with the reason in `evidence` (C9).
- The judgment triple does NOT ride the receipt: execution receipts and
  judgment are separate volumes -- the judge triple lands through the
  adjudicator chain (SPC-5, P1) and the receipt only records execution.
- `run_seat` maps the typed receipt to the runner disposition dict
  `{"disposition","model_seat","receipt","note"}` and NEVER raises; a
  malformed entry settles skipped-honest with the complaint in `note`
  (`dry_run.py:28-36`; `carriers/README.md:75-76`).

**SPC-12 (replay-freeze constraint on async drivers).**  Seat settlement
is content-hash replay: a seat whose content hash
(`phase, name, ask_sha256, carrier`, `rwf_run.py:1132-1134`) matches its
settled row replays that settlement and the carrier is NOT consulted
again (`rwf_run.py:1136-1151`, C10).  Derived rule: a driver that
dispatches asynchronously and returns before the receipt lands must NOT
settle the seat as a final `skipped-honest` if a later wave run is
expected to pick up the receipt -- replay would freeze it.  The two
conforming forms are: (a) synchronous -- `run_seat` waits, bounded, and
settles from the typed receipt; (b) composed -- the orchestrator host
runs the dispatch driver and the `receipt_collect` poller as separate
runs outside the runner loop, and only a wave run whose seats all have
landed packets settles them (`engine/README.md:142-147`).  Registered as
**GAP-SPAWN-ASYNC** (a semantic constraint the driver author must honor;
no engine change derives it away).

**SPC-13 (interface signatures).**

```python
# --- carrier contract (existing; dry_run.py:10-22, carriers/README.md:19-45)
def load(context: dict) -> list:    # dispatch packets, pure, writes nothing
def collect(context: dict) -> list: # receipts sweep -> receipt records
def run_selftest() -> int:          # rc0 iff every vector passes

# --- runner binding (existing; carriers/README.md:62-80)
CARRIER_NAMES = ("zcode-bridge", "zcode_bridge")  # wave.carrier names one

def run_seat(entry: dict) -> dict:
    # entry: {"seat.name", "phase.name", "ask_path", "ask_sha256"}
    #        (rwf_run.py:1157-1158)
    # returns {"disposition": "executed"|"skipped-honest",
    #          "model_seat": bool, "receipt": str-or-None, "note": str}
    # never raises (dry_run.py:35-36); internally calls spawn() once per seat

# --- spawn-driver surface (derived this wave; SPC-10/SPC-11)
SEAT_PACKET_KEYS = (
    "seat.name", "phase.name", "phase.join",
    "wave.id", "wave.version", "wave.budget", "wave.carrier",
    "ask_path", "ask_sha256", "spool_dir",
    "zeroth_step_block", "channel", "ledger_row_id",
    "candidate_block", "result_schema_ref", "receipt_expectation",
)   # strict key set; unknown key = usage fault (SPC-10)

def spawn(seat_packet: dict) -> dict:
    # returns the typed receipt (SPC-11):
    # {"seat": str, "state": "PASS"|"FAIL"|"SKIPPED-honest",
    #  "evidence": str, "file": str, "sha256": hex}
    # drives the model session on the driver's host; the host call site
    # is the ONE declared spawn site of this face (SPC-14, item 4)
```

**SPC-14 (first implementation: the zcode-bridge driver).**  Obligations,
each anchored:

1. ONE Python file in `engine/carriers/` (the contract's example name is
   `zcode_host.py`, `carriers/README.md:142`; this derivation's face name
   is `zcode-bridge`), pure stdlib on the engine face, ASCII filenames,
   exposing `load`, `collect`, `run_selftest`, plus the runner binding
   `CARRIER_NAMES` + `run_seat` (`carriers/README.md:140-144`).
2. Admission is registry-first: create `engine/plugins/carrier.py`
   forwarding to the file (registered plugin first; creating that file
   overrides the built-in binding without touching the runner,
   `engine/README.md:117-127`, `:109-113`); NEVER edit `rwf_run.py`,
   `rwf_spec.py`, or `plugins/registry.py` to admit the driver
   (`carriers/README.md:158-160`).
3. `run_seat` never raises; every failure path settles `skipped-honest`
   with the reason in `note` (C9, SPC-11).
4. Spawn-site discipline: the shipped carriers spawn nothing
   (`dry_run.py:39-41`); the driver's session drive is its ONE declared
   spawn site, named in its module docstring -- the engine-side twin of
   the runner's two sanctioned subprocess sites (gates `rwf_run.py:572-578`,
   PRM faces `rwf_run.py:708-711`).
5. Receipt honesty: `PASS|FAIL|SKIPPED-honest` only; a fabricated receipt
   is forbidden on every path (C9).
6. Host-facade lesson (card mu-gap-verdict-20261210): the host call face
   may return a PromiseLike without `.catch` -- the bridge wraps EVERY
   host call in an explicit rejection path; an unhandled rejection is a
   hang, never silently swallowed.
7. Evidence pins use logical names + `resolve` map, never absolute paths
   stuffed into logical-name fields -- the PRM pack red root cause fixed
   in the field (card mu-gap-verdict-20261210, "PRM pack 2/2 fail-loud
   root cause"; `prm_close.py:8-10`).
8. Receiver-env seats (EXC-3): no local launch; ship the env-shaped
   install lines (`task_intake.py:233-240`).
9. Selftest rc0 is the delivery gate (`carriers/README.md:186-188`;
   `engine/README.md:33-35`); the spec face validates the wave before the
   runner takes it (`python -I engine/rwf_spec.py validate <spec.json>`,
   `carriers/README.md:155-157`).
10. Feedback: the driver is not a PRM face; the obligatory feedback rows
    remain the face calls' (SPC-5, Band F).  A driver MAY emit rows
    through the feedback_sink ctx contract (nine-key strict,
    `rwf_run.py:414-456`) for its own spawn experiences; rows follow the
    five-class vocabulary.

## 5. Conflicts recorded two-sided, merged by priority order

Priority rule: code is authoritative over prose; the newer module
docstring wins and the README is amended in the same change
(`carriers/README.md:42-44`; `engine/README.md:12-14`).

1. **PRM face resolution order.**  `README-rwf-run.md:112-114` states
   `--prm-faces DIR` first; the code resolves the registry file
   `plugins/prm_faces.json` first (when it names all three faces), then
   `--prm-faces DIR` (`rwf_run.py:664-702`).  Merge (code wins): the
   spawn contract states registry-file-first; the doc discrepancy is
   already logged for the runner seat (`engine/README.md:466-470`).
2. **`result_schema_ref` "resolved by the engine at load".**  Claim:
   `rwf_spec.py:54-55`.  Actual: shape check only + slot carry; no
   mechanical validator (`REPLICATION-MAP.md:33`).  Merge (code wins):
   SPC-7 records the honest state; the claim is GAP-SPAWN-R2.
3. **PRM faces deployment path.**  `resolve_prm_faces` searches
   `--prm-faces DIR` and `plugins/prm_faces.json`
   (`rwf_run.py:664-702`), but the canonical faces directory on this
   machine is the PRM release tree (`PRM-release-package-20261212/faces`),
   not a repo-internal `faces/` (card mu-gap-verdict-20261210, "two
   debts" row; `prm_faces.json` names the four faces).  Merge: deployment
   debt, registered as **GAP-SPAWN-FACES-DEPLOY**; the wave launcher
   passes the canonical dir via `--prm-faces` or `prm_faces.json`
   content.
4. **carriers/README line-number drift.**  Cited runner line numbers have
   drifted (e.g. `_resolve_carrier` cited as `:523-539`, now
   `rwf_run.py:539-556`).  Merge: cosmetic staleness; docstrings win
   (`engine/README.md:472-476`).

## 6. Honest gaps and not-covered (this derivation)

- **GAP-SPAWN-R2** -- no mechanical result-schema validator face exists;
  `result_schema_ref` is carried, not checked (SPC-7).
- **GAP-SPAWN-WIRE** -- the per-seat threading of the injection bundle
  into the carrier entry is not wired in `rwf_run.py:1157-1158`; SPC-10
  is the driver-side contract, the wiring belongs to the runner seat.
- **GAP-SPAWN-ASYNC** -- the replay-freeze constraint (SPC-12) is a
  binding semantic rule, not an implemented guard.
- **GAP-SPAWN-FACES-DEPLOY** -- PRM faces canonical dir is a deployment
  value, not a repo path (section 5, item 3).
- The A/B/C family labels and the sixth channel exception check remain
  corpus GAPs owned by `task_intake.py`
  (`GAP-[ROUND3]-INTAKE-ABC-FAMILY`, the never-matching EXC-6;
  `task_intake.py:188-195`, `:254-261`).
- Not covered by this face: any change to engine code; the zcode-bridge
  driver implementation itself (this face derives its contract only);
  the host-side confirmation UI and mid-run escalation (host-side by
  boundary, `engine/README.md:394-404`).

## 7. Checks run this session (exact commands and outputs)

1. The ask's mandated first action:
   `grep -n "task_intake\|FAMILY_RULES" /d/ComplexAnalysis/rocqwash/engine/plugins/task_intake.py | head -8`
   -> lines 3, 30, 154, 178, 291, 461, 470, 690 (docstring, FACE, FAMILY_RULES,
   fault helper, family_of, run docstring).
2. `python -I engine/plugins/task_intake.py selftest` -> `SELFTEST 14/14
   vectors pass` (rc0), including v13 end-to-end registration proof.
3. `python -I engine/plugins/ask_transform.py selftest` -> `SELFTEST 13/13
   vectors pass` (rc0), including v11 real round-3 corpus candidates.
4. `python -I engine/plugins/registry.py selftest` -> `SELFTEST 9/9
   vectors pass` (rc0), including v15 slot-tuple identity with the spec face.
5. Reads: the files listed in section 0 (paths and line counts recorded
   there); the named card `mu-gap-verdict-20261210` in full.

PRM feedback accounting of this deriving wave: NO PRM/MCP face was called
(the session's rocqwash MCP surface was disconnected; the three selftests
above are local faces, not PRM faces) -- zero feedback rows produced, and
none is fabricated here.
