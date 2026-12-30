open Datatypes
open Nat
open Route_model
open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

(** val shared_verdict_eqb : shared_verdict -> shared_verdict -> bool **)

let shared_verdict_eqb a b =
  match a with
  | SV_MATCH -> (match b with
                 | SV_MATCH -> Coq_true
                 | _ -> Coq_false)
  | SV_MISMATCH -> (match b with
                    | SV_MISMATCH -> Coq_true
                    | _ -> Coq_false)
  | SV_INSUFFICIENT ->
    (match b with
     | SV_INSUFFICIENT -> Coq_true
     | _ -> Coq_false)
  | SV_SEAT_FAILED ->
    (match b with
     | SV_SEAT_FAILED -> Coq_true
     | _ -> Coq_false)

type shared_row = { row_verdict : shared_verdict; row_grade : grade;
                    row_confidence : confidence; row_label : bool }

(** val route_decide4 : shared_verdict -> grade -> confidence -> route **)

let route_decide4 v g c =
  match v with
  | SV_MATCH -> decide MATCH g c
  | SV_MISMATCH -> decide MISMATCH g c
  | SV_INSUFFICIENT -> decide INSUFFICIENT g c
  | SV_SEAT_FAILED -> Full_audit

(** val route_tally1 : route -> shared_row -> nat **)

let route_tally1 rt r =
  match route_eqb (route_decide4 r.row_verdict r.row_grade r.row_confidence)
          rt with
  | Coq_true -> S O
  | Coq_false -> O

(** val route_tally : route -> shared_row list -> nat **)

let rec route_tally rt = function
| Coq_nil -> O
| Coq_cons (r, rs) -> add (route_tally1 rt r) (route_tally rt rs)

(** val score_cnt1 : shared_verdict -> shared_row -> nat **)

let score_cnt1 v r =
  match shared_verdict_eqb r.row_verdict v with
  | Coq_true -> S O
  | Coq_false -> O

(** val score_cnt : shared_verdict -> shared_row list -> nat **)

let rec score_cnt v = function
| Coq_nil -> O
| Coq_cons (r, rs) -> add (score_cnt1 v r) (score_cnt v rs)

(** val count_row_grade : grade -> shared_row -> nat **)

let count_row_grade g r =
  match match shared_verdict_eqb r.row_verdict SV_MATCH with
        | Coq_true -> grade_eqb r.row_grade g
        | Coq_false -> Coq_false with
  | Coq_true -> S O
  | Coq_false -> O

(** val count_match_with_grade : shared_row list -> grade -> nat **)

let rec count_match_with_grade rows g =
  match rows with
  | Coq_nil -> O
  | Coq_cons (r, rs) ->
    add (count_row_grade g r) (count_match_with_grade rs g)

(** val route_tally_total : shared_row list -> nat **)

let route_tally_total rows =
  add (route_tally Release rows)
    (add (route_tally Spot_check rows)
      (add (route_tally Full_audit rows) (route_tally Escalate rows)))

(** val score_cnt_total : shared_row list -> nat **)

let score_cnt_total rows =
  add (score_cnt SV_MATCH rows)
    (add (score_cnt SV_MISMATCH rows)
      (add (score_cnt SV_INSUFFICIENT rows) (score_cnt SV_SEAT_FAILED rows)))

(** val add_shuffle0_own : __ **)

let add_shuffle0_own =
  __

(** val add4_regroup : __ **)

let add4_regroup =
  __

(** val add6_regroup : __ **)

let add6_regroup =
  __

(** val add8_regroup : __ **)

let add8_regroup =
  __

(** val route_tally_cons : __ **)

let route_tally_cons =
  __

(** val score_cnt_cons : __ **)

let score_cnt_cons =
  __

(** val count_match_with_grade_cons : __ **)

let count_match_with_grade_cons =
  __

(** val row_escalate_counts_as_mismatch : __ **)

let row_escalate_counts_as_mismatch =
  __

(** val row_release_spot_counts_as_match_g1g2 : __ **)

let row_release_spot_counts_as_match_g1g2 =
  __

(** val row_full_audit_refines : __ **)

let row_full_audit_refines =
  __

(** val row_match_channel_partition : __ **)

let row_match_channel_partition =
  __

(** val row_channels_sum_to_one : __ **)

let row_channels_sum_to_one =
  __

(** val row_verdicts_sum_to_one : __ **)

let row_verdicts_sum_to_one =
  __

(** val coq_T_F6_escalate_equals_mismatch_count : __ **)

let coq_T_F6_escalate_equals_mismatch_count =
  __

(** val coq_T_F6_release_spotcheck_equals_match_g1g2 : __ **)

