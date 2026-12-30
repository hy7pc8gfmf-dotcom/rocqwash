open Datatypes
open Route_model
open Route_prelude
open Route_score_prelude

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

(** val route_decide4 : shared_verdict -> grade -> confidence -> route **)

let route_decide4 v g c =
  match to_route_verdict v with
  | Some w -> decide w g c
  | None -> Full_audit

(** val coq_T_F2_seat_failed_floor : __ **)

let coq_T_F2_seat_failed_floor =
  __

(** val coq_T_F2_never_scrutiny_below_floor : __ **)

let coq_T_F2_never_scrutiny_below_floor =
  __
