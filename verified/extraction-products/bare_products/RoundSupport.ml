open Datatypes
open Nat

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val forallb_true_all : __ **)

let forallb_true_all =
  __

(** val implb_true_cases : __ **)

let implb_true_cases =
  __

(** val count_with : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> nat **)

let rec count_with eqb x = function
| Coq_nil -> O
| Coq_cons (y, t) ->
  add (match eqb x y with
       | Coq_true -> S O
       | Coq_false -> O)
    (count_with eqb x t)

(** val count_with_in_pos : __ **)

let count_with_in_pos =
  __

(** val count_with_pos_in : __ **)

let count_with_pos_in =
  __

(** val count_with_le1_nodup : __ **)

let count_with_le1_nodup =
  __
