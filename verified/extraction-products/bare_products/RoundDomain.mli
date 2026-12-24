open Datatypes
open List
open ListDef
open PeanoNat
open RoundSupport
open Specif
open String

type __ = Obj.t

type unit_id = string

type judge_id = string

type seed_id = string

val str_eqb : string -> string -> bool

val str_eqb_true : __

val str_eqb_refl : __

val str_eqb_false : __

val unit_in : unit_id -> unit_id list -> bool

val unit_in_true : __

val in_unit_in : __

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
