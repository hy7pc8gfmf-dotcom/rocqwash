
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

val route_of : verdict -> grade -> confidence -> route
