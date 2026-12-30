open Datatypes
open Route_prelude
open Score_model

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

(** val to_route_verdict : shared_verdict -> Route_prelude.verdict option **)

let to_route_verdict = function
| SV_MATCH -> Some Route_prelude.MATCH
| SV_MISMATCH -> Some Route_prelude.MISMATCH
| SV_INSUFFICIENT -> Some INSUFFICIENT
| SV_SEAT_FAILED -> None

(** val to_score_verdict : shared_verdict -> verdict **)

let to_score_verdict = function
| SV_MATCH -> MATCH
| SV_MISMATCH -> MISMATCH
| SV_INSUFFICIENT -> REFUSAL
| SV_SEAT_FAILED -> SEAT_FAILED

(** val of_score_verdict : verdict -> shared_verdict **)

let of_score_verdict = function
| MATCH -> SV_MATCH
| MISMATCH -> SV_MISMATCH
| REFUSAL -> SV_INSUFFICIENT
| SEAT_FAILED -> SV_SEAT_FAILED

(** val coq_T_F1_bridge_roundtrip : __ **)

let coq_T_F1_bridge_roundtrip =
  __

(** val coq_T_F1_route_side_injective : __ **)

let coq_T_F1_route_side_injective =
  __

(** val coq_T_F1_class_preserved : __ **)

let coq_T_F1_class_preserved =
  __
