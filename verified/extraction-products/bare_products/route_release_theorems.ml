open Datatypes
open Route_model
open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val release_cell : cell **)

let release_cell =
  Coq_pair (MATCH, (Coq_pair (G1, HIGH)))

(** val release_cell_maps_release : __ **)

let release_cell_maps_release =
  __

(** val release_forces_conj : __ **)

let release_forces_conj =
  __

(** val release_forces_cell : __ **)

let release_forces_cell =
  __

(** val release_contrapositive : __ **)

let release_contrapositive =
  __

(** val release_contrapositive_cell : __ **)

let release_contrapositive_cell =
  __

(** val release_dec : __ **)

let release_dec =
  __

(** val non_release_scrutiny_positive : __ **)

let non_release_scrutiny_positive =
  __

type rrow = (cell, route) prod

(** val row27 : rrow list **)

let row27 =
  Coq_cons ((Coq_pair ((Coq_pair (MISMATCH, (Coq_pair (G1, HIGH)))),
    Escalate)), (Coq_cons ((Coq_pair ((Coq_pair (MISMATCH, (Coq_pair (G1,
    MED)))), Escalate)), (Coq_cons ((Coq_pair ((Coq_pair (MISMATCH, (Coq_pair
    (G1, LOW)))), Escalate)), (Coq_cons ((Coq_pair ((Coq_pair (MISMATCH,
    (Coq_pair (G2, HIGH)))), Escalate)), (Coq_cons ((Coq_pair ((Coq_pair
    (MISMATCH, (Coq_pair (G2, MED)))), Escalate)), (Coq_cons ((Coq_pair
    ((Coq_pair (MISMATCH, (Coq_pair (G2, LOW)))), Escalate)), (Coq_cons
    ((Coq_pair ((Coq_pair (MISMATCH, (Coq_pair (G3, HIGH)))), Escalate)),
    (Coq_cons ((Coq_pair ((Coq_pair (MISMATCH, (Coq_pair (G3, MED)))),
    Escalate)), (Coq_cons ((Coq_pair ((Coq_pair (MISMATCH, (Coq_pair (G3,
    LOW)))), Escalate)), (Coq_cons ((Coq_pair ((Coq_pair (INSUFFICIENT,
    (Coq_pair (G1, HIGH)))), Full_audit)), (Coq_cons ((Coq_pair ((Coq_pair
    (INSUFFICIENT, (Coq_pair (G1, MED)))), Full_audit)), (Coq_cons ((Coq_pair
    ((Coq_pair (INSUFFICIENT, (Coq_pair (G1, LOW)))), Full_audit)), (Coq_cons
    ((Coq_pair ((Coq_pair (INSUFFICIENT, (Coq_pair (G2, HIGH)))),
    Full_audit)), (Coq_cons ((Coq_pair ((Coq_pair (INSUFFICIENT, (Coq_pair
    (G2, MED)))), Full_audit)), (Coq_cons ((Coq_pair ((Coq_pair (INSUFFICIENT,
    (Coq_pair (G2, LOW)))), Full_audit)), (Coq_cons ((Coq_pair ((Coq_pair
    (INSUFFICIENT, (Coq_pair (G3, HIGH)))), Full_audit)), (Coq_cons ((Coq_pair
    ((Coq_pair (INSUFFICIENT, (Coq_pair (G3, MED)))), Full_audit)), (Coq_cons
    ((Coq_pair ((Coq_pair (INSUFFICIENT, (Coq_pair (G3, LOW)))), Full_audit)),
    (Coq_cons ((Coq_pair ((Coq_pair (MATCH, (Coq_pair (G1, HIGH)))),
    Release)), (Coq_cons ((Coq_pair ((Coq_pair (MATCH, (Coq_pair (G1, MED)))),
    Spot_check)), (Coq_cons ((Coq_pair ((Coq_pair (MATCH, (Coq_pair (G1,
    LOW)))), Spot_check)), (Coq_cons ((Coq_pair ((Coq_pair (MATCH, (Coq_pair
    (G2, HIGH)))), Spot_check)), (Coq_cons ((Coq_pair ((Coq_pair (MATCH,
    (Coq_pair (G2, MED)))), Spot_check)), (Coq_cons ((Coq_pair ((Coq_pair
    (MATCH, (Coq_pair (G2, LOW)))), Spot_check)), (Coq_cons ((Coq_pair
    ((Coq_pair (MATCH, (Coq_pair (G3, HIGH)))), Full_audit)), (Coq_cons
    ((Coq_pair ((Coq_pair (MATCH, (Coq_pair (G3, MED)))), Full_audit)),
    (Coq_cons ((Coq_pair ((Coq_pair (MATCH, (Coq_pair (G3, LOW)))),
    Full_audit)), Coq_nil)))))))))))))))))))))))))))))))))))))))))))))))))))))

(** val release_row : rrow **)

let release_row =
  Coq_pair (release_cell, Release)

(** val is_release_row : rrow -> bool **)

let is_release_row z =
  route_eqb (snd z) Release

(** val is_release_row_true : __ **)

let is_release_row_true =
  __

(** val row27_length : __ **)

let row27_length =
  __

(** val release_rows_count_one : __ **)

let release_rows_count_one =
  __

(** val release_rows_singleton : __ **)

let release_rows_singleton =
  __

(** val row_function_route : rrow -> route **)

let row_function_route z =
  decide_cell (fst z)

(** val row_table_route : rrow -> route **)

let row_table_route =
  snd

(** val row27_agrees_function : __ **)

let row27_agrees_function =
  __

(** val in_filter_release : __ **)

let in_filter_release =
  __

(** val row27_release_unique : __ **)

let row27_release_unique =
  __
