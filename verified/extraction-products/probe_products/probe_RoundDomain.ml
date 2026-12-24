
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type bool =
| True
| False

(** val implb : bool -> bool -> bool **)

let implb b1 b2 =
  match b1 with
  | True -> b2
  | False -> True

(** val negb : bool -> bool **)

let negb = function
| True -> False
| False -> True

type nat =
| O
| S of nat

type ('a, 'b) prod =
| Pair of 'a * 'b

(** val snd : ('a1, 'a2) prod -> 'a2 **)

let snd = function
| Pair (_, y) -> y

type 'a list =
| Nil
| Cons of 'a * 'a list

(** val app : 'a1 list -> 'a1 list -> 'a1 list **)

let rec app l m =
  match l with
  | Nil -> m
  | Cons (a, l1) -> Cons (a, (app l1 m))

type sumbool =
| Left
| Right

(** val add : nat -> nat -> nat **)

let rec add n m =
  match n with
  | O -> m
  | S p -> S (add p m)

(** val bool_dec : bool -> bool -> sumbool **)

let bool_dec b1 b2 =
  match b1 with
  | True -> (match b2 with
             | True -> Left
             | False -> Right)
  | False -> (match b2 with
              | True -> Right
              | False -> Left)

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

  (** val leb : nat -> nat -> bool **)

  let rec leb n m =
    match n with
    | O -> True
    | S n' -> (match m with
               | O -> False
               | S m' -> leb n' m')
 end

(** val map : ('a1 -> 'a2) -> 'a1 list -> 'a2 list **)

let rec map f = function
| Nil -> Nil
| Cons (a, l0) -> Cons ((f a), (map f l0))

(** val concat : 'a1 list list -> 'a1 list **)

let rec concat = function
| Nil -> Nil
| Cons (x, l0) -> app x (concat l0)

(** val existsb : ('a1 -> bool) -> 'a1 list -> bool **)

let rec existsb f = function
| Nil -> False
| Cons (a, l0) -> (match f a with
                   | True -> True
                   | False -> existsb f l0)

(** val forallb : ('a1 -> bool) -> 'a1 list -> bool **)

let rec forallb f = function
| Nil -> True
| Cons (a, l0) -> (match f a with
                   | True -> forallb f l0
                   | False -> False)

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

(** val ascii_dec : ascii -> ascii -> sumbool **)

let ascii_dec a b =
  let Ascii (b0, b1, b2, b3, b4, b5, b6, b7) = a in
  let Ascii (b8, b9, b10, b11, b12, b13, b14, b15) = b in
  (match bool_dec b0 b8 with
   | Left ->
     (match bool_dec b1 b9 with
      | Left ->
        (match bool_dec b2 b10 with
         | Left ->
           (match bool_dec b3 b11 with
            | Left ->
              (match bool_dec b4 b12 with
               | Left ->
                 (match bool_dec b5 b13 with
                  | Left ->
                    (match bool_dec b6 b14 with
                     | Left -> bool_dec b7 b15
                     | Right -> Right)
                  | Right -> Right)
               | Right -> Right)
            | Right -> Right)
         | Right -> Right)
      | Right -> Right)
   | Right -> Right)

type string =
| EmptyString
| String of ascii * string

(** val string_dec : string -> string -> sumbool **)

let rec string_dec s x =
  match s with
  | EmptyString -> (match x with
                    | EmptyString -> Left
                    | String (_, _) -> Right)
  | String (a, s0) ->
    (match x with
     | EmptyString -> Right
     | String (a0, s1) ->
       (match ascii_dec a a0 with
        | Left -> string_dec s0 s1
        | Right -> Right))

(** val count_with : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> nat **)

let rec count_with eqb0 x = function
| Nil -> O
| Cons (y, t) ->
  add (match eqb0 x y with
       | True -> S O
       | False -> O) (count_with eqb0 x t)

type unit_id = string

type judge_id = string

type seed_id = string

(** val str_eqb : string -> string -> bool **)

let str_eqb a b =
  match string_dec a b with
  | Left -> True
  | Right -> False

(** val str_eqb_true : __ **)

let str_eqb_true =
  __

(** val unit_in : unit_id -> unit_id list -> bool **)

let unit_in u us =
  existsb (fun v -> str_eqb u v) us

(** val unit_in_true : __ **)

let unit_in_true =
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
    | True -> Nat.leb k pack_total
    | False -> False) (cast_orders rows)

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
              | True -> cast_order_range_check pack_total rows
              | False -> False with
        | True -> seeds_truth_false_check rows
        | False -> False with
  | True -> seed_units_unique_check rows
  | False -> False

(** val labels_wf : label_row list -> bool **)

let labels_wf ls =
  forallb (fun u -> Nat.eqb (unit_count u (label_units ls)) (S O))
    (label_units ls)

(** val seed_label_cross_check : seed_row list -> label_row list -> bool **)

let seed_label_cross_check rows ls =
  match forallb (fun u -> Nat.eqb (unit_count u (label_units ls)) (S O))
          (seed_units rows) with
  | True ->
    forallb (fun lr ->
      implb (unit_in lr.label_unit (seed_units rows)) (negb lr.label_value))
      ls
  | False -> False

(** val packs_wf : unit_id list -> bool **)

let packs_wf packs =
  forallb (fun u -> Nat.eqb (unit_count u packs) (S O)) packs

(** val judge_assign_wf : unit_id list -> judge_assignment list -> bool **)

let judge_assign_wf packs assign =
  match match forallb (fun u ->
                Nat.eqb (unit_count u (assigned_units assign)) (S O)) packs with
        | True -> forallb (fun u -> unit_in u packs) (assigned_units assign)
        | False -> False with
  | True ->
    forallb (fun ja ->
      forallb (fun u -> Nat.leb (unit_count u (snd ja)) (S O)) (snd ja))
      assign
  | False -> False
