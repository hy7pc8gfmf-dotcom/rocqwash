(* ==================================================================== *)
(* route_score_rt_l_cohort.v - RT-L-COHORT (BP-07-cross-ledger, s14 F1): *)
(* the empty-cohort non-admission law over the shared ledger model.      *)
(* Purpose.  A verdict other than pending requires a non-empty pilot     *)
(*   cohort.  Live anchors re-measured 2026-12-15 by this seat: all 17   *)
(*   rows with pilot_n = 0 in docs/prm-calibration-ledger.jsonl are      *)
(*   pending (0 violations), while the live validator checks only        *)
(*   non-negativity (tools/prm_ledger.py:191-195) - the model face here  *)
(*   is the cohort gate the live side still lacks (the t04 ticket).      *)
(* Sources.  s14-cross-ledger-prm-20261215.md F1 statement draft;        *)
(*   blueprint coq-deep-mining section 3.1 (RT-L family, KEEP rows);     *)
(*   verified/ledger/ledger_model.v (row record, state_of, verdicts).    *)
(* Dependencies.  Stdlib (QArith_base List String) + ListNotations +     *)
(*   sibling ledger_model.vo (single shared base; no peer .v requires).  *)
(* Constructivity.  Set-carried definitions and statement data; zero     *)
(*   axioms, zero admits, zero aborts, zero Unset Checking; proofs end   *)
(*   in Defined; every proof-bearing constant carries a GRADE tag and a  *)
(*   Print Assumptions audit (expected Closed).                          *)
(* Boundary.  The law is conditional on the per-row cohort-validity      *)
(*   face valid_cohort (the model does not constrain row_pilot_n); the   *)
(*   live-side enforcement gap stays the t04 lookup-table ticket.        *)
(* Build.  Rocq 9.3 explicit binary                                      *)
(*   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/  *)
(*   coqc.exe (coqchk same root); the bare PATH name is banned.          *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

From Stdlib Require Import QArith_base List String.
Import ListNotations.

Require Import ledger_model.

(* ================= 1. The cohort-validity face (s14 F1) ============== *)

(* valid_cohort: a verdict other than pending requires a non-empty      *)
(* pilot cohort (s14 F1 draft, verbatim).  A zero-pilot row may only be *)
(* pending - exactly the measured 17/17 anchor above.                    *)
Definition valid_cohort (r : ledger_row) : bool :=
  match row_verdict r with
  | Av_pending => true
  | _ => negb (Nat.eqb (row_pilot_n r) 0)
  end.

(* ================= 2. Fold witness lemma ============================= *)

(* Core induction: if the fold over L ends in Some v, some row of L      *)
(* decided that verdict.  The accumulator is generalized under a         *)
(* provenance invariant: either it is None, or it already carries the    *)
(* verdict of some row of L0 (L is folded as a suffix of L0, which is    *)
(* what lands the head-row witness inside L0 in the step case).          *)
Lemma fold_state_some_row :
  forall (d : nat) (L0 : list ledger_row) (L : list ledger_row),
    (forall r, In r L -> In r L0) ->
    forall acc : option admission_verdict,
      (match acc with
       | None => True
       | Some v => exists r, In r L0 /\ Nat.eqb (row_domain r) d = true
                            /\ row_verdict r = v
       end) ->
      (match fold_left (state_step d) L acc with
       | None => True
       | Some v => exists r, In r L0 /\ Nat.eqb (row_domain r) d = true
                            /\ row_verdict r = v
       end).
Proof.
  intros d L0. induction L as [| a L' IH]; intros Hsuffix acc Hacc.
  - (* base: the fold is the accumulator itself; its provenance is the *)
    (* hypothesis. *)
    cbn [fold_left]. exact Hacc.
  - (* step: the new accumulator either carries the head row's verdict  *)
    (* (head matches d) or passes through unchanged. *)
    apply IH.
    + intros r Hin. apply Hsuffix. apply in_cons. exact Hin.
    + unfold state_step. destruct (Nat.eqb (row_domain a) d) eqn:Ed.
      * (* head matches: the head row is the provenance witness. *)
        exists a. split; [apply Hsuffix; apply in_eq | split].
        -- exact Ed.
        -- reflexivity.
      * (* head does not match: provenance unchanged. *)
        exact Hacc.
Defined.
(* GRADE: T - list induction with accumulator generalization; the head  *)
(* row becomes the provenance witness of the new accumulator, the       *)
(* non-match branch forwards the old provenance unchanged.              *)
(* Expected: Closed under the global context. *)
Print Assumptions fold_state_some_row.

(* ================= 3. RT-L-COHORT headline =========================== *)

(* RT-L-COHORT (work order): a decided admission state (Some v) forces   *)
(* either pending, or a deciding row in the ledger whose cohort gate     *)
(* holds - i.e. the deciding row carries a non-empty pilot cohort.       *)
Theorem admitted_state_has_nonempty_cohort :
  forall (L : list ledger_row) (d : nat) (v : admission_verdict),
    (forall r, In r L -> valid_cohort r = true) ->
    state_of d L = Some v ->
    v = Av_pending \/
    (exists r, In r L /\ Nat.eqb (row_domain r) d = true
               /\ row_verdict r = v
               /\ negb (Nat.eqb (row_pilot_n r) 0) = true).
Proof.
  intros L d v Hvalid Hstate. unfold state_of in Hstate.
  pose proof (fold_state_some_row d L L (fun r Hin => Hin) None I) as Hf.
  rewrite Hstate in Hf. cbn in Hf.
  destruct Hf as [r [Hin [Hdom Hver]]].
  specialize (Hvalid r Hin). unfold valid_cohort in Hvalid.
  (* The witness is provided per branch BEFORE the verdict case split,   *)
  (* so the split's equation governs both the goal body and the          *)
  (* validity hypothesis (the statement's exists binder would otherwise  *)
  (* shadow the context row).                                            *)
  destruct (row_verdict r) eqn:Ev.
  - (* deciding verdict admitted: validity forces a non-empty cohort. *)
    right. exists r. repeat split.
    + exact Hin.
    + exact Hdom.
    + exact (eq_trans Ev Hver).
    + exact Hvalid.
  - (* deciding verdict not-admitted: same derivation. *)
    right. exists r. repeat split.
    + exact Hin.
    + exact Hdom.
    + exact (eq_trans Ev Hver).
    + exact Hvalid.
  - (* deciding verdict pending: the left disjunct closes. *)
    left. exact (eq_sym Hver).
Defined.
(* GRADE: T - the deciding-row witness comes from the fold induction    *)
(* above; the three-way verdict case analysis routes pending to the     *)
(* left disjunct and the two decided verdicts to the cohort-gated       *)
(* witness; no computational shortcut replaces the derivation.          *)
(* Expected: Closed under the global context. *)
Print Assumptions admitted_state_has_nonempty_cohort.

(* ================= 4. Frozen vectors (measured 2026-12-15) =========== *)

(* Zero-pilot + pending: the gate passes (the live 17-row anchor shape, *)
(* rows 23/24/35/46/49-53/120-123/143-146 in the calibration ledger).   *)
Definition frozen_cohort_row_pending : ledger_row :=
  Mk_row 21 5 1 Rv_1_2 0 [] Av_pending 3 5 201.
Theorem frozen_cohort_zero_pilot_pending :
  valid_cohort frozen_cohort_row_pending = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (measured 17/17 shape). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_cohort_zero_pilot_pending.

(* Zero-pilot + admitted: the gate rejects - the law has teeth exactly  *)
(* where the live side has none (t04 ticket gap).                       *)
Definition frozen_cohort_row_admitted : ledger_row :=
  Mk_row 22 5 2 Rv_1_2 0 [] Av_admitted 3 5 202.
Theorem frozen_cohort_zero_pilot_admitted_reject :
  valid_cohort frozen_cohort_row_admitted = false.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (the rejection face).  *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_cohort_zero_pilot_admitted_reject.

(* Non-zero-pilot admitted row: gate passes (the decided-row shape).    *)
Definition frozen_cohort_row_admitted_ok : ledger_row :=
  Mk_row 23 6 2 Rv_1_4r1 16 [] Av_admitted 4 6 203.
Theorem frozen_cohort_nonzero_pilot_admitted :
  valid_cohort frozen_cohort_row_admitted_ok = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (decided-row shape).   *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_cohort_nonzero_pilot_admitted.

(* Whole-ledger gate fold: every row of the frozen three-row ledger     *)
(* passes the cohort gate (consumes valid_cohort through forallb).      *)
Definition frozen_cohort_ledger : list ledger_row :=
  [frozen_cohort_row_pending; frozen_cohort_row_admitted_ok;
   Mk_row 24 8 3 Rv_1_2 0 [] Av_pending 4 6 204].
Theorem frozen_cohort_ledger_all_valid :
  forallb valid_cohort frozen_cohort_ledger = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (ledger-fold face).    *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_cohort_ledger_all_valid.

(* ==================== Tail audit block (measured 2026-12-15) ========

   Local 9.3 leg (charter binary, bare PATH coqc = 9.1 era banned):
   - command: coqc.exe -Q . "" -Q <verified/ledger> "" route_score_rt_l_cohort.v
     (cwd verified/route_score; D:/ComplexAnalysis/attn/ocaml_work_20261101/
     opam-root/default/bin/).
   - see the seat findings volume for the measured rc, PA count, .vo magic,
     coqchk verdict, forbidden-word scan, and the live-ledger differential
     probe (17/17 zero-pilot rows pending). *)
