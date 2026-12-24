
type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type ('a, 'b) prod =
| Pair of 'a * 'b

(** val fst : ('a1, 'a2) prod -> 'a1 **)

let fst = function
| Pair (x, _) -> x

(** val snd : ('a1, 'a2) prod -> 'a2 **)

let snd = function
| Pair (_, y) -> y

type verdict =
| MATCH
| MISMATCH
| INSUFFICIENT

type grade =
| G1
| G2
| G3

type confidence =
| HIGH
| MED
| LOW

type route =
| Release
| Spot_check
| Full_audit
| Escalate

type cell = (verdict, (grade, confidence) prod) prod

(** val decide : verdict -> grade -> confidence -> route **)

let decide v g c =
  match v with
  | MATCH ->
    (match g with
     | G1 -> (match c with
              | HIGH -> Release
              | _ -> Spot_check)
     | G2 -> Spot_check
     | G3 -> Full_audit)
  | MISMATCH -> Escalate
  | INSUFFICIENT -> Full_audit

(** val decide_cell : cell -> route **)

let decide_cell z =
  decide (fst z) (fst (snd z)) (snd (snd z))

(** val decide_cell_agrees : __ **)

let decide_cell_agrees =
  __
