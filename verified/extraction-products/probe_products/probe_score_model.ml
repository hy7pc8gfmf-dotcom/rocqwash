
type bool =
| True
| False

(** val negb : bool -> bool **)

let negb = function
| True -> False
| False -> True

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type 'a list =
| Nil
| Cons of 'a * 'a list

(** val length : 'a1 list -> nat **)

let rec length = function
| Nil -> O
| Cons (_, l') -> S (length l')

type positive =
| XI of positive
| XO of positive
| XH

type z =
| Z0
| Zpos of positive
| Zneg of positive

module Nat =
 struct
  (** val eqb : nat -> nat -> bool **)

  let rec eqb n m =
    match n with
    | O -> (match m with
            | O -> True
            | S _ -> False)
    | S n' -> (match m with
               | O -> False
               | S m' -> eqb n' m')
 end

module Pos =
 struct
  (** val succ : positive -> positive **)

  let rec succ = function
  | XI p -> XO (succ p)
  | XO p -> XI p
  | XH -> XO XH

  (** val of_succ_nat : nat -> positive **)

  let rec of_succ_nat = function
  | O -> XH
  | S x -> succ (of_succ_nat x)
 end

module Coq_Pos =
 struct
  (** val succ : positive -> positive **)

  let rec succ = function
  | XI p -> XO (succ p)
  | XO p -> XI p
  | XH -> XO XH

  (** val of_succ_nat : nat -> positive **)

  let rec of_succ_nat = function
  | O -> XH
  | S x -> succ (of_succ_nat x)
 end

module Z =
 struct
  (** val of_nat : nat -> z **)

  let of_nat = function
  | O -> Z0
  | S n0 -> Zpos (Pos.of_succ_nat n0)
 end

(** val fold_right : ('a2 -> 'a1 -> 'a1) -> 'a1 -> 'a2 list -> 'a1 **)

let rec fold_right f a0 = function
| Nil -> a0
| Cons (b, l0) -> f b (fold_right f a0 l0)

(** val filter : ('a1 -> bool) -> 'a1 list -> 'a1 list **)

let rec filter f = function
| Nil -> Nil
| Cons (x, l0) ->
  (match f x with
   | True -> Cons (x, (filter f l0))
   | False -> filter f l0)

type q = { qnum : z; qden : positive }

type verdict =
| MATCH
| MISMATCH
| REFUSAL
| SEAT_FAILED

type score_row = { row_verdict : verdict; row_label : bool }

(** val row_decided : score_row -> bool **)

let row_decided r =
  match r.row_verdict with
  | MATCH -> True
  | MISMATCH -> True
  | _ -> False

(** val row_agree : score_row -> bool **)

let row_agree r =
  match row_decided r with
  | True ->
    (match r.row_verdict with
     | MATCH -> r.row_label
     | MISMATCH -> negb r.row_label
     | _ -> False)
  | False -> False

(** val row_false_green : score_row -> bool **)

let row_false_green r =
  match r.row_verdict with
  | MATCH -> negb r.row_label
  | _ -> False

(** val row_false_cut : score_row -> bool **)

let row_false_cut r =
  match r.row_verdict with
  | MISMATCH -> r.row_label
  | _ -> False

(** val row_is_refusal : score_row -> bool **)

let row_is_refusal r =
  match r.row_verdict with
  | REFUSAL -> True
  | _ -> False

(** val row_is_seat_failed : score_row -> bool **)

let row_is_seat_failed r =
  match r.row_verdict with
  | SEAT_FAILED -> True
  | _ -> False

(** val count_rows_pred : (score_row -> bool) -> score_row list -> nat **)

let count_rows_pred f rows =
  fold_right (fun r acc -> match f r with
                           | True -> S acc
                           | False -> acc) O rows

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

(** val agreement_rate : score_row list -> q option **)

let agreement_rate rows =
  match (metrics rows).cnt_decided with
  | O -> None
  | S d ->
    Some { qnum = (Z.of_nat (metrics rows).cnt_agree); qden =
      (Coq_Pos.of_succ_nat d) }

(** val refusal_rate : score_row list -> q option **)

let refusal_rate rows =
  match (metrics rows).cnt_rows with
  | O -> None
  | S n ->
    Some { qnum = (Z.of_nat (metrics rows).cnt_refused); qden =
      (Coq_Pos.of_succ_nat n) }

(** val row_of : verdict -> bool -> score_row **)

let row_of v lab =
  { row_verdict = v; row_label = lab }
