
type __ = Obj.t

type bool =
| True
| False

type nat =
| O
| S of nat

type ('a, 'b) prod =
| Pair of 'a * 'b

val fst : ('a1, 'a2) prod -> 'a1

val snd : ('a1, 'a2) prod -> 'a2

type 'a list =
| Nil
| Cons of 'a * 'a list

val app : 'a1 list -> 'a1 list -> 'a1 list

val leb : nat -> nat -> bool

val map : ('a1 -> 'a2) -> 'a1 list -> 'a2 list

val existsb : ('a1 -> bool) -> 'a1 list -> bool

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

val route_eqb_refl : __

val verdicts : verdict list

val grades : grade list

val confidences : confidence list

val routes : route list

val member_eqb : ('a1 -> 'a1 -> bool) -> 'a1 -> 'a1 list -> bool

val routes_cover : __

val cross : 'a1 list -> 'a2 list -> ('a1, 'a2) prod list

type cell = (verdict, (grade, confidence) prod) prod

val cell_eqb : cell -> cell -> bool

val grid27 : cell list

val grid_member : cell -> bool

val grid27_complete : __

val scrutiny_rank : route -> nat

val scrutiny_le : route -> route -> bool
