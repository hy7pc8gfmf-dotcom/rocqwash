
type bool =
| True
| False

type nat =
| O
| S of nat

type 'a list =
| Nil
| Cons of 'a * 'a list

(** val app : 'a1 list -> 'a1 list -> 'a1 list **)

let rec app l m =
  match l with
  | Nil -> m
  | Cons (a, l1) -> Cons (a, (app l1 m))

(** val add : nat -> nat -> nat **)

let rec add n m =
  match n with
  | O -> m
  | S p -> S (add p m)

module Nat =
 struct
  (** val leb : nat -> nat -> bool **)

  let rec leb n m =
    match n with
    | O -> True
    | S n' -> (match m with
               | O -> False
               | S m' -> leb n' m')
 end

type gapSignal = { ledgerGapEntries : nat; reportTodoSeat : nat }

(** val todoSeatTotal : gapSignal -> nat **)

let todoSeatTotal g =
  add g.ledgerGapEntries g.reportTodoSeat

(** val triggered : nat -> gapSignal -> bool **)

let triggered threshold g =
  Nat.leb threshold (todoSeatTotal g)

type verdict =
| VQuiet
| VDue
| VBlocked

type planReason =
| REfGateClosed
| RAutonomyGated
| RClassNotAdmitted
| RCadenceNotDue

(** val gateReason : bool -> planReason -> planReason list **)

let gateReason gateOpen r =
  match gateOpen with
  | True -> Nil
  | False -> Cons (r, Nil)

(** val planReasons : bool -> bool -> bool -> bool -> planReason list **)

let planReasons gateOpen gearAuto classAdmitted cadDue =
  app (gateReason gateOpen REfGateClosed)
    (app (gateReason gearAuto RAutonomyGated)
      (app (gateReason classAdmitted RClassNotAdmitted)
        (gateReason cadDue RCadenceNotDue)))

(** val listReasonsEmpty : planReason list -> bool **)

let listReasonsEmpty = function
| Nil -> True
| Cons (_, _) -> False

(** val buildPlanReasons :
    nat -> gapSignal -> bool -> bool -> bool -> bool -> planReason list **)

let buildPlanReasons thr g gateOpen gearAuto classAdmitted cadDue =
  match triggered thr g with
  | True -> planReasons gateOpen gearAuto classAdmitted cadDue
  | False -> Nil

(** val buildPlanVerdict :
    nat -> gapSignal -> bool -> bool -> bool -> bool -> verdict **)

let buildPlanVerdict thr g gateOpen gearAuto classAdmitted cadDue =
  match triggered thr g with
  | True ->
    (match listReasonsEmpty
             (planReasons gateOpen gearAuto classAdmitted cadDue) with
     | True -> VDue
     | False -> VBlocked)
  | False -> VQuiet

(** val fireReady :
    nat -> gapSignal -> bool -> bool -> bool -> bool -> bool **)

let fireReady thr g gateOpen gearAuto classAdmitted cadDue =
  match buildPlanVerdict thr g gateOpen gearAuto classAdmitted cadDue with
  | VDue -> True
  | _ -> False

(** val isDue : verdict -> bool **)

let isDue = function
| VDue -> True
| _ -> False

(** val isBlocked : verdict -> bool **)

let isBlocked = function
| VBlocked -> True
| _ -> False

(** val natOfBool : bool -> nat **)

let natOfBool = function
| True -> S O
| False -> O

(** val planDryRun : bool **)

let planDryRun =
  True