let coq_T_F6_release_spotcheck_equals_match_g1g2 =
  __

(** val coq_T_F6_full_audit_refinement : __ **)

let coq_T_F6_full_audit_refinement =
  __

(** val coq_T_F6_match_channel_partition : __ **)

let coq_T_F6_match_channel_partition =
  __

(** val route_tally_total_length : __ **)

let route_tally_total_length =
  __

(** val score_cnt_total_length : __ **)

let score_cnt_total_length =
  __

(** val coq_T_F6_total_rows_join : __ **)

let coq_T_F6_total_rows_join =
  __

(** val rows_c : shared_row list **)

let rows_c =
  Coq_cons ({ row_verdict = SV_MATCH; row_grade = G1; row_confidence = HIGH;
    row_label = Coq_true }, (Coq_cons ({ row_verdict = SV_MATCH; row_grade =
    G1; row_confidence = MED; row_label = Coq_false }, (Coq_cons
    ({ row_verdict = SV_MISMATCH; row_grade = G2; row_confidence = LOW;
    row_label = Coq_true }, (Coq_cons ({ row_verdict = SV_INSUFFICIENT;
    row_grade = G3; row_confidence = MED; row_label = Coq_false }, (Coq_cons
    ({ row_verdict = SV_SEAT_FAILED; row_grade = G1; row_confidence = HIGH;
    row_label = Coq_true }, Coq_nil)))))))))

(** val coq_T_F6_rows_c_route_counts : __ **)

let coq_T_F6_rows_c_route_counts =
  __

(** val coq_T_F6_rows_c_score_counts : __ **)

let coq_T_F6_rows_c_score_counts =
  __

(** val coq_T_F6_rows_c_totals : __ **)

let coq_T_F6_rows_c_totals =
  __

(** val row4 : shared_verdict -> grade -> confidence -> shared_row **)

let row4 v g c =
  { row_verdict = v; row_grade = g; row_confidence = c; row_label = Coq_true }

(** val rows_grid28 : shared_row list **)

let rows_grid28 =
  Coq_cons ((row4 SV_MISMATCH G1 HIGH), (Coq_cons ((row4 SV_MISMATCH G1 MED),
    (Coq_cons ((row4 SV_MISMATCH G1 LOW), (Coq_cons
    ((row4 SV_MISMATCH G2 HIGH), (Coq_cons ((row4 SV_MISMATCH G2 MED),
    (Coq_cons ((row4 SV_MISMATCH G2 LOW), (Coq_cons
    ((row4 SV_MISMATCH G3 HIGH), (Coq_cons ((row4 SV_MISMATCH G3 MED),
    (Coq_cons ((row4 SV_MISMATCH G3 LOW), (Coq_cons
    ((row4 SV_INSUFFICIENT G1 HIGH), (Coq_cons ((row4 SV_INSUFFICIENT G1 MED),
    (Coq_cons ((row4 SV_INSUFFICIENT G1 LOW), (Coq_cons
    ((row4 SV_INSUFFICIENT G2 HIGH), (Coq_cons ((row4 SV_INSUFFICIENT G2 MED),
    (Coq_cons ((row4 SV_INSUFFICIENT G2 LOW), (Coq_cons
    ((row4 SV_INSUFFICIENT G3 HIGH), (Coq_cons ((row4 SV_INSUFFICIENT G3 MED),
    (Coq_cons ((row4 SV_INSUFFICIENT G3 LOW), (Coq_cons
    ((row4 SV_MATCH G1 HIGH), (Coq_cons ((row4 SV_MATCH G1 MED), (Coq_cons
    ((row4 SV_MATCH G1 LOW), (Coq_cons ((row4 SV_MATCH G2 HIGH), (Coq_cons
    ((row4 SV_MATCH G2 MED), (Coq_cons ((row4 SV_MATCH G2 LOW), (Coq_cons
    ((row4 SV_MATCH G3 HIGH), (Coq_cons ((row4 SV_MATCH G3 MED), (Coq_cons
    ((row4 SV_MATCH G3 LOW), (Coq_cons ({ row_verdict = SV_SEAT_FAILED;
    row_grade = G1; row_confidence = HIGH; row_label = Coq_false },
    Coq_nil)))))))))))))))))))))))))))))))))))))))))))))))))))))))

(** val coq_T_F6_rows_grid28_route_counts : __ **)

let coq_T_F6_rows_grid28_route_counts =
  __

(** val coq_T_F6_rows_grid28_score_counts : __ **)

let coq_T_F6_rows_grid28_score_counts =
  __

(** val coq_T_F6_rows_grid28_totals : __ **)

let coq_T_F6_rows_grid28_totals =
  __
