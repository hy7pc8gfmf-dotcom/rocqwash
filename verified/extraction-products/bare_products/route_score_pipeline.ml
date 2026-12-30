open Datatypes

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type step =
| Step_plan
| Step_cluster
| Step_render_gaps
| Step_emit
| Step_ingest

(** val canonical_steps : step list **)

let canonical_steps =
  Coq_cons (Step_plan, (Coq_cons (Step_cluster, (Coq_cons (Step_render_gaps,
    (Coq_cons (Step_emit, (Coq_cons (Step_ingest, Coq_nil)))))))))

(** val step_eqb : step -> step -> bool **)

let step_eqb x y =
  match x with
  | Step_plan -> (match y with
                  | Step_plan -> Coq_true
                  | _ -> Coq_false)
  | Step_cluster -> (match y with
                     | Step_cluster -> Coq_true
                     | _ -> Coq_false)
  | Step_render_gaps ->
    (match y with
     | Step_render_gaps -> Coq_true
     | _ -> Coq_false)
  | Step_emit -> (match y with
                  | Step_emit -> Coq_true
                  | _ -> Coq_false)
  | Step_ingest -> (match y with
                    | Step_ingest -> Coq_true
                    | _ -> Coq_false)

(** val step_eqb_true : __ **)

let step_eqb_true =
  __

(** val mem_by : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> bool **)

let rec mem_by eqb x = function
| Coq_nil -> Coq_false
| Coq_cons (y, ys) ->
  (match eqb x y with
   | Coq_true -> Coq_true
   | Coq_false -> mem_by eqb x ys)

(** val mem_step : step -> step list -> bool **)

let mem_step x xs =
  mem_by step_eqb x xs

(** val andb_true_both : __ **)

let andb_true_both =
  __

(** val mem_by_cons : __ **)

let mem_by_cons =
  __

(** val mem_by_firstn_subset : __ **)

let mem_by_firstn_subset =
  __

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
  | Verdict_due -> Some (Coq_pair (Step_cluster, (Ph_after_cluster g)))
  | _ -> None

(** val advance_render : gap_totals -> (step, phase) prod option **)

let advance_render = function
| Gaps_zero -> None
| Gaps_positive -> Some (Coq_pair (Step_render_gaps, Ph_after_render))

(** val advance_ingest :
    stop_mode -> backfill_state -> (step, phase) prod option **)

let advance_ingest s b =
  match s with
  | Stop_data -> None
  | Stop_human ->
    (match b with
     | Backfill_absent -> None
     | Backfill_present -> Some (Coq_pair (Step_ingest, Ph_after_ingest)))

(** val advance :
    phase -> plan_verdict -> gap_totals -> stop_mode -> backfill_state ->
    (step, phase) prod option **)

let advance p v g s b =
  match p with
  | Ph_entry -> Some (Coq_pair (Step_plan, (Ph_after_plan v)))
  | Ph_after_plan v' -> advance_cluster v' g
  | Ph_after_cluster g' -> advance_render g'
  | Ph_after_render -> Some (Coq_pair (Step_emit, (Ph_after_emit (s, b))))
  | Ph_after_emit (s', b') -> advance_ingest s' b'
  | Ph_after_ingest -> None

(** val pos_of : phase -> nat **)

let pos_of = function
| Ph_entry -> O
| Ph_after_plan _ -> S O
| Ph_after_cluster _ -> S (S O)
| Ph_after_render -> S (S (S O))
| Ph_after_emit (_, _) -> S (S (S (S O)))
| Ph_after_ingest -> S (S (S (S (S O))))

(** val run_trace :
    nat -> phase -> plan_verdict -> gap_totals -> stop_mode -> backfill_state
    -> step list **)

let rec run_trace fuel p v g s b =
  match fuel with
  | O -> Coq_nil
  | S f ->
    (match advance p v g s b with
     | Some p0 ->
       let Coq_pair (st, p_next) = p0 in
       Coq_cons (st, (run_trace f p_next v g s b))
     | None -> Coq_nil)

(** val run_face_steps :
    plan_verdict -> gap_totals -> stop_mode -> backfill_state -> step list **)

let run_face_steps v g s b =
  run_trace (S (S (S (S (S O))))) Ph_entry v g s b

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

(** val composed_tokens : face_token list **)

let composed_tokens =
  Coq_cons (Tk_tool_scheduler_lite, (Coq_cons (Tk_tool_gap_cluster, (Coq_cons
    (Tk_tool_pipeline_lite, (Coq_cons (Tk_tool_row_render_emit, (Coq_cons
    (Tk_tool_row_render_ingest, Coq_nil)))))))))

