# rwf-fanout-primitive-v1.md: dynamic agent fanout within a work stream, minimal form (spec addendum), v1.0.
>
> **RwfFanoutPrimitive**: the minimal spec addendum that lets one work stream declare and run a dynamic
> group of sibling agents (a judge group `判席群` today; any N-agent role tomorrow) in two forms: `甲`
> — a `fanout` block an engine runner can enumerate, spawn, and join; `乙` — a pinned protocol for the
> current engine (no fanout primitive; fanout is a host-session act).
>
> Purpose. Cure the architecture gap exposed by the `2026-12-13` `1.4r1` judge group (§1): a multi-agent
> role existed only through main-control host-side intervention — cast, spawned, tracked, and (when an
> agent dropped) proxy-booked by the host session; none of it declared in the work-order spec, none of
> it reproducible by the engine from the work order alone. §3 targets that; §4 pins today's form.
>
> Interface. Spec faces only: the `fanout` block of the stream's work order (§3), the cast-manifest
> schema (§4.1), the `seat`-field identity law (§5), the join/coverage assertions (§4.5, §8). All
> checks stdlib-only (`python -I`). Zero engine code in this effort (`丁4` scope); §7 defers honestly.
>
> Dependencies. The rwf orchestrated chain as the routing default (`docs/DEFAULT-CHANNEL.md:14`); the
> cast-time manifest law (`docs/round4-pilot/r1-judges/judge-assignment.json:3`, rubric `R-PRM-1.4r1`
> §M); the `seat`-field law of ZT32 ruling ③ (`docs/exp-ledger.jsonl:903`); the judge-round metrics
> shape (`docs/prm-calibration-ledger.jsonl:36`); worktree-isolation-v1 §6 (composition).
>
> Evidence. Anchors read this session (`2026-12-13/14`, repair agent E12): `docs/exp-ledger.jsonl:903`
> (actor `主控席·rocqwash-1.4r1-wave`), `:891` (route-side receiving agent as a `fork 会话`),
> `:899-901` (three `记账候补代记` proxy rows for dropped MCP sessions), `judge-assignment.json:70`
> (coverage note: 23 packs / 8 agents, `j8` = 2), `:89` (blind law), `:90` (sealed at cast time) —
> no engine-side fanout face on any of them: the gap.
>
> Exit-codes. No new exit codes (design-only face). The §8 checks are receipt/ledger shape assertions
> with pass/fail lines; a future tool face defines its own rc table at implementation time.

## 1. The 1.4r1 precedent (`2026-12-13`) and the gap

### 1.1 What happened

The `1.4r1` effort needed a judge group: 23 judged packs over 8 judge agents (7 agents × 3 packs +
`j8` × 2 — the coverage arithmetic is stated honestly in `judge-assignment.json:70`), under a blind
law: judge agents run as fresh sessions that have read no prior-round verdict face and are given no
ground truth; pack-only judging (`judge-assignment.json:89`). The group was cast and run entirely
from the host side:

- the cast manifest names the round-4 rerun orchestrator as the sealing agent, sealed at cast time
  (`judge-assignment.json:90`);
- the effort's own record rows were written by a main-control agent, actor
  `主控席·rocqwash-1.4r1-wave` (row `EXP-20261213-0022`, `docs/exp-ledger.jsonl:903`);
- the route-side receiving agent of the same day ran as a `fork 会话` — a host-forked session
  (`docs/exp-ledger.jsonl:891`);
- when three agents' MCP sessions dropped mid-effort, the host booked their result rows as proxy
  entries — `记账候补代记（原席会话 MCP 断连·卷面如实登记）` (`docs/exp-ledger.jsonl:899-901`).

### 1.2 The gap, stated precisely

Nothing in the work-order spec (the rwf chain) declares an agent group. The engine has no primitive
to enumerate items, spawn N agent sessions, and join their receipts. Every consequence below follows
from that:

1. **Not reproducible from the work order alone.** The cast manifest is a sealed artifact, not a
   declared spec face; a re-run cannot derive the roster from the spec.
2. **Join is host convention, not spec.** The bijection law `every pack exactly one seat`
   (`judge-assignment.json:3`) is asserted in a data file; nothing mechanical recomputes it at
   wrap-up except the tools the round happened to script.
3. **Identity is self-declared, roster-derived only after the fact.** Mitigated by the ZT32 ruling ③
   law — `席位 PRM 反馈行必须带 seat 字段·升级为跨波规约` (`docs/exp-ledger.jsonl:903`) — but the
   `seat` value is not derived from a declared roster, so a mistyped id fails only at human review.
