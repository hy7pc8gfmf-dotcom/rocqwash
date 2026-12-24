
type __ = Obj.t

type bool =
| True
| False

val implb : bool -> bool -> bool

val negb : bool -> bool

type nat =
| O
| S of nat

type ('a, 'b) prod =
| Pair of 'a * 'b

val snd : ('a1, 'a2) prod -> 'a2

type 'a list =
| Nil
| Cons of 'a * 'a list

val app : 'a1 list -> 'a1 list -> 'a1 list

type sumbool =
| Left
| Right

val add : nat -> nat -> nat

val bool_dec : bool -> bool -> sumbool

module Nat :
 sig
  val eqb : nat -> nat -> bool

  val leb : nat -> nat -> bool
 end

val map : ('a1 -> 'a2) -> 'a1 list -> 'a2 list

val concat : 'a1 list list -> 'a1 list

val existsb : ('a1 -> bool) -> 'a1 list -> bool

val forallb : ('a1 -> bool) -> 'a1 list -> bool

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

val ascii_dec : ascii -> ascii -> sumbool

type string =
| EmptyString
| String of ascii * string

val string_dec : string -> string -> sumbool

val count_with : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> nat

type unit_id = string

type judge_id = string

type seed_id = string

val str_eqb : string -> string -> bool

val str_eqb_true : __

val unit_in : unit_id -> unit_id list -> bool

val unit_in_true : __

val unit_in_iff : __

val unit_count : unit_id -> unit_id list -> nat

type seed_row = { seed_key : seed_id; seed_unit : unit_id; seed_truth : 
                  bool; cast_order : nat; seed_note : string }

type label_row = { label_unit : unit_id; label_value : bool }

type judge_assignment = (judge_id, unit_id list) prod

val assigned_units : judge_assignment list -> unit_id list

val seed_units : seed_row list -> unit_id list

val cast_orders : seed_row list -> nat list

val label_units : label_row list -> unit_id list

val cast_order_unique_check : seed_row list -> bool

val cast_order_range_check : nat -> seed_row list -> bool

val seeds_truth_false_check : seed_row list -> bool

val seed_units_unique_check : seed_row list -> bool

val seeds_wf : nat -> seed_row list -> bool

val labels_wf : label_row list -> bool

val seed_label_cross_check : seed_row list -> label_row list -> bool

val packs_wf : unit_id list -> bool

val judge_assign_wf : unit_id list -> judge_assignment list -> bool
