# DEFAULT-CHANNEL -- daily-task dispatch policy (rwf default)

Status: policy canon for daily-task routing. Assembled data, zero LLM.
Basis: workflow-mode.jsonl WFM-R3-01 (default channel is the workflow form;
user order 20261028: workflow form, not subagent-seat mode; explicit
workflow means CreateWorkflow, Agent substitution forbidden) + the
adjudicated orchestration lineages (engine/orchestrator/derivations/
ADJUDICATION-orchestration.md: plan tier T2 accepted, 26 criteria held)
+ engine registration state (plugins/registry.json: before_intake=
task_intake.py, receipt_adjudicator=prm_close.py).

## 1. Default

A daily task rides the rwf orchestrated chain by default:

    task card -> intake (task_intake.py: zeroth-step four-gate block +
    channel + ledger row) -> T2 plan (planner.py: covered class -> plan
    from matched routing atoms; uncovered -> gap-born draft + GAP row)
    -> zcode_bridge spawn (16-key seat packets + rendered asks + wrapper)
    -> HOST LAUNCH (CreateWorkflow on the emitted .dwf.ts; the only
    host-side act -- the engine cannot self-launch, registered boundary)
    -> spool receipt packets -> collect settled (content-sha idempotent)
    -> PRM close (five-point chain on the flight receipt) -> receipt.

The rwf chain refines the workflow mandate; it does not replace it: its
terminal act IS a CreateWorkflow launch of the host-launched wrapper.
Settlement currency is the spool packet {seat, state, evidence}; a
receipt is never fabricated; an unreachable seat is SKIPPED-honest.

## 2. Six exception checks (route around the default only on a hit)

Verbatim from task_intake.py SIX_EXCEPTION_CHECKS (:219-262); the
channel block records id / criterion / source_ref / matched /
matched_on per check; hints match card text tokens and channel_hints
(case-folded):

  EXC-1  single-point Q&A / single-leaf one-shot hit -> direct dispatch
         without a workflow.  [WFM-R3-02; dispatch preference :143/:39]
  EXC-2  pure-verdict free-seat work -> free-pool direct dispatch.
         [WFM-R3-02 title; :45/:68]
  EXC-3  receiver-environment form -> no local launch; ship the
         env-shaped install lines instead.  [WFM-R3-02; mu-gap card :32]
  EXC-4  resumable in-flight work -> resume, not rebuild.
         [WFM-R3-02; :70/:86]
  EXC-5  probe-grade mechanical work -> direct zero-model execution
         (world.run / slow channel).  [WFM-R3-02; :99]
  EXC-6  SIXTH CHECK UNREGISTERED: the ruling header counts six while
         the corpus ask names five; no on-disk canonical text exists
         (GAP-[ROUND3], workflow-mode.jsonl WFM-R3-02). This check can
         never match until a canonical text lands.

Adjudication: the dispatcher owns the final route call; the proposal is
assembled data; the route lands on the task_ledger row (idempotent
seen-set contract). Not-an-exception: engine work on the rwf faces
themselves (validators, self-test vectors) is normal rwf-class work
when it rides a task card (precedents: demo-spec-negvec, cutover-posvec-1).

## 3. Escalation classes (adjudicated lineages only; no new classes)

  ESC-1  loop escalation valve: 2 consecutive same-target failures ->
         dispatcher recipe with the three elements (what_broke /
         evidence_path / fixes_attempted); the valve fires inside the
         cap.  [ADJ-C32; rwf_orchestrator.py:848-863]
  ESC-2  round cap 3 exhausted -> OR-E-LOOP-CAP, run red; the cap is a
         budget bound, not a blind-retry license.  [ADJ-C31;
         rwf_orchestrator.py:1207-1209]
  ESC-3  wall family: the same error fingerprint on a second target ->
         change-layer short-circuit before further rounds.
         [rwf_orchestrator.py:864-876]
  ESC-4  judge-face hard red: a judge MATCH on any dispatcher-seeded
         negative = OR-E-NEGATIVE-MATCH, no downgrade.  [ADJ-C35;
         rwf_orchestrator.py:990-995]
  ESC-5  planner red (schema or atom-reference) -> refusal per T1; the
         T2 failure branch is never weaker than T1.  [planner.py:96-101]
  ESC-6  PRM chain red -> OR-F-PRM-CHAIN, fail loud with the face's
         verbatim stderr.  [rwf_orchestrator.py:938-942]

A hard-gate red is never traded for a surface green (downgrade banned;
green enters only by clearing the cause).

