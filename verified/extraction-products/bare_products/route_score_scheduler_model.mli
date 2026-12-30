open Datatypes
open Nat

type coq_GapSignal = { ledgerGapEntries : nat; reportTodoSeat : nat }

val todoSeatTotal : coq_GapSignal -> nat

val triggered : nat -> coq_GapSignal -> bool

type coq_Verdict =
| VQuiet
| VDue
| VBlocked

type coq_PlanReason =
| REfGateClosed
| RAutonomyGated
| RClassNotAdmitted
| RCadenceNotDue

val gateReason : bool -> coq_PlanReason -> coq_PlanReason list

val planReasons : bool -> bool -> bool -> bool -> coq_PlanReason list

val listReasonsEmpty : coq_PlanReason list -> bool

val buildPlanReasons :
  nat -> coq_GapSignal -> bool -> bool -> bool -> bool -> coq_PlanReason list

val buildPlanVerdict :
  nat -> coq_GapSignal -> bool -> bool -> bool -> bool -> coq_Verdict

val fireReady : nat -> coq_GapSignal -> bool -> bool -> bool -> bool -> bool

val isDue : coq_Verdict -> bool

val isBlocked : coq_Verdict -> bool

val natOfBool : bool -> nat

val planDryRun : bool
