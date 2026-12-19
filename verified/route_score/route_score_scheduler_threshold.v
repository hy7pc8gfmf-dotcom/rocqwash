(* ==================================================================== *)
(* route_score_scheduler_threshold.v - theorem battery over              *)
(* route_score_scheduler_model: the threshold antitonicity family        *)
(* (threshold up can only demote the trigger and the verdict face) and   *)
(* the three-valued verdict reflection battery, plus the frozen          *)
(* differential anchor rows captured live from tools/scheduler_lite.py.  *)
(* Purpose.  BP-04-scheduler target theorems: the ask names the face     *)
(*   threshold antitonicity - a larger threshold can only demote the     *)
(*   trigger, lifted to the three-valued verdict decision layer.         *)
(* Interface.  Consumes only route_score_scheduler_model definitions     *)
(*   (triggered, buildPlanVerdict, fireReady, isQuiet, isDue,            *)
(*   isBlocked, planReasons, buildPlanReasons, listReasonsEmpty,         *)
(*   planDryRun, Verdict, PlanReason, GapSignal).  No aux type.          *)
(* Dependencies.  Stdlib (Bool PeanoNat List) + sibling                  *)
(*   route_score_scheduler_model.vo.  Constructive: zero named           *)
(*   assumptions, zero classical machinery, zero Unset Checking; all     *)
(*   proofs end in Defined (transparent); no lia/Lqa/omega call          *)
(*   anywhere in the file.                                               *)
(* Evidence.  Local Rocq 9.3.0 leg, explicit opam-root coqc.exe (bare    *)
(*   coqc = 9.1 era, banned).  Every named constant carries a Print      *)
(*   Assumptions command with an Expected-Closed comment; compile and   *)
(*   PA evidence live in the seat findings volume and its compile log.   *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

(* Seat: BP-04-scheduler, wave coq-keep7-20261215, cast 2026-12-15.
   Write domain: this file only (single writer). *)

(* ==================== GRADE DISTRIBUTION ============================
   GRADE distribution over the 28 named theorem-level constants, no
   inflation: T x 4 (the antitonicity family - structural Nat.le_trans
   chains and explicit iff-projection applications, plus the
   reflection rewrite chains; zero arithmetic-solver closures),
   C x 24 (class-2 discriminative case tables and class-4 definitional
   closes on the verdict face, plus the frozen differential anchor
   certificates).  Zero M rows: no lia/Lqa/omega call exists in this
   file by construction.
   Red-team axis K4 note (kill ledger s03 T1, the >=? = TG4 M-grade
   kill axis): the antitonicity rows here are closed structurally,
   never by lia, so the M-grade shape the red team killed is absent
   from this battery; the split below reports what remains.
   ==================================================================== *)

From Stdlib Require Import Bool PeanoNat List.
Import ListNotations.

Require Import route_score_scheduler_model.

(* ==================== 1. Threshold antitonicity family ============== *)

(* Threshold antitonicity (the target headline): raising the threshold
   can only demote the trigger - th1 <= th2 and th2 firing forces th1
   firing.  Structural closure: <= transitivity through th2; no lia.
   Python anchors: tools/scheduler_lite.py:269/:282. *)
Theorem triggered_antitone_in_threshold :
  forall (g : GapSignal) (th1 th2 : nat),
    th1 <= th2 -> triggered th2 g = true -> triggered th1 g = true.
Proof.
  intros g th1 th2 Hle H2. unfold triggered in H2 |- *.
  apply (proj2 (Nat.leb_le th1 (todoSeatTotal g))).
  eapply Nat.le_trans.
  - exact Hle.
  - exact (proj1 (Nat.leb_le th2 (todoSeatTotal g)) H2).
  (* GRADE: T *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions triggered_antitone_in_threshold.

(* The upward mirror: th1 <= th2 and th1 not firing forces th2 not
   firing.  Derived by contradiction through the antitone row above -
   if th2 fired, antitonicity would force th1 to fire, clashing with
   the hypothesis. *)
Theorem triggered_false_upward :
  forall (g : GapSignal) (th1 th2 : nat),
    th1 <= th2 -> triggered th1 g = false -> triggered th2 g = false.
Proof.
  intros g th1 th2 Hle H1.
  destruct (triggered th2 g) eqn:E.
  - rewrite (triggered_antitone_in_threshold g th1 th2 Hle E) in H1.
    discriminate H1.
  - reflexivity.
  (* GRADE: T *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions triggered_false_upward.

(* Threshold 0 fires on every signal.  Definitional close: Nat.leb 0 m
   reduces to true for every m by the first clause of leb, so this row
   is the class-4 definitional close of the replacement taxonomy -
   graded C, not counted as a theorem-KPI row. *)
Theorem triggered_zero :
  forall g : GapSignal, triggered 0 g = true.
Proof.
  intros g. reflexivity.
  (* GRADE: C - definitional close (irreducible class 4) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions triggered_zero.

(* ==================== 2. Three-valued verdict battery =============== *)

(* Exactly one of the three indicators holds for every verdict row,
   measured at nat type through natOfBool.  Class-2 discriminative
   case table (constructor exclusivity). *)
Theorem verdict_exactly_one :
  forall v : Verdict,
    (natOfBool (isQuiet v) + natOfBool (isDue v)
       + natOfBool (isBlocked v))%nat = 1.
Proof.
  intros v. destruct v; reflexivity.
  (* GRADE: C - discriminative case table (irreducible class 2) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions verdict_exactly_one.

(* Quiet reflection: the quiet indicator of the assembled verdict is
   exactly the negation of the trigger bit (:379-380: quiet rows are
   exactly the untriggered gap rows). *)
Theorem verdict_quiet_reflection :
  forall (g : GapSignal) (thr : nat) (ga ge ca cd : bool),
    isQuiet (buildPlanVerdict thr g ga ge ca cd) = negb (triggered thr g).
Proof.
  intros g thr ga ge ca cd. unfold buildPlanVerdict.
  destruct (triggered thr g).
  - destruct ga; destruct ge; destruct ca; destruct cd; reflexivity.
  - reflexivity.
  (* GRADE: C - discriminative case table (irreducible class 2) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions verdict_quiet_reflection.

(* A triggered gap never yields the quiet verdict (light corollary row:
   rewrite-chain closure over the reflection face). *)
Theorem verdict_triggered_not_quiet :
  forall (g : GapSignal) (thr : nat) (ga ge ca cd : bool),
    triggered thr g = true ->
    isQuiet (buildPlanVerdict thr g ga ge ca cd) = false.
Proof.
  intros g thr ga ge ca cd Ht.
  rewrite verdict_quiet_reflection, Ht. reflexivity.
  (* GRADE: T *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions verdict_triggered_not_quiet.

(* Under a triggered gap, due holds exactly when all four gates are
   open (:382-390: the reason list is empty exactly then). *)
Theorem verdict_due_iff_all_open :
  forall (g : GapSignal) (thr : nat) (ga ge ca cd : bool),
    triggered thr g = true ->
    isDue (buildPlanVerdict thr g ga ge ca cd) = (ga && ge && ca && cd)%bool.
Proof.
  intros g thr ga ge ca cd Ht.
  unfold buildPlanVerdict. rewrite Ht.
  destruct ga; destruct ge; destruct ca; destruct cd; reflexivity.
  (* GRADE: C - discriminative case table (irreducible class 2) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions verdict_due_iff_all_open.

(* Under a triggered gap, blocked holds exactly when some gate is
   closed (:382-390: the reason list is non-empty exactly then). *)
Theorem verdict_blocked_iff_not_all_open :
  forall (g : GapSignal) (thr : nat) (ga ge ca cd : bool),
    triggered thr g = true ->
    isBlocked (buildPlanVerdict thr g ga ge ca cd)
      = negb (ga && ge && ca && cd).
Proof.
  intros g thr ga ge ca cd Ht.
  unfold buildPlanVerdict. rewrite Ht.
  destruct ga; destruct ge; destruct ca; destruct cd; reflexivity.
  (* GRADE: C - discriminative case table (irreducible class 2) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions verdict_blocked_iff_not_all_open.

(* fireReady is exactly the due indicator (:401: verdict == due). *)
Theorem fireReady_reflection :
  forall (g : GapSignal) (thr : nat) (ga ge ca cd : bool),
    fireReady thr g ga ge ca cd = isDue (buildPlanVerdict thr g ga ge ca cd).
Proof.
  intros g thr ga ge ca cd. unfold fireReady, isDue.
  destruct (buildPlanVerdict thr g ga ge ca cd); reflexivity.
  (* GRADE: C - definitional case close (irreducible class 2) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions fireReady_reflection.

(* The reason-list emptiness bit equals the four-gate conjunction bit
   exactly (:382-390: the list is empty exactly when every gate is
   open). *)
Theorem plan_reasons_empty_iff_all_open :
  forall ga ge ca cd : bool,
    listReasonsEmpty (planReasons ga ge ca cd)
      = (ga && ge && ca && cd)%bool.
Proof.
  intros ga ge ca cd.
  destruct ga; destruct ge; destruct ca; destruct cd; reflexivity.
  (* GRADE: C - discriminative case table (irreducible class 2) *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions plan_reasons_empty_iff_all_open.

(* ==================== 3. Decision-level antitonicity ================ *)

(* The decision-level headline of the ask: raising the threshold can
   only demote the verdict face out of the non-quiet rows - if the
   th2-plan is not quiet, the th1-plan is not quiet.  Derivation:
   reflection turns the hypothesis into th2 firing, antitonicity
   lifts it to th1, reflection closes. *)
Theorem verdict_not_quiet_antitone :
  forall (g : GapSignal) (th1 th2 : nat) (ga ge ca cd : bool),
    th1 <= th2 ->
    isQuiet (buildPlanVerdict th2 g ga ge ca cd) = false ->
    isQuiet (buildPlanVerdict th1 g ga ge ca cd) = false.
Proof.
  intros g th1 th2 ga ge ca cd Hle H2.
  rewrite verdict_quiet_reflection in H2.
  rewrite verdict_quiet_reflection.
  destruct (triggered th2 g) eqn:E.
  - rewrite (triggered_antitone_in_threshold g th1 th2 Hle E). reflexivity.
  - simpl in H2. discriminate H2.
  (* GRADE: T *)
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions verdict_not_quiet_antitone.

(* ==================== 4. Frozen differential anchor rows ============ *)

(* Every literal below was captured live from tools/scheduler_lite.py
   on 2026-12-15 (the capture drives the real build_plan at :377-405
   and the :269/:282 threshold expression; the full 16-row capture
   table rides the seat findings volume).  C-grade certificates:
   computational witness rows of the model against the tool - anchor
   value faces, not theorem-KPI rows.  Forbidden by policy from being
   derived by the model itself: the literals are the tool's output. *)

Theorem diff_triggered_total0_thr0 :
  triggered 0 (MkGapSignal 0 0) = true.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total0_thr0.

Theorem diff_triggered_total0_thr1 :
  triggered 1 (MkGapSignal 0 0) = false.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total0_thr1.

Theorem diff_triggered_total7_thr7 :
  triggered 7 (MkGapSignal 3 4) = true.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total7_thr7.

Theorem diff_triggered_total7_thr8 :
  triggered 8 (MkGapSignal 3 4) = false.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total7_thr8.

Theorem diff_triggered_total12_thr12 :
  triggered 12 (MkGapSignal 10 2) = true.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total12_thr12.

Theorem diff_triggered_total12_thr13 :
  triggered 13 (MkGapSignal 10 2) = false.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total12_thr13.

Theorem diff_triggered_total7_thr6 :
  triggered 6 (MkGapSignal 7 0) = true.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total7_thr6.

Theorem diff_triggered_total6_thr7 :
  triggered 7 (MkGapSignal 5 1) = false.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_triggered_total6_thr7.

Theorem diff_verdict_due_all_open :
  buildPlanVerdict 7 (MkGapSignal 3 4) true true true true = VDue.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_verdict_due_all_open.

Theorem diff_verdict_blocked_efgate :
  buildPlanVerdict 7 (MkGapSignal 3 4) false true true true = VBlocked.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_verdict_blocked_efgate.

Theorem diff_verdict_quiet_untriggered :
  buildPlanVerdict 8 (MkGapSignal 3 4) true true true true = VQuiet.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_verdict_quiet_untriggered.

Theorem diff_verdict_blocked_all_closed :
  buildPlanVerdict 7 (MkGapSignal 3 4) false false false false = VBlocked.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_verdict_blocked_all_closed.

Theorem diff_reasons_all_closed_order :
  planReasons false false false false =
    [REfGateClosed; RAutonomyGated; RClassNotAdmitted; RCadenceNotDue].
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_reasons_all_closed_order.

Theorem diff_build_reasons_quiet_empty :
  buildPlanReasons 8 (MkGapSignal 3 4) true true true true = [].
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_build_reasons_quiet_empty.

Theorem diff_fire_ready_due_row :
  fireReady 7 (MkGapSignal 3 4) true true true true = true.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_fire_ready_due_row.

Theorem diff_fire_ready_quiet_row :
  fireReady 8 (MkGapSignal 3 4) true true true true = false.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_fire_ready_quiet_row.

Theorem diff_fire_ready_blocked_row :
  fireReady 7 (MkGapSignal 3 4) false true true true = false.
Proof. vm_compute. reflexivity. (* GRADE: C *) Defined.
(* Expected: Closed under the global context. *)
Print Assumptions diff_fire_ready_blocked_row.

(* ==================== Tail audit block ==============================
   (measured lines are recorded in the seat findings volume after the
   run; this block is the standing pointer)

   Local 9.3 leg (charter binary, bare coqc = 9.1 era banned):
   - command: coqc.exe -Q verified/route_score "" <file>  (repo root
     cwd; D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/
     default/bin/)
   - compile order: route_score_scheduler_model.v then
     route_score_scheduler_threshold.v
   - expected: rc 0; 28 x "Closed under the global context" (one PA
     per named constant); zero Axioms/Assumptions lines; zero Qed
     (all Defined); five forbidden-word commands (Axiom / Admitted /
     Parameter / Conjecture / Abort / Unset Checking) zero; .vo magic
     anchor 436f7121 000160bc (= 90300, Rocq 9.3); coqchk (same root)
     rc 0, axioms report <none>.
   ==================================================================== *)