(** val code_layer_tokens : face_token list **)

let code_layer_tokens =
  Coq_cons (Tk_clf_row_render_emit_tenpoint, (Coq_cons
    (Tk_clf_row_render_ingest_tenpoint, (Coq_cons
    (Tk_clf_taxonomy_row_integration, (Coq_cons (Tk_clf_apply_pass, (Coq_cons
    (Tk_clf_auto_round_commit_approve, Coq_nil)))))))))

(** val token_eqb : face_token -> face_token -> bool **)

let token_eqb x y =
  match x with
  | Tk_tool_scheduler_lite ->
    (match y with
     | Tk_tool_scheduler_lite -> Coq_true
     | _ -> Coq_false)
  | Tk_tool_gap_cluster ->
    (match y with
     | Tk_tool_gap_cluster -> Coq_true
     | _ -> Coq_false)
  | Tk_tool_pipeline_lite ->
    (match y with
     | Tk_tool_pipeline_lite -> Coq_true
     | _ -> Coq_false)
  | Tk_tool_row_render_emit ->
    (match y with
     | Tk_tool_row_render_emit -> Coq_true
     | _ -> Coq_false)
  | Tk_tool_row_render_ingest ->
    (match y with
     | Tk_tool_row_render_ingest -> Coq_true
     | _ -> Coq_false)
  | Tk_clf_row_render_emit_tenpoint ->
    (match y with
     | Tk_clf_row_render_emit_tenpoint -> Coq_true
     | _ -> Coq_false)
  | Tk_clf_row_render_ingest_tenpoint ->
    (match y with
     | Tk_clf_row_render_ingest_tenpoint -> Coq_true
     | _ -> Coq_false)
  | Tk_clf_taxonomy_row_integration ->
    (match y with
     | Tk_clf_taxonomy_row_integration -> Coq_true
     | _ -> Coq_false)
  | Tk_clf_apply_pass ->
    (match y with
     | Tk_clf_apply_pass -> Coq_true
     | _ -> Coq_false)
  | Tk_clf_auto_round_commit_approve ->
    (match y with
     | Tk_clf_auto_round_commit_approve -> Coq_true
     | _ -> Coq_false)

(** val mem_token : face_token -> face_token list -> bool **)

let mem_token x xs =
  mem_by token_eqb x xs

(** val tool_of_step : step -> face_token **)

let tool_of_step = function
| Step_plan -> Tk_tool_scheduler_lite
| Step_cluster -> Tk_tool_gap_cluster
| Step_render_gaps -> Tk_tool_pipeline_lite
| Step_emit -> Tk_tool_row_render_emit
| Step_ingest -> Tk_tool_row_render_ingest

(** val tokens_disjoint : __ **)

let tokens_disjoint =
  __

(** val is_prefix_of : step list -> step list -> bool **)

let rec is_prefix_of ts canon =
  match ts with
  | Coq_nil -> Coq_true
  | Coq_cons (x, xs) ->
    (match canon with
     | Coq_nil -> Coq_false
     | Coq_cons (y, ys) ->
       (match step_eqb x y with
        | Coq_true -> is_prefix_of xs ys
        | Coq_false -> Coq_false))

(** val length_canonical : __ **)

let length_canonical =
  __

(** val firstn_ge_all : __ **)

let firstn_ge_all =
  __

(** val prefix_firstn_extract : __ **)

let prefix_firstn_extract =
  __

(** val run_trace_prefix_at : __ **)

let run_trace_prefix_at =
  __

(** val pipeline_prefix_no_skip : __ **)

let pipeline_prefix_no_skip =
  __

(** val advance_render_never_stops : __ **)

let advance_render_never_stops =
  __

(** val run_length_classified : __ **)

let run_length_classified =
  __

(** val run_length_no_three : __ **)

let run_length_no_three =
  __

(** val quiet_run_shape : __ **)

let quiet_run_shape =
  __

(** val blocked_run_shape : __ **)

let blocked_run_shape =
  __

(** val zero_gap_run_shape : __ **)

let zero_gap_run_shape =
  __

(** val full_run_shape : __ **)

let full_run_shape =
  __

(** val render_emit_atomic : __ **)

let render_emit_atomic =
  __

(** val mem_ingest_firstn_ge5 : __ **)

let mem_ingest_firstn_ge5 =
  __

(** val gap_to_admission_chain : __ **)

let gap_to_admission_chain =
  __

(** val ingest_is_terminal : __ **)

let ingest_is_terminal =
  __

(** val gate_boundary_data_only : __ **)

let gate_boundary_data_only =
  __

(** val run_never_composes_code_layer : __ **)

let run_never_composes_code_layer =
  __
