
type 'a option =
| Some of 'a
| None

type ('a, 'b) prod =
| Pair of 'a * 'b

type step =
| Step_plan
| Step_cluster
| Step_render_gaps
| Step_emit
| Step_ingest

type plan_verdict =
| Verdict_quiet
| Verdict_due
| Verdict_blocked

type gap_totals =
| Gaps_zero
| Gaps_positive

type stop_mode =
| Stop_data
| Stop_human

type backfill_state =
| Backfill_absent
| Backfill_present

type phase =
| Ph_entry
| Ph_after_plan of plan_verdict
| Ph_after_cluster of gap_totals
| Ph_after_render
| Ph_after_emit of stop_mode * backfill_state
| Ph_after_ingest

val advance_cluster : plan_verdict -> gap_totals -> (step, phase) prod option

val advance_render : gap_totals -> (step, phase) prod option

val advance_ingest : stop_mode -> backfill_state -> (step, phase) prod option

val advance :
  phase -> plan_verdict -> gap_totals -> stop_mode -> backfill_state -> (step,
  phase) prod option
