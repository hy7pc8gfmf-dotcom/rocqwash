open Datatypes
open Route_prelude
open Score_model

type __ = Obj.t

type shared_verdict =
| SV_MATCH
| SV_MISMATCH
| SV_INSUFFICIENT
| SV_SEAT_FAILED

val to_route_verdict : shared_verdict -> Route_prelude.verdict option

val to_score_verdict : shared_verdict -> verdict

val of_score_verdict : verdict -> shared_verdict

val coq_T_F1_bridge_roundtrip : __

val coq_T_F1_route_side_injective : __

val coq_T_F1_class_preserved : __
