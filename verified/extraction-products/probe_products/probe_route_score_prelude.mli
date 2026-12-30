
type 'a option =
| Some of 'a
| None

type verdict =
| MATCH
| MISMATCH
| INSUFFICIENT

type verdict0 =
| MATCH0
| MISMATCH0
| REFUSAL
| SEAT_FAILED

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

val to_route_verdict : shared_verdict -> verdict option

val to_score_verdict : shared_verdict -> verdict0
