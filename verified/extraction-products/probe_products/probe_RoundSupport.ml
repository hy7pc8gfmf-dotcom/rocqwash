
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type bool =
| True
| False

type nat =
| O
| S of nat

type 'a list =
| Nil
| Cons of 'a * 'a list

(** val add : nat -> nat -> nat **)

let rec add n m =
  match n with
  | O -> m
  | S p -> S (add p m)

(** val forallb_true_all : __ **)

let forallb_true_all =
  __

(** val implb_true_cases : __ **)

let implb_true_cases =
  __

(** val count_with : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> nat **)

let rec count_with eqb x = function
| Nil -> O
| Cons (y, t) ->
  add (match eqb x y with
       | True -> S O
       | False -> O) (count_with eqb x t)

(** val count_with_pos_in : __ **)

let count_with_pos_in =
  __

(** val count_with_le1_nodup : __ **)

let count_with_le1_nodup =
  __
