# REPLICATION-MAP -- official engine mechanisms -> rwf disposition

Alignment table between the official dynamic-workflows engine contract
and the rwf engine (`engine/`).  Sources, consulted read-only:

- `C:/Program Files/ZCode/resources/glm/packages/bundled-skills/skills/
  dynamic-workflows/SKILL.md` (1631 lines)
- `.../dynamic-workflows/patterns.md` (794 lines)
- `.../dynamic-workflows/examples.md` (1110 lines)

Rule: contract mirrored, no implementation copied (`README.md:6`
sibling rule; `README-rwf-run.md:179-186`).  Disposition legend:

- **replicated** -- the mechanism exists here in contract form; the
  behavior is reproduced with the engine's own shapes (specs, journals,
  red lines), not with copied code.
- **abstracted-as-plugin** -- the mechanism's work is re-shaped into a
  pluggable face (carrier, hook slot, adjudicator) rather than
  reproduced; the built-in faces are honest placeholders, not
  replacements.
- **host-side** -- belongs to the orchestration host/confirmation UI of
  the official engine; not built here, and the contract says so
  (`README.md` section 7, honest boundaries).

## The ten mechanisms

| # | official mechanism (source) | disposition | rwf face (evidence) |
|---|---|---|---|
| 1 | Named phase graph: markers cover the whole script; two markers with the same name are one node; every phase holds >= 1 ask or world.run (SKILL.md:413-496, esp. :473; restated SKILL.md:1454-1458) | replicated (declared form) | spec `phases[]` with `join: "all"\|"seq"`; duplicate phase names explicitly NOT red (`rwf_spec.py:37-40`, enum `rwf_spec.py:398-401`); the runner walks phases in order (`rwf_run.py:1041`, `rwf_run.py:1104`).  Deviation, honest: gate-only or seat-only phases are legal here (no "must contain a step" analyzer). |
| 2 | `world.run` deterministic gate: command a compile-time literal, variables only in the args array; a nonzero exit code is a value, not an exception; caps reject rather than truncate (SKILL.md:230-253, :237, :242-244, :212) | replicated | gate `cmd` must be an argv array, a shell string is red `PH-C7-GATE-CMD-NOTARGV` (`rwf_spec.py:351-357`); `expect_rc` int 0..255 declared by the gate (`rwf_spec.py:367-372`); argv subprocess with stdout/stderr captured into two separate spool files, per-gate timeout cap that never widens silently, rc mismatch = named wave red `RW-E-GATE-RCMISMATCH` (`rwf_run.py:562-593`, `rwf_run.py:1096-1101`). |
| 3 | Append-only run journal: finished steps are recorded once and replayed from the journal on restart (patterns.md:727-728 "A restart resumes the chain where it waited, with the finished steps replayed from the journal") | replicated | five-key JSONL rows `step_id / kind / content_sha256 / result_ref / ts_kind` (`rwf_run.py:45-60`, `rwf_run.py:124`); append-only with zero re-rows (`rwf_run.py:299-313`); last row per step wins (`rwf_run.py:291-296`); foreign rows are a named fault (`rwf_run.py:251-288`). |
| 4 | Resume = replay of settled work; amendment cache cascade: byte-identical ask instructions settle from cache, changed parts re-run, no restart-from-zero (SKILL.md:803-807, :830, :1526) | replicated (content-hash form) | on start the journal becomes a settled map; equal fresh content hash -> SKIPPED-settled (no subprocess, no carrier, no PRM re-pay), changed content -> fresh row (`rwf_run.py:330-355`, replays at `rwf_run.py:1059-1079`, `:1136-1151`, `:1266-1283`); the volatile screen keeps templates replayable so a baked constant cannot diverge from the replayed value (`PH-C9-VOLATILE`, `rwf_spec.py:109-119`).  Selftest v03 (4 skipped / 1 fresh), v06 (changed gate re-runs, seats replay). |
| 5 | Subagent `ask` with typed results; fresh-eyes review personas (`agent("name").ask<T>()`; SKILL.md:68-180, typed results section) | abstracted-as-plugin | seats `{name, ask_template, result_schema_ref?, owner_file?}` (`rwf_spec.py:49-58`); the rendered ask is staged under spool `asks/` and handed to the carrier face (`rwf_run.py:1125-1130`, `:1178`); actual model execution is delegated to a pluggable carrier (section 2 of README.md).  Honest note: `result_schema_ref` is carried into the ask slots (`rwf_run.py:1113-1116`); mechanical result-schema checking is not implemented -- adjudication lands in the `receipt_adjudicator` slot instead. |
| 6 | Holes: `hole<T>()` parks a branch until a fill writes the rest of the workflow; subagent returns a value, a hole returns code (SKILL.md:894-937, esp. :902; tool ref SKILL.md:1608+) | abstracted (declared form) | spec `holes[]` entries `{name, type}` are the user-fill slots a resume replays and an amend revises (`rwf_spec.py:89-92`).  Honest note: no mid-run hole parking and no fill loop -- fills are spec amendments, an orchestration-host act, not an engine primitive. |
| 7 | Mid-run escalation: a subagent escalates a blocking question; the owner answers or amends (SKILL.md:852-892) | host-side | not replicated.  Engine counterpart: fail-loud two-form reds/faults naming plugin + slot + field (`rwf_run.py:154-178`; crash = `RW-E-HOOK-CRASH` `rwf_run.py:515-518`); route calls belong to the dispatcher (`task_intake` proposes a channel, never decides -- `plugins/README.md:298-308`). |
| 8 | Confirmation UI: the user approves the script's command set at confirmation; the dialog is drawn one node per phase (SKILL.md:242-244, :1447-1448, :415-418) | host-side | not replicated; this engine has no host and no dialog.  Counterpart: the wave spec must carry the full argv command set (shell strings rejected, `rwf_spec.py:351-357`), so the reviewed artifact IS the command set; launching the runner is the confirmation act (README.md section 7, boundary 2). |
| 9 | Artifacts + report: artifacts are the user-facing deliverable, ids compile-time literals, never duplicate the return value (SKILL.md:523-714, :637, :1484-1485) | abstracted-as-plugin | the eight-section deterministic receipt is the user-facing deliverable of a wave (`rwf_run.py:134-143`, `rwf_run.py:797-930`); mechanical artifacts are spool receipt packets `*.receipt.json` harvested paths-only (`rwf_run.py:620-631`); verdicts land through the `receipt_adjudicator` slot (registered `prm_close.py`, built-in `receipt-face`).  Honest note: no artifact-id system, no `primary` flag. |
| 10 | Pipeline-by-default with channels/futures; per-item streaming; the facade callables (`channel`, `future`; SKILL.md:287-410; patterns.md:472-549) | abstracted | only the declared `join: "seq"` pipeline hand-off and `join: "all"` barrier exist (`rwf_spec.py:43-47`); there is no channel facade and no per-item streaming -- fan-out parallelism belongs to the orchestration host. |

