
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

(** val route_of : verdict -> grade -> confidence -> route **)

let route_of v g c =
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
