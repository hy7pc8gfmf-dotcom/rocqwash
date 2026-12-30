
type bool =
| True
| False

val negb : bool -> bool

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type 'a list =
| Nil
| Cons of 'a * 'a list

val length : 'a1 list -> nat

type positive =
| XI of positive
| XO of positive
| XH

type z =
| Z0
| Zpos of positive
| Zneg of positive

module Nat :
 sig
  val eqb : nat -> nat -> bool
 end

module Pos :
 sig
  val succ : positive -> positive

  val of_succ_nat : nat -> positive
 end

module Coq_Pos :
 sig
  val succ : positive -> positive

  val of_succ_nat : nat -> positive
 end

module Z :
 sig
  val of_nat : nat -> z
 end

val fold_right : ('a2 -> 'a1 -> 'a1) -> 'a1 -> 'a2 list -> 'a1

val filter : ('a1 -> bool) -> 'a1 list -> 'a1 list

type q = { qnum : z; qden : positive }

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

val agreement_rate : score_row list -> q option

val refusal_rate : score_row list -> q option

val row_of : verdict -> bool -> score_row
