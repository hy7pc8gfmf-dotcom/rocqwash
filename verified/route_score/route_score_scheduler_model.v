(* ====================================================================
   route_score_scheduler_model.v - Set-carried model face of the
   BP-04-scheduler target (three-valued plan verdict + threshold
   antitonicity family), mirrored from tools/scheduler_lite.py.
   Purpose.  Pure decision face of the scheduler plan layer as Set
     data: GapSignal, todoSeatTotal, triggered, the Verdict and
     PlanReason inductives, planReasons / buildPlanReasons /
     buildPlanVerdict / fireReady, the indicator faces, natOfBool,
     and the planDryRun definition pin.  Zero IO, zero subprocess.
   Interface.  Definition face only.  Every theorem-level constant of
     this target lives in route_score_scheduler_threshold.v (this
     seat's other piece; the pieces do not overlap sibling seats).
   Dependencies.  Rocq 9.3 stdlib only: Bool PeanoNat List.
   Benchmark.  tools/scheduler_lite.py: todo_seat_total :269,
     triggered :282, reason order :382-389, verdict :377-390,
     fireReady :401, dryRun :404, negative threshold gate :436-437.
     Anchors were captured live (2026-12-15) and pinned as C-grade
     differential rows in the threshold file.
   Constructivity.  Born-clean path A: every carrier is Set
     (record, nat, bool, two inductives); decidable bool predicates
     (Nat.leb); zero Axiom / Admitted / Abort / Unset Checking; zero
     Prop on statement faces.  The :436-437 negative-threshold usage
     gate is unrepresentable in the nat domain - fail-loud by
     construction, a domain note, not a divergence.
   Build.  Rocq 9.3 only, explicit opam-root coqc.exe, single root
     -Q verified/route_score "".  Bare PATH coqc is banned (9.1 era).
   ==================================================================== *)

(* Seat: BP-04-scheduler, wave coq-keep7-20261215, cast 2026-12-15.
   Write domain: this file only (single writer). *)

From Stdlib Require Import Bool PeanoNat List.
Import ListNotations.

(* Gap-signal aggregate: the two todo-seat counters the threshold face
   consumes (scheduler_lite.py:269). *)
Record GapSignal : Set := MkGapSignal
  { ledgerGapEntries : nat
  ; reportTodoSeat : nat }.

(* todo_seat_total = ledgerGapEntries + reportTodoSeat (:269). *)
Definition todoSeatTotal (g : GapSignal) : nat :=
  ledgerGapEntries g + reportTodoSeat g.

(* "triggered": todo_seat_total >= threshold (:282).  The threshold
   gate :436-437 rejects negative thresholds with usage exit 2; the
   nat domain has no negative row by construction. *)
Definition triggered (threshold : nat) (g : GapSignal) : bool :=
  Nat.leb threshold (todoSeatTotal g).

(* The three-valued plan verdict face; VERDICT_QUIET / VERDICT_DUE /
   VERDICT_BLOCKED (:72-74) reified as three constructors. *)
Inductive Verdict : Set := VQuiet | VDue | VBlocked.

(* The four canonical blocked-reason tokens in the Python emission
   order (:382-389: ef-gate-closed, autonomy-gated,
   class-not-admitted, cadence-not-due). *)
Inductive PlanReason : Set :=
  | REfGateClosed
  | RAutonomyGated
  | RClassNotAdmitted
  | RCadenceNotDue.

Definition gateReason (gateOpen : bool) (r : PlanReason) : list PlanReason :=
  if gateOpen then [] else [r].

(* The closed-gate reason subset, in the Python emission order. *)
Definition planReasons (gateOpen gearAuto classAdmitted cadDue : bool)
  : list PlanReason :=
  gateReason gateOpen REfGateClosed
    ++ gateReason gearAuto RAutonomyGated
    ++ gateReason classAdmitted RClassNotAdmitted
    ++ gateReason cadDue RCadenceNotDue.

(* The "due iff the reason list is empty" emptiness test (:390) as a
   bool face. *)
Definition listReasonsEmpty (rs : list PlanReason) : bool :=
  match rs with
  | [] => true
  | _ :: _ => false
  end.

(* Reason list of a plan: reasons exist only under a triggered gap
   (:379 - quiet rows keep the empty list). *)
Definition buildPlanReasons (thr : nat) (g : GapSignal)
    (gateOpen gearAuto classAdmitted cadDue : bool) : list PlanReason :=
  if triggered thr g
  then planReasons gateOpen gearAuto classAdmitted cadDue
  else [].

(* Verdict assembly (:377-390): quiet iff not triggered; under a
   triggered gap, due iff the reason list is empty, blocked
   otherwise. *)
Definition buildPlanVerdict (thr : nat) (g : GapSignal)
    (gateOpen gearAuto classAdmitted cadDue : bool) : Verdict :=
  if triggered thr g then
    if listReasonsEmpty (planReasons gateOpen gearAuto classAdmitted cadDue)
    then VDue
    else VBlocked
  else VQuiet.

(* fireReady = (verdict == due) (:401). *)
Definition fireReady (thr : nat) (g : GapSignal)
    (gateOpen gearAuto classAdmitted cadDue : bool) : bool :=
  match buildPlanVerdict thr g gateOpen gearAuto classAdmitted cadDue with
  | VDue => true
  | VQuiet => false
  | VBlocked => false
  end.

(* Indicator faces of the three-valued verdict. *)Definition isQuiet (v : Verdict) : bool :=
  match v with
  | VQuiet => true
  | VDue => false
  | VBlocked => false
  end.

Definition isDue (v : Verdict) : bool :=
  match v with
  | VQuiet => false
  | VDue => true
  | VBlocked => false
  end.

Definition isBlocked (v : Verdict) : bool :=
  match v with
  | VQuiet => false
  | VDue => false
  | VBlocked => true
  end.

(* Bool-to-nat measure, carrying the exactly-one characterization of
   the three-valued face at nat type. *)
Definition natOfBool (b : bool) : nat := if b then 1 else 0.

(* dryRun is pinned True on every plan document (:404).  Cast as a
   definition pin, deliberately not as a theorem: a planDryRun = true
   row would be a vacuous true = true inflation row (the replacement
   taxonomy's class-4 definitional close; the same shape the red-team
   ledger flags as padding when cast as a theorem). *)
Definition planDryRun : bool := true.