4. **Blind law is enforced by host promise.** Fresh-session guarantees and read/forbidden sets
   (`judge-assignment.json`, keys `judge_read_set` / `judge_forbidden_set`) live in the manifest; no
   spec-side mechanism hands them to the agent or checks them after the fact.

### 1.3 What worked and is kept

The 1.4r1 practice already contains the seeds of the declaration form, and both forms below preserve
them verbatim: cast-time sealed manifest; mechanically enumerated inputs — the scoring input is
mechanically enumerated (glob `r1-judges/j*.json`), never hand-copied (`judge-assignment.json:3`);
explicit coverage arithmetic with the honest 23/8 note; per-agent read set / forbidden set; blind law
as data, not narration; metrics shape with explicit coverage gaps
(`docs/prm-calibration-ledger.jsonl:36`: `decided 19, coverage_gaps 0, false_cut 0, false_green 0,
pilot_n 23`).

## 2. Minimal form: two shapes, one pick per work stream

A work stream declares in its work order exactly one form:

- **`甲` — declaration form (§3)**: target shape; requires an engine runner that implements it.
- **`乙` — host-cooperation form (§4)**: interim shape; executable today, because it only pins what
  the host session must do and leave behind.

Mixing forms inside one work stream requires an amendment row in the work-stream record. A stream
that declares `甲` while no runner implements §3 is a spec error: `甲` is unexecutable until §7's
deferral is discharged.

## 3. `甲` — declaration form (fanout block in the work order)

### 3.1 Block schema

The work order gains one `fanout` block per agent group:

```
fanout:
  role: judge                    # agent role label (judge, proposer, repair, ...)
  seats: 8                       # count, or explicit list: [j1, j2, ... j8]
  items: packs/*                 # glob-enumerable item set, relative to the stream root
  per_seat: 3                    # or assignment: {j1: [u01,u02,u03], ...} explicit mapping
  join: all                      # all | quorum:k | first_accepted
  blind:                         # read/forbidden sets handed to each agent, never host-narrated
    read_set: [...]
    forbidden_set: [...]
  worktree: false                # true -> each agent gets a worktree lane per worktree-isolation-v1 §2
  receipt: per_agent + join row  # receipt shapes, §5
```

### 3.2 Engine contract (spec only — unimplemented in this effort)

A conforming runner must: enumerate `items` by glob (deterministic order; hand-copied item lists are
a spec violation); derive the assignment from `per_seat`/`assignment` (explicit mapping wins; the
round-4 coverage rule — when the arithmetic does not divide evenly, the remainder goes to one named
agent and the note is recorded, `judge-assignment.json:70`); spawn one agent session per entry with an
agent id from §5; hand each agent only its read set; collect per-agent receipts; evaluate `join`
mechanically; emit one join row with the coverage assertion result. Determinism statement: the same
block + the same item set ⇒ the same roster and (for explicit assignment) the same mapping; anything
else is a runner bug, fail loud.

### 3.3 Amendment rule

Changing agents, items, assignment, or join after stream open requires an amendment row in the
work-stream record naming the old and new values; a fanout executed against an amended block cites
the amendment row id. No silent re-casting.

## 4. `乙` — host-cooperation form (pinned protocol for today's engine)

Executable today. Turns the 1.4r1 host-side practice into six numbered requirements; a work-stream
record that used host-side fanout without these is non-conforming.

1. **Cast manifest sealed at cast time.** Schema (generalizing `judge-assignment.json`): keys `wave`,
   `role`, `casting_order`, `assignment`, `coverage_note`, `read_set`, `forbidden_set`, `blind_law`,
   `sealed_at`, `sealed_by`. Sealed by the casting agent before the first judge agent starts; the
   manifest is data — a later re-cast writes a new manifest, never edits the sealed one.
2. **Items mechanically enumerated, never hand-copied** (`judge-assignment.json:3` law generalized):
   the item set is produced by a glob over a declared domain, and the manifest records the glob and
   the count. The coverage arithmetic gets an explicit note when it does not divide evenly.
3. **The `seat` field in every feedback row.** Each agent's result/feedback/exp row carries `seat`,
   strictly distinct from `actor` (ZT32 ruling ③, `docs/exp-ledger.jsonl:903`); the `seat` value is
   drawn from the sealed manifest, so the row is checkable against the roster.