## rocqwash-native machinery with no official counterpart

Recorded to keep the alignment honest -- these are additive, not
replications:

| native mechanism | face (evidence) |
|---|---|
| Plugin registry `rwf-plugins/1`: five fixed slots, registered-plugin-first / built-in-fallback, provenance on every note | `plugins/registry.py:13-58`; `plugins/registry.json`; `rwf_run.py:470-531` |
| Five-point PRM chain (pack -> pack face -> blind judge + route -> score + ledger -> fail loud) as the receipt adjudicator | `plugins/prm_close.py:3-60`; `plugins/README.md:149-239` |
| PRM feedback law: one nine-field five-class row per PRM/MCP face call, sink runs even on an empty slot | `rwf_run.py:127-132`, `rwf_run.py:1294-1312`, `rwf_run.py:1313-1328` |
| Coordination-native intake: zero-LLM zeroth-step four-gate block (skills/cards/docs/constraints + typed declaration) + channel proposal from the corpus index | `plugins/task_intake.py:64-80`, index resolution `task_intake.py:116`, `:162-165` |
| Append-only coordination task ledger with fingerprint seen set and rc9 fail-loud read verification | `plugins/task_ledger.py:25-63` |
| Two-form pathology signature with named families (C7 shape / C9 replay / E execution / D discipline) shared across every face | `rwf_spec.py:121-133`; `rwf_run.py:77-88`; `registry.py:60-72`; `dry_run.py:138-143` |
| Carrier openness interface (`load`/`collect` + `CARRIER_NAMES`/`run_seat`) admitting a third carrier by dropping one file | `dry_run.py:5-35`; `carriers/README.md:17-80`, `:141-160` |

## Provenance (this table's own evidence)

- Written 2026-12-12, engine seat, wave README contract (v0.1).
- Read this session: every engine face listed above (full text of
  `rwf_spec.py`, `rwf_run.py`, `carriers/dry_run.py`,
  `carriers/receipt_collect.py` docstring, `plugins/registry.py`,
  `plugins/task_ledger.py`, `plugins/task_intake.py`,
  `plugins/prm_close.py` docstrings, all four README faces,
  `VERSIONING.md`), the official docs' sections cited by line, and the
  memory card `mu-gap-verdict-20261210` (named card of the ask).
- Selftest battery run this session, all rc0: rwf_spec 14/14, rwf_run
  12/12, dry_run 10/10, receipt_collect 10/10, registry 9/9,
  task_ledger 14/14, task_intake 14/14, prm_close PASS (commands in
  `README.md` section 8).
- Official docs were read only (no file under the bundled-skills path
  was modified); line numbers cite the files as found on 2026-12-12.
