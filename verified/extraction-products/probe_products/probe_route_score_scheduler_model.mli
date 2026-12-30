
type bool =
| True
| False

type nat =
| O
| S of nat

type 'a list =
| Nil
| Cons of 'a * 'a list

val app : 'a1 list -> 'a1 list -> 'a1 list

val add : nat -> nat -> nat

module Nat :
 sig
  val leb : nat -> nat -> bool
 end

type gapSignal = { ledgerGapEntries : nat; reportTodoSeat : nat }

val todoSeatTotal : gapSignal -> nat

val triggered : nat -> gapSignal -> bool

type verdict =
| VQuiet
| VDue
| VBlocked

type planReason =
| REfGateClosed
| RAutonomyGated
| RClassNotAdmitted
| RCadenceNotDue

val gateReason : bool -> planReason -> planReason list

val planReasons : bool -> bool -> bool -> bool -> planReason list

val listReasonsEmpty : planReason list -> bool

val buildPlanReasons :
  nat -> gapSignal -> bool -> bool -> bool -> bool -> planReason list

val buildPlanVerdict :
  nat -> gapSignal -> bool -> bool -> bool -> bool -> verdict

val fireReady : nat -> gapSignal -> bool -> bool -> bool -> bool -> bool

val isDue : verdict -> bool

val isBlocked : verdict -> bool

val natOfBool : bool -> nat

val planDryRun : bool