4. **Proxy booking (`代记`) only for a dropped session, and it names the original.** A host-booked row
   for an agent whose session died must name that agent and the cause, exactly as the 1.4r1 rows do
   (`记账候补代记（原席会话 MCP 断连·卷面如实登记）`, `docs/exp-ledger.jsonl:899-901`). A proxy row is
   attributable data, never a silent replacement.
5. **Join evaluated at wrap-up, mechanically.** The coverage bijection (`every pack exactly one seat`,
   generalized: every item exactly one agent) is recomputed from the sealed manifest against the
   collected per-agent receipts; quorum math and the round's metrics shape recorded
   (`docs/prm-calibration-ledger.jsonl:36`: decided, coverage_gaps, false_cut, false_green,
   agreement_pct). A join that cannot recompute the bijection is NOT-READY, not provisionally-green.
6. **Fanout facts land in the work-stream record.** Manifest id, agent roster, join result, and any
   amendment rows persist beside the receipts — the group exists in the record, not in host memory.

## 5. Agent identity and receipts

- Agent id grammar: `<wave>.<role><n>` for new efforts (e.g. `fullrepair-20261213.judge1`); legacy
  short ids (`j1`..`j8`) remain valid when the sealed manifest maps them — the manifest, not the
  string shape, is the identity source.
- Per-agent receipt, minimal fields: `seat`, `role`, `items_assigned` (from the manifest), `verdict`
  (role-appropriate), `battery` (cmd + rc, per `工单律` v0.6② where the agent runs one), `evidence`
  (path/line anchors), `session_note` (fresh/fork/proxy-booked, per §4.1/4.4).
- Join row, minimal fields: `wave`, `role`, `manifest_id`, `coverage` (items↔agents bijection
  result), `join` (evaluation of §3.1's join rule), `metrics` (§4.5 shape), `ts`.

## 6. Composition with worktree-isolation-v1

- A fanout agent that writes repository faces takes a worktree lane (`worktree: true` in §3.1;
  `docs/fullrepair-20261213/designs/worktree-isolation-v1.md` §2); its receipts cite the worktree and
  its wrap-up runs that protocol's §4 order.
- A read-only agent (judge shape) needs no worktree; its isolation boundary is the read/forbidden set
  of §3.1/§4.1. Writes are isolated by worktrees, reads by read sets — the two documents compose
  without overlap.

## 7. Deferred (honest)

1. **Declaration-form implementation** — the engine runner contract of §3.2 is specified but not
   implemented; zero engine code in this effort by work order (`丁4`). Until a runner implements it,
   `甲` cannot be adopted by any work stream, and `乙` is the only executable form. This is the
   addendum's principal limitation and it is registered here, not papered over.
2. **Scheduling, quota, and cost model** for agent groups (how many agents a stream may fan out,
   session budgeting) — out of scope; the forms govern identity and join, not capacity.
3. **Cross-effort agent reuse and session pooling** — out of scope; blind law (§1.3) currently
   requires fresh sessions and this addendum does not weaken it.
4. **Mechanical read-set enforcement** (checking, after the fact, that an agent read only its read
   set) — the set is handed and recorded (§4.1), but enforcement needs tooling outside this effort's
   scope.

## 8. Mechanical self-checks specifiable now

Each check is a stdlib-only shape a work stream can run today against `乙`-form artifacts
(`python -I`, no network, no push):

| id | assertion | pass criterion |
|---|---|---|
| f1 | manifest schema: every key of §4.1 present, `sealed_at`/`sealed_by` non-empty | pass line per key; missing key = fail loud |
| f2 | item enumeration bijection: glob the declared domain, diff against `assignment` | every item exactly one agent; zero orphans, zero double-assignment |
| f3 | roster check: every collected feedback row's `seat` ∈ sealed roster | zero unknown agent ids |
| f4 | proxy rows: every `代记`-shaped row names its original agent and cause | zero anonymous proxy rows |
| f5 | join coverage: recompute coverage_gaps / decided against receipts | matches the join row's metrics; mismatch = NOT-READY |

## 9. Adoption

A work stream adopts this addendum by naming the form in its work order ("fanout: `乙`" or the `甲`
block) and citing this file. Work-stream records that used host-side fanout before this addendum
(`1.4r1` among them) are conforming-in-practice for §4.1/4.2/4.4/4.5 — the codified requirements were
practiced first and this document generalizes them; they are non-conforming only where no artifact
was left behind (§4.6).
