open Datatypes
open List
open ListDef
open Nat

type __ = Obj.t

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

val verdict_eqb : verdict -> verdict -> bool

val grade_eqb : grade -> grade -> bool

val confidence_eqb : confidence -> confidence -> bool

val route_eqb : route -> route -> bool

val verdict_eqb_refl : __

val grade_eqb_refl : __

val confidence_eqb_refl : __

val route_eqb_refl : __

val verdicts : verdict list

val grades : grade list

val confidences : confidence list

val routes : route list

val verdicts_length : __

val grades_length : __

val confidences_length : __

val routes_length : __

val member_eqb : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> bool

val nodup_check : ('a1 -> 'a1 -> bool) -> 'a1 list -> bool

val verdicts_cover : __

val grades_cover : __

val confidences_cover : __

val routes_cover : __

val cross : 'a1 list -> 'a2 list -> ('a1, 'a2) prod list

val map_length_gen : __

val app_length_gen : __

val cross_length : __

type cell = (verdict, (grade, confidence) prod) prod

val cell_eqb : cell -> cell -> bool

val grid27 : cell list

val grid_member : cell -> bool

val grid27_length : __

val grid27_complete : __

val grid27_nodup : __

val scrutiny_rank : route -> nat

val scrutiny_le : route -> route -> bool

val scrutiny_rank_release : __

val scrutiny_rank_spot_check : __

val scrutiny_rank_full_audit : __

val scrutiny_rank_escalate : __

val scrutiny_le_refl : __

val scrutiny_le_total : __

val scrutiny_le_antisym : __

val scrutiny_le_trans : __

val scrutiny_escalate_top : __

val scrutiny_release_bottom : __
