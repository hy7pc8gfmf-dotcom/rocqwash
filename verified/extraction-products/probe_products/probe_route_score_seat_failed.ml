
type 'a option =
| Some of 'a
| None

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

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

(** val to_route_verdict : shared_verdict -> verdict option **)

let to_route_verdict = function
| SV_MATCH -> Some MATCH
| SV_MISMATCH -> Some MISMATCH
| SV_INSUFFICIENT -> Some INSUFFICIENT
| SV_SEAT_FAILED -> None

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

(** val route_decide4 : shared_verdict -> grade -> confidence -> route **)

let route_decide4 v g c =
  match to_route_verdict v with
  | Some w -> decide w g c
  | None -> Full_audit
