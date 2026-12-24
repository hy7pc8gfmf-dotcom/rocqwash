open Datatypes
open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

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
