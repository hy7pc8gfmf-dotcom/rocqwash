open Datatypes

type __ = Obj.t

type step =
| Step_plan
| Step_cluster
| Step_render_gaps
| Step_emit
| Step_ingest

val canonical_steps : step list

val step_eqb : step -> step -> bool

val step_eqb_true : __

val mem_by : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> bool

val mem_step : step -> step list -> bool

val andb_true_both : __

val mem_by_cons : __

val mem_by_firstn_subset : __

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

val pos_of : phase -> nat

val run_trace :
  nat -> phase -> plan_verdict -> gap_totals -> stop_mode -> backfill_state ->
  step list

val run_face_steps :
  plan_verdict -> gap_totals -> stop_mode -> backfill_state -> step list

type face_token =
| Tk_tool_scheduler_lite
| Tk_tool_gap_cluster
| Tk_tool_pipeline_lite
| Tk_tool_row_render_emit
| Tk_tool_row_render_ingest
| Tk_clf_row_render_emit_tenpoint
| Tk_clf_row_render_ingest_tenpoint
| Tk_clf_taxonomy_row_integration
| Tk_clf_apply_pass
| Tk_clf_auto_round_commit_approve

val composed_tokens : face_token list

val code_layer_tokens : face_token list

val token_eqb : face_token -> face_token -> bool

val mem_token : face_token -> face_token list -> bool

val tool_of_step : step -> face_token

val tokens_disjoint : __

val is_prefix_of : step list -> step list -> bool

val length_canonical : __

val firstn_ge_all : __

val prefix_firstn_extract : __

val run_trace_prefix_at : __

val pipeline_prefix_no_skip : __

val advance_render_never_stops : __

val run_length_classified : __

val run_length_no_three : __

val quiet_run_shape : __

val blocked_run_shape : __

val zero_gap_run_shape : __

val full_run_shape : __

val render_emit_atomic : __

val mem_ingest_firstn_ge5 : __

val gap_to_admission_chain : __

val ingest_is_terminal : __

val gate_boundary_data_only : __

val run_never_composes_code_layer : __
