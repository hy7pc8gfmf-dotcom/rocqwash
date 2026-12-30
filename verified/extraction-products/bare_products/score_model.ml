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

(** val row_decided : score_row -> bool **)

let row_decided r =
  match r.row_verdict with
  | MATCH -> Coq_true
  | MISMATCH -> Coq_true
  | _ -> Coq_false

(** val row_agree : score_row -> bool **)

let row_agree r =
  match row_decided r with
  | Coq_true ->
    (match r.row_verdict with
     | MATCH -> r.row_label
     | MISMATCH -> negb r.row_label
     | _ -> Coq_false)
  | Coq_false -> Coq_false

(** val row_false_green : score_row -> bool **)

let row_false_green r =
  match r.row_verdict with
  | MATCH -> negb r.row_label
  | _ -> Coq_false

(** val row_false_cut : score_row -> bool **)

let row_false_cut r =
  match r.row_verdict with
  | MISMATCH -> r.row_label
  | _ -> Coq_false

(** val row_is_refusal : score_row -> bool **)

let row_is_refusal r =
  match r.row_verdict with
  | REFUSAL -> Coq_true
  | _ -> Coq_false

(** val row_is_seat_failed : score_row -> bool **)

let row_is_seat_failed r =
  match r.row_verdict with
  | SEAT_FAILED -> Coq_true
  | _ -> Coq_false

(** val count_rows_pred : (score_row -> bool) -> score_row list -> nat **)

let count_rows_pred f rows =
  fold_right (fun r acc ->
    match f r with
    | Coq_true -> S acc
    | Coq_false -> acc) O rows

type score_counts = { cnt_rows : nat; cnt_decided : nat; cnt_refused : 
                      nat; cnt_seat_failed : nat; cnt_agree : nat;
                      cnt_false_green : nat; cnt_false_cut : nat }

(** val metrics : score_row list -> score_counts **)

let metrics rows =
  { cnt_rows = (length rows); cnt_decided =
    (count_rows_pred row_decided rows); cnt_refused =
    (count_rows_pred row_is_refusal rows); cnt_seat_failed =
    (count_rows_pred row_is_seat_failed rows); cnt_agree =
    (count_rows_pred row_agree rows); cnt_false_green =
    (count_rows_pred row_false_green rows); cnt_false_cut =
    (count_rows_pred row_false_cut rows) }

(** val label_true_rows : score_row list -> score_row list **)

let label_true_rows rows =
  filter (fun r -> r.row_label) rows

(** val label_false_rows : score_row list -> score_row list **)

let label_false_rows rows =
  filter (fun r -> negb r.row_label) rows

(** val per_label_true : score_row list -> score_counts **)

let per_label_true rows =
  metrics (label_true_rows rows)

(** val per_label_false : score_row list -> score_counts **)

let per_label_false rows =
  metrics (label_false_rows rows)

(** val zero_tolerance_ok : score_counts -> bool **)

let zero_tolerance_ok c =
  Nat.eqb c.cnt_false_green O

(** val agreement_rate : score_row list -> coq_Q option **)

let agreement_rate rows =
  match (metrics rows).cnt_decided with
  | O -> None
  | S d ->
    Some { coq_Qnum = (Z.of_nat (metrics rows).cnt_agree); coq_Qden =
      (Pos.of_succ_nat d) }

(** val refusal_rate : score_row list -> coq_Q option **)

let refusal_rate rows =
  match (metrics rows).cnt_rows with
  | O -> None
  | S n ->
    Some { coq_Qnum = (Z.of_nat (metrics rows).cnt_refused); coq_Qden =
      (Pos.of_succ_nat n) }

(** val row_of : verdict -> bool -> score_row **)

let row_of v lab =
  { row_verdict = v; row_label = lab }
