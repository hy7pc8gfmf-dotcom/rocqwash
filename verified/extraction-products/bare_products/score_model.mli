open BinInt
open BinPos
open Datatypes
open List
open PeanoNat
open QArith_base

type verdict =
| MATCH
| MISMATCH
| REFUSAL
| SEAT_FAILED

type score_row = { row_verdict : verdict; row_label : bool }

val row_decided : score_row -> bool

val row_agree : score_row -> bool

val row_false_green : score_row -> bool

val row_false_cut : score_row -> bool

val row_is_refusal : score_row -> bool

val row_is_seat_failed : score_row -> bool

val count_rows_pred : (score_row -> bool) -> score_row list -> nat

type score_counts = { cnt_rows : nat; cnt_decided : nat; cnt_refused : 
                      nat; cnt_seat_failed : nat; cnt_agree : nat;
                      cnt_false_green : nat; cnt_false_cut : nat }

val metrics : score_row list -> score_counts

val label_true_rows : score_row list -> score_row list

val label_false_rows : score_row list -> score_row list

val per_label_true : score_row list -> score_counts

val per_label_false : score_row list -> score_counts

val zero_tolerance_ok : score_counts -> bool

val agreement_rate : score_row list -> coq_Q option

val refusal_rate : score_row list -> coq_Q option

val row_of : verdict -> bool -> score_row
