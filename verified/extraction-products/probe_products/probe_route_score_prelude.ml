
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

(** val to_route_verdict : shared_verdict -> verdict option **)

let to_route_verdict = function
| SV_MATCH -> Some MATCH
| SV_MISMATCH -> Some MISMATCH
| SV_INSUFFICIENT -> Some INSUFFICIENT
| SV_SEAT_FAILED -> None

(** val to_score_verdict : shared_verdict -> verdict0 **)

let to_score_verdict = function
| SV_MATCH -> MATCH0
| SV_MISMATCH -> MISMATCH0
| SV_INSUFFICIENT -> REFUSAL
| SV_SEAT_FAILED -> SEAT_FAILED
