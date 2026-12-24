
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

type 'a list =
| Nil
| Cons of 'a * 'a list

val add : nat -> nat -> nat

val mul : nat -> nat -> nat

module Nat :
 sig
  val eqb : nat -> nat -> bool
 end

type slot =
| SAction
| SEvidence
| SEvidenceMd5

type lrow = { rid : nat; rverdict : nat }

val canon : lrow -> nat list

val decode : nat list -> lrow option

type face = nat

type digest = nat

type manifest = (face, digest) prod list

type verdict =
| VERIFIED
| DRIFT
