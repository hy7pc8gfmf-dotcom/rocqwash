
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

val to_route_verdict : shared_verdict -> verdict option

val decide : verdict -> grade -> confidence -> route

val route_decide4 : shared_verdict -> grade -> confidence -> route