## 4. Human-stamp classes (HP; the only human-gated points)

  HP1  GAP-[PLAN]-[n]: an uncovered task class takes the gap-born
       schema-bound draft + one registered GAP row (append-only); a
       green close + accepted adjudication promotes exactly one
       sediment atom.  [ADJUDICATION s4 T2 detail; planner.py:68-80]
  HP2  canonical rebuild of the lookup surface: sediment fragments are
       citable immediately; rebuilding the served index canon goes
       through the standing audit = human review.  [ADJUDICATION s4]
  HP3  route-call veto: the channel proposal is advisory; the
       dispatcher's final route call (including any exception
       invocation) is the human-stamped act of record.  [task_intake.py
       CHANNEL_NOTE]

## 5. Replay law

Same card bytes + index bytes + sediment bytes + registry bytes yield
byte-identical artifacts; journals are append-only with replay-verdict
divergence as a red; collect settles by content sha with zero re-rows.
[planner.py:89-93; rwf_orchestrator.py:87-98; zcode_bridge.py:100-103]

---

# APPENDIX (policy-doc seat, 2026-12-12) -- NOT policy body

Everything above the first `---` is the verbatim content block from
`engine/orchestrator/cutover/derivation-cutover.md` §5 ("full text
block, landed verbatim"). This appendix is seat-level provenance and
the acceptance-record placeholder; it is not canon and carries no new
classes (CUT-C5 discipline: adjudicated lineages only).

## A. Landing record

- Landed at: `D:/ComplexAnalysis/rocqwash/docs/DEFAULT-CHANNEL.md`
  (write-scope of the policy-doc seat ask, 2026-12-12).
- Derivation §5 proposed `D:/ComplexAnalysis/rocqwash/engine/
  DEFAULT-CHANNEL.md` and named landing as switching-execution-seat
  action A7 (the spec seat's write-domain excluded it). The ask of
  record assigns this landing to the policy-doc seat at `docs/`.
  Both paths recorded: `docs/` is landed here per the ask; the
  `engine/` placement remains a flight-side A7 item if canon requires
  engine-level adjacency to README.
- Basis anchors verified this session before landing:
  - `engine/plugins/task_intake.py:219-262` -- SIX_EXCEPTION_CHECKS
    verbatim, EXC-1..EXC-6 as quoted in policy §2 above.
  - `attn/任务协调系统/round3-语料库-20261212/atoms/workflow-mode.jsonl`
    lines 1-2 -- WFM-R3-01 (default = workflow form, user order
    20261028, CreateWorkflow mandated) and WFM-R3-02 (exception
    criteria: five named + sixth GAP); file md5
    `7c3e38371176b1dbe43709af022e4b60`.
  - `engine/plugins/registry.json:4` `"before_intake": ["task_intake.py"]`
    and `:7` `"receipt_adjudicator": ["prm_close.py"]`.

## B. Variance record (both sides recorded; no class minted)

1. Exception-count wording: the ask names five exception checks
   (single-QA / pure-judge-free-seat / receiver-host / in-flight-
   resumable / probe-level). Canon (task_intake.py:219-262; derivation
   §5 §2) = those five as EXC-1..EXC-5 plus EXC-6, which is
   UNREGISTERED (GAP-[ROUND3]) and can never match until canonical
   text lands. The ask's count of "six" matches the ruling header;
   the canon's honest-gap statement is preserved verbatim above.
2. Human-stamp wording: the ask's parenthetical names "cross-lane
   dispatch / high-risk writes". Canon (derivation §5 §4) defines the
   human-stamp classes as HP1 (gap-born draft promotion),
   HP2 (canonical rebuild of the lookup surface), HP3 (route-call
   veto). The canon governs (the ask says "per the cutover
   derivation"); the ask's shorthand is recorded here with no
   on-disk canonical text of its own. Dispatch-side human stamping is
   covered by HP3; no "high-risk writes" class exists in the
   adjudicated lineage -- hard-red write-side situations route through
   the ESC classes instead. No new class is minted (CUT-C5).

## C. Cutover acceptance record (PLACEHOLDER -- filled by the flight)

Per derivation §4 (A0-A7, each step mechanically judged) and §7.5
(the proof that "daily tasks ride rwf" = A0-A7 all green + the policy
block above landed verbatim). The flight fills the STATUS/EVIDENCE
columns from its own first-hand runs; a check not run stays "NOT RUN"
and never becomes a pass. Any red = ceremony red, fail-loud, no
downgrade to green (cw-ci-sop taboo 12).

| id | step | mechanical verdict required (derivation §4) | STATUS | EVIDENCE (flight fills) |
|----|------|---------------------------------------------|--------|-------------------------|
| A0 | pre-flight batteries | `python -I rwf_spec.py selftest` rc0; `python -I carriers/zcode_bridge.py selftest` rc0; `python -I orchestrator/planner.py selftest` rc0 | PENDING - filled by the flight | - |
| A1 | plan validated (L1) | gate1 rc=0 on canonical argv `validate <plan.json>`; gate2 green, cites={"route-and-execute": ["x3-r05"]}; plan class=covered; journal settles 0.intake / 0.plan / 0.validate; derivation-plan lists x3-r05 score=3 | PENDING - filled by the flight | - |
| A2 | wrapper structurally clean (L2-L3) | spawn rc0 + GREEN line; wrapper file exists; `grep -c "@@"` = 0; four placeholders each exactly once; volatile / structure / ASCII screens zero-hit; 16-key packets strict; ask_sha256 pinned before hooks | PENDING - filled by the flight | - |
| A3 | host launch attested (L3) | CreateWorkflow happened outside the engine (engine-side proof = spawn's returned path only); every seat's first reply carries the zeroth-step typed declaration (empty standards = FAIL, order voided); wrapper receipt ends with the boundary line ("the engine cannot self-launch it") | PENDING - filled by the flight | - |
| A4 | receipts settled (L4-L5) | per-seat three-key packets strict; state in registry; settled_seats = full planned seat set, missing_seats=[]; re-ingest idempotent (new_ingested=0, settled_skipped=N); PRM feedback row flows back exactly once; known benign reds recorded, never silenced | PENDING - filled by the flight | - |
| A5 | loop green (gate leg) | planned gate set green in the same-round on-disk consistent state (green=True, rounds<=3 cap=3, compile=False class judged by rc); valve behavior as-run recorded | PENDING - filled by the flight | - |
| A6 | PRM row appended (L6) | prm status=adjudicated (skip forbidden when the settlement-leg receipt is non-empty); pack_md5 + ledger id (`PRM-planner-cutover-posvec-1-<sha8>` shape) + route/score on record; journal `prm.close` settled; feedback row in `<journal>/<task>.feedback.jsonl`; overall verdict GREEN = loop green AND no seeded-negative hard red AND prm in {adjudicated, skipped-honest} | PENDING - filled by the flight | - |
| A7 | policy doc landed | this file's policy body (above the first `---`) = derivation §5 block verbatim; six exceptions each with source_ref; escalation and human-stamp classes traceable to the adjudicated lineage | LANDED 2026-12-12 by policy-doc seat (body verbatim per §A of this appendix); engine/ placement if required = flight item | this file |

Ceremony verdict: PENDING -- GREEN iff A0-A7 all pass. The flight
records the verdict row below when it completes; the placeholder is
append/fill-only and never edited to flip a red.

| verdict | date | run id | filled by |
|---------|------|--------|-----------|
| PENDING | - | - | cutover flight (switching-execution seat) |

## D. Seat honesty line (policy-doc seat, 2026-12-12)

- This seat wrote only `D:/ComplexAnalysis/rocqwash/docs/DEFAULT-CHANNEL.md`
  (ask write-scope). No engine code touched; no merge, no new PR, no
  push performed (nothing was pushed anywhere this session).
- No host settings changed (no settings.json edit, so no .bak was
  required); no hooks registered; no hook script written (zero-network
  discipline holds trivially).
- Checks actually run this session: the exact first action
  `ls /d/ComplexAnalysis/rocqwash/engine/orchestrator/cutover/derivation-cutover.md 2>/dev/null`
  (file present); skill loads (cw-heavy-piece-joint, cw-ci-sop); named
  card read (mu-gap-verdict-20261210.md, 58 lines); derivation read
  (275 lines); `ls` of docs/ (target absent before write);
  `Read engine/plugins/task_intake.py` lines 210-279;
  `grep -n "WFM-R3-01\|WFM-R3-02"` + `md5sum` on workflow-mode.jsonl;
  `grep -n "before_intake\|receipt_adjudicator"` on registry.json.
- Not run by this seat (reported as not run): the A0-A7 flight
  batteries and the whole L1-L6 chain -- they belong to the cutover
  flight per derivation §8 ("not actually run" honesty row).
- PRM/MCP feedback rows owed by this seat: exp_append registration
  (actor=poweron, batch=20261212) performed after this write; all
  other PRM/MCP faces = zero calls, recorded as zero rows.
