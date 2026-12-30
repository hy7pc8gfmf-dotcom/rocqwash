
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

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

(** val route_decide4 : shared_verdict -> grade -> confidence -> route **)

let route_decide4 v g c =
  match v with
  | SV_MATCH -> decide MATCH g c
  | SV_MISMATCH -> decide MISMATCH g c
  | SV_INSUFFICIENT -> decide INSUFFICIENT g c
  | SV_SEAT_FAILED -> Full_audit
