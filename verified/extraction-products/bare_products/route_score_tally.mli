open Datatypes
open Nat
open Route_model
open Route_prelude

type __ = Obj.t

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

val shared_verdict_eqb : shared_verdict -> shared_verdict -> bool

type shared_row = { row_verdict : shared_verdict; row_grade : grade;
                    row_confidence : confidence; row_label : bool }

val route_decide4 : shared_verdict -> grade -> confidence -> route

val route_tally1 : route -> shared_row -> nat

val route_tally : route -> shared_row list -> nat

val score_cnt1 : shared_verdict -> shared_row -> nat

val score_cnt : shared_verdict -> shared_row list -> nat

val count_row_grade : grade -> shared_row -> nat

val count_match_with_grade : shared_row list -> grade -> nat

val route_tally_total : shared_row list -> nat

val score_cnt_total : shared_row list -> nat

val add_shuffle0_own : __

val add4_regroup : __

val add6_regroup : __

val add8_regroup : __

val route_tally_cons : __

val score_cnt_cons : __

val count_match_with_grade_cons : __

val row_escalate_counts_as_mismatch : __

val row_release_spot_counts_as_match_g1g2 : __

val row_full_audit_refines : __

val row_match_channel_partition : __

val row_channels_sum_to_one : __

val row_verdicts_sum_to_one : __

val coq_T_F6_escalate_equals_mismatch_count : __

val coq_T_F6_release_spotcheck_equals_match_g1g2 : __

val coq_T_F6_full_audit_refinement : __

val coq_T_F6_match_channel_partition : __

val route_tally_total_length : __

val score_cnt_total_length : __

val coq_T_F6_total_rows_join : __

val rows_c : shared_row list

val coq_T_F6_rows_c_route_counts : __

val coq_T_F6_rows_c_score_counts : __

val coq_T_F6_rows_c_totals : __

val row4 : shared_verdict -> grade -> confidence -> shared_row

val rows_grid28 : shared_row list

val coq_T_F6_rows_grid28_route_counts : __

val coq_T_F6_rows_grid28_score_counts : __

val coq_T_F6_rows_grid28_totals : __
