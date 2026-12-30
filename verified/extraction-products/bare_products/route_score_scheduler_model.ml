open Datatypes
open Nat

type coq_GapSignal = { ledgerGapEntries : nat; reportTodoSeat : nat }

(** val todoSeatTotal : coq_GapSignal -> nat **)

let todoSeatTotal g =
  add g.ledgerGapEntries g.reportTodoSeat

(** val triggered : nat -> coq_GapSignal -> bool **)

let triggered threshold g =
  PeanoNat.Nat.leb threshold (todoSeatTotal g)

type coq_Verdict =
| VQuiet
| VDue
| VBlocked

type coq_PlanReason =
| REfGateClosed
| RAutonomyGated
| RClassNotAdmitted
| RCadenceNotDue

(** val gateReason : bool -> coq_PlanReason -> coq_PlanReason list **)

let gateReason gateOpen r =
  match gateOpen with
  | Coq_true -> Coq_nil
  | Coq_false -> Coq_cons (r, Coq_nil)

(** val planReasons : bool -> bool -> bool -> bool -> coq_PlanReason list **)

let planReasons gateOpen gearAuto classAdmitted cadDue =
  app (gateReason gateOpen REfGateClosed)
    (app (gateReason gearAuto RAutonomyGated)
      (app (gateReason classAdmitted RClassNotAdmitted)
        (gateReason cadDue RCadenceNotDue)))

(** val listReasonsEmpty : coq_PlanReason list -> bool **)

let listReasonsEmpty = function
| Coq_nil -> Coq_true
| Coq_cons (_, _) -> Coq_false

(** val buildPlanReasons :
    nat -> coq_GapSignal -> bool -> bool -> bool -> bool -> coq_PlanReason
    list **)

let buildPlanReasons thr g gateOpen gearAuto classAdmitted cadDue =
  match triggered thr g with
  | Coq_true -> planReasons gateOpen gearAuto classAdmitted cadDue
  | Coq_false -> Coq_nil

(** val buildPlanVerdict :
    nat -> coq_GapSignal -> bool -> bool -> bool -> bool -> coq_Verdict **)

let buildPlanVerdict thr g gateOpen gearAuto classAdmitted cadDue =
  match triggered thr g with
  | Coq_true ->
    (match listReasonsEmpty
             (planReasons gateOpen gearAuto classAdmitted cadDue) with
     | Coq_true -> VDue
     | Coq_false -> VBlocked)
  | Coq_false -> VQuiet

(** val fireReady :
    nat -> coq_GapSignal -> bool -> bool -> bool -> bool -> bool **)

let fireReady thr g gateOpen gearAuto classAdmitted cadDue =
  match buildPlanVerdict thr g gateOpen gearAuto classAdmitted cadDue with
  | VDue -> Coq_true
  | _ -> Coq_false

(** val isDue : coq_Verdict -> bool **)

let isDue = function
| VDue -> Coq_true
| _ -> Coq_false

(** val isBlocked : coq_Verdict -> bool **)

let isBlocked = function
| VBlocked -> Coq_true
| _ -> Coq_false

(** val natOfBool : bool -> nat **)

let natOfBool = function
| Coq_true -> S O
| Coq_false -> O

(** val planDryRun : bool **)

let planDryRun =
  Coq_true
