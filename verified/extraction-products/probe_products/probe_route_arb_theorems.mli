
type bool =
| True
| False

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type ('a, 'b) prod =
| Pair of 'a * 'b

val fst : ('a1, 'a2) prod -> 'a1

val snd : ('a1, 'a2) prod -> 'a2

type 'a list =
| Nil
| Cons of 'a * 'a list

module Nat :
 sig
  val leb : nat -> nat -> bool

  val ltb : nat -> nat -> bool
 end

type ascii =
| Ascii of bool * bool * bool * bool * bool * bool * bool * bool

val fold_left : ('a1 -> 'a2 -> 'a1) -> 'a2 list -> 'a1 -> 'a1

type string =
| EmptyString
| String of ascii * string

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

val scrutiny_rank : route -> nat

type envelope = { env_chain_id : string option; env_step_no : string option;
                  env_pack_md5 : string option; env_pack_ref : string option }

type row = { row_verdict : verdict; row_grade : grade;
             row_confidence : confidence; row_ref : envelope }

type routed = { routed_row : row; routed_route : route }

val arb_combine :
  (nat, routed) prod option -> (nat, routed) prod option -> (nat, routed) prod
  option

val arb_fold :
  (nat, (nat, routed) prod option) prod -> routed -> (nat, (nat, routed) prod
  option) prod

val arbitrate : routed list -> (nat, routed) prod option
