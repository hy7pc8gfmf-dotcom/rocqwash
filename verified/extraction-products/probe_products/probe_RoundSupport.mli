
type __ = Obj.t

type bool =
| True
| False

type nat =
| O
| S of nat

type 'a list =
| Nil
| Cons of 'a * 'a list

val add : nat -> nat -> nat

val forallb_true_all : __

val implb_true_cases : __

val count_with : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> nat

val count_with_pos_in : __

val count_with_le1_nodup : __
