open Route_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val route_decide : verdict -> grade -> confidence -> route **)

let route_decide v g c =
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

(** val det_grid27_route : verdict -> grade -> confidence -> route **)

let det_grid27_route v g c =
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

(** val route_decide_deterministic : __ **)

let route_decide_deterministic =
  __

(** val route_decide_grid27_agrees : __ **)

let route_decide_grid27_agrees =
  __

(** val route_decide_transport : __ **)

let route_decide_transport =
  __

(** val route_decide_same_triple_same_route : __ **)

let route_decide_same_triple_same_route =
  __

(** val route_decide_in_vocabulary : __ **)

let route_decide_in_vocabulary =
  __
