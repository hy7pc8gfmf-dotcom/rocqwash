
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

(** val advance_cluster :
    plan_verdict -> gap_totals -> (step, phase) prod option **)

let advance_cluster v g =
  match v with
  | Verdict_due -> Some (Pair (Step_cluster, (Ph_after_cluster g)))
  | _ -> None

(** val advance_render : gap_totals -> (step, phase) prod option **)

let advance_render = function
| Gaps_zero -> None
| Gaps_positive -> Some (Pair (Step_render_gaps, Ph_after_render))

(** val advance_ingest :
    stop_mode -> backfill_state -> (step, phase) prod option **)

let advance_ingest s b =
  match s with
  | Stop_data -> None
  | Stop_human ->
    (match b with
     | Backfill_absent -> None
     | Backfill_present -> Some (Pair (Step_ingest, Ph_after_ingest)))

(** val advance :
    phase -> plan_verdict -> gap_totals -> stop_mode -> backfill_state ->
    (step, phase) prod option **)

let advance p v g s b =
  match p with
  | Ph_entry -> Some (Pair (Step_plan, (Ph_after_plan v)))
  | Ph_after_plan v' -> advance_cluster v' g
  | Ph_after_cluster g' -> advance_render g'
  | Ph_after_render -> Some (Pair (Step_emit, (Ph_after_emit (s, b))))
  | Ph_after_emit (s', b') -> advance_ingest s' b'
  | Ph_after_ingest -> None
