open Datatypes
open List
open ListDef
open PeanoNat
open RoundSupport
open Specif
open String

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type unit_id = string

type judge_id = string

type seed_id = string

(** val str_eqb : string -> string -> bool **)

let str_eqb a b =
  match string_dec a b with
  | Coq_left -> Coq_true
  | Coq_right -> Coq_false

(** val str_eqb_true : __ **)

let str_eqb_true =
  __

(** val str_eqb_refl : __ **)

let str_eqb_refl =
  __

(** val str_eqb_false : __ **)

let str_eqb_false =
  __

(** val unit_in : unit_id -> unit_id list -> bool **)

let unit_in u us =
  existsb (fun v -> str_eqb u v) us

(** val unit_in_true : __ **)

let unit_in_true =
  __

(** val in_unit_in : __ **)

let in_unit_in =
  __

(** val unit_in_iff : __ **)

let unit_in_iff =
  __

(** val unit_count : unit_id -> unit_id list -> nat **)

let unit_count u us =
  count_with str_eqb u us

type seed_row = { seed_key : seed_id; seed_unit : unit_id; seed_truth : 
                  bool; cast_order : nat; seed_note : string }

type label_row = { label_unit : unit_id; label_value : bool }

type judge_assignment = (judge_id, unit_id list) prod

(** val assigned_units : judge_assignment list -> unit_id list **)

let assigned_units assign =
  concat (map snd assign)

(** val seed_units : seed_row list -> unit_id list **)

let seed_units rows =
  map (fun s -> s.seed_unit) rows

(** val cast_orders : seed_row list -> nat list **)

let cast_orders rows =
  map (fun s -> s.cast_order) rows

(** val label_units : label_row list -> unit_id list **)

let label_units ls =
  map (fun l -> l.label_unit) ls

(** val cast_order_unique_check : seed_row list -> bool **)

let cast_order_unique_check rows =
  forallb (fun k -> Nat.eqb (count_with Nat.eqb k (cast_orders rows)) (S O))
    (cast_orders rows)

(** val cast_order_range_check : nat -> seed_row list -> bool **)

let cast_order_range_check pack_total rows =
  forallb (fun k ->
    match Nat.leb (S O) k with
    | Coq_true -> Nat.leb k pack_total
    | Coq_false -> Coq_false) (cast_orders rows)

(** val seeds_truth_false_check : seed_row list -> bool **)

let seeds_truth_false_check rows =
  forallb (fun r -> negb r.seed_truth) rows

(** val seed_units_unique_check : seed_row list -> bool **)

let seed_units_unique_check rows =
  forallb (fun u -> Nat.eqb (unit_count u (seed_units rows)) (S O))
    (seed_units rows)

(** val seeds_wf : nat -> seed_row list -> bool **)

let seeds_wf pack_total rows =
  match match match cast_order_unique_check rows with
              | Coq_true -> cast_order_range_check pack_total rows
              | Coq_false -> Coq_false with
        | Coq_true -> seeds_truth_false_check rows
        | Coq_false -> Coq_false with
  | Coq_true -> seed_units_unique_check rows
  | Coq_false -> Coq_false

(** val labels_wf : label_row list -> bool **)

let labels_wf ls =
  forallb (fun u -> Nat.eqb (unit_count u (label_units ls)) (S O))
    (label_units ls)

(** val seed_label_cross_check : seed_row list -> label_row list -> bool **)

let seed_label_cross_check rows ls =
  match forallb (fun u -> Nat.eqb (unit_count u (label_units ls)) (S O))
          (seed_units rows) with
  | Coq_true ->
    forallb (fun lr ->
      implb (unit_in lr.label_unit (seed_units rows)) (negb lr.label_value))
      ls
  | Coq_false -> Coq_false

(** val packs_wf : unit_id list -> bool **)

let packs_wf packs =
  forallb (fun u -> Nat.eqb (unit_count u packs) (S O)) packs

(** val judge_assign_wf : unit_id list -> judge_assignment list -> bool **)

let judge_assign_wf packs assign =
  match match forallb (fun u ->
                Nat.eqb (unit_count u (assigned_units assign)) (S O)) packs with
        | Coq_true ->
          forallb (fun u -> unit_in u packs) (assigned_units assign)
        | Coq_false -> Coq_false with
  | Coq_true ->
    forallb (fun ja ->
      forallb (fun u -> Nat.leb (unit_count u (snd ja)) (S O)) (snd ja))
      assign
  | Coq_false -> Coq_false
