(* ==================================================================== *)
(* route_score_rt_l_denom.v - RT-L-DENOM (BP-07-cross-ledger, s14 F2):   *)
(* the decided-count vs pilot-cohort denominator bound over the shared   *)
(* ledger model.                                                         *)
(* Purpose.  Whenever a ledger row reports a decided count, that count   *)
(*   never exceeds the pilot cohort size.  Live anchors re-measured      *)
(*   2026-12-15 by this seat: all 18 decided-metric rows satisfy         *)
(*   decided <= pilot_n (0 violations; equality breaks on 13 rows, so    *)
(*   the bound face is <=, not an equation), while the live validator    *)
(*   constrains nothing (tools/prm_ledger.py:191-195).                   *)
(* Sources.  s14-cross-ledger-prm-20261215.md F2 statement draft;        *)
(*   blueprint coq-deep-mining section 3.1 (RT-L family, KEEP rows);     *)
(*   verified/ledger/ledger_model.v (row record, Q-domain metrics).      *)
(* Dependencies.  Stdlib (QArith_base List String) + ListNotations +     *)
(*   sibling ledger_model.vo (single shared base; no peer .v requires).  *)
(* Constructivity.  Set-carried definitions and statement data; zero     *)
(*   axioms, zero admits, zero aborts, zero Unset Checking; proofs end   *)
(*   in Defined; every proof-bearing constant carries a GRADE tag and a  *)
(*   Print Assumptions audit (expected Closed).                          *)
(* Boundary.  STATEMENT-FACE REPAIR vs the s14 F2 draft (documented):    *)
(*   the draft quantified over ALL rows, refutable in the model (a row   *)
(*   may carry any Q metrics - row_metrics is unconstrained).  The       *)
(*   premise is the row's validity face valid_decided_bound, exactly the *)
(*   t04-ticket gate; a premise-free universal law would be false.       *)
(* Build.  Rocq 9.3 explicit binary                                      *)
(*   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/  *)
(*   coqc.exe (coqchk same root); the bare PATH name is banned.          *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

From Stdlib Require Import QArith_base List String.
Import ListNotations.

Require Import ledger_model.

(* ============ 1. The decided-metric key and lookup face (s14 F2) ===== *)

(* The decided count metric key.  Metrics keys are decidable ordinal     *)
(* keys in the shared model (ledger_model boundary note 2); the decided  *)
(* count is pinned here as ordinal 0 for this face (the frozen vectors   *)
(* below mirror the live rows that carry a decided metric).              *)
Definition decided_key : nat := 0.

(* metric_decided: the first metrics entry under the decided key, as an  *)
(* exact rational (s14 F2 draft shape; List.find first match).           *)
Definition metric_decided (r : ledger_row) : option Q :=
  match find (fun p => Nat.eqb (fst p) decided_key) (row_metrics r) with
  | Some p => Some (snd p)
  | None => None
  end.

(* The pilot cohort size lifted into the Q metric domain.  NOTE: Rocq    *)
(* 9.3 QArith_base has no Qofnat (checked in the installed stdlib        *)
(* source); the model defines the canonical injection here through the   *)
(* stdlib Z.of_nat and inject_Z faces.                                   *)
Definition Qofnat (n : nat) : Q := inject_Z (Z.of_nat n).

(* The denominator-bound validity face: whenever the row reports a      *)
(* decided count, it must not exceed the pilot cohort size.  This is    *)
(* the model-side gate mirroring the t04 live-side lookup-table ticket  *)
(* (framework-plan section 8.2); the live ledger satisfies it 18/18     *)
(* (this seat's 2026-12-15 differential run: 0 violations, 13 equality  *)
(* rows - hence <=, not equality).                                       *)
Definition valid_decided_bound (r : ledger_row) : bool :=
  match metric_decided r with
  | Some q => Qle_bool q (Qofnat (row_pilot_n r))
  | None => true
  end.

(* ============ 2. RT-L-DENOM headline (with the validity premise) ===== *)

(* RT-L-DENOM (work order): the decided count never exceeds the pilot    *)
(* cohort size, for every row that passes the denominator validity face. *)
Theorem decided_le_pilot_n :
  forall (r : ledger_row) (q : Q),
    metric_decided r = Some q ->
    valid_decided_bound r = true ->
    Qle_bool q (Qofnat (row_pilot_n r)) = true.
Proof.
  intros r q Hm Hv. unfold valid_decided_bound in Hv.
  rewrite Hm in Hv. cbn in Hv. exact Hv.
Defined.
(* GRADE: C - definitional closure (irreducible class: the validity     *)
(* face IS the bound check; the premise rewrite is the whole content).  *)
(* s14 F2's own GRADE note anticipated this: if the bound itself is a   *)
(* single hop, honestly mark C.  The premise-face induction that makes  *)
(* the family T-grade rides in state_decided_le_pilot_n below.          *)
(* Expected: Closed under the global context. *)
Print Assumptions decided_le_pilot_n.

(* ============ 3. Fold witness lemma (sibling duplication) ============ *)

(* Duplicated verbatim from route_score_rt_l_cohort.v so that the two    *)
(* RT-L files stay independent leaves (single-writer discipline, no peer *)
(* .v requires; both consume only ledger_model).                         *)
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
  - cbn [fold_left]. exact Hacc.
  - apply IH.
    + intros r Hin. apply Hsuffix. apply in_cons. exact Hin.
    + unfold state_step. destruct (Nat.eqb (row_domain a) d) eqn:Ed.
      * exists a. split; [apply Hsuffix; apply in_eq | split].
        -- exact Ed.
        -- reflexivity.
      * exact Hacc.
Defined.
(* GRADE: T - list induction with accumulator generalization (same      *)
(* derivation as the sibling file; duplicated for leaf independence).   *)
(* Expected: Closed under the global context. *)
Print Assumptions fold_state_some_row.

(* ============ 4. RT-L-DENOM composition (premise-face induction) ===== *)

(* The cross-face bound law: the admission-state face's deciding row     *)
(* satisfies the denominator bound whenever it reports a decided count. *)
(* This composes the fold witness induction with the validity face -    *)
(* the T-grade member of the RT-L-DENOM family.                          *)
Theorem state_decided_le_pilot_n :
  forall (L : list ledger_row) (d : nat) (v : admission_verdict),
    (forall r, In r L -> valid_decided_bound r = true) ->
    state_of d L = Some v ->
    exists r, In r L /\ Nat.eqb (row_domain r) d = true /\ row_verdict r = v
              /\ match metric_decided r with
                 | None => True
                 | Some q => Qle_bool q (Qofnat (row_pilot_n r)) = true
                 end.
Proof.
  intros L d v Hvalid Hstate. unfold state_of in Hstate.
  pose proof (fold_state_some_row d L L (fun r Hin => Hin) None I) as Hf.
  rewrite Hstate in Hf. cbn in Hf.
  destruct Hf as [r [Hin [Hdom Hver]]].
  exists r. repeat split.
  - exact Hin.
  - exact Hdom.
  - exact Hver.
  - specialize (Hvalid r Hin). unfold valid_decided_bound in Hvalid.
    destruct (metric_decided r) eqn:Em.
    + exact Hvalid.
    + exact I.
Defined.
(* GRADE: T - the deciding-row witness comes from the fold induction;   *)
(* the metric-presence case analysis routes the None face to True and   *)
(* the Some face to the validity-face bound, which is exactly the       *)
(* premise the composition carries per row.                             *)
(* Expected: Closed under the global context. *)
Print Assumptions state_decided_le_pilot_n.

(* ================= 5. Frozen vectors (measured 2026-12-15) =========== *)

(* The canonical injection anchor: Qofnat 16 is the exact rational 16.  *)
Theorem frozen_Qofnat_anchor : Qofnat 16 = (16#1)%Q.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (injection face).      *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_Qofnat_anchor.

(* Equality-row shape (decided 1 against pilot_n 5): the bound passes   *)
(* while equality would break - exactly the measured live shape.        *)
Definition frozen_denom_row_eq : ledger_row :=
  Mk_row 31 7 1 Rv_1_2 5 [(0%nat, (1#1)%Q)] Av_admitted 3 5 301.
Theorem frozen_decided_bound_eq_row :
  valid_decided_bound frozen_denom_row_eq = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (equality-row shape).  *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_decided_bound_eq_row.

(* Multi-key metrics: the lookup face takes the FIRST decided-key match *)
(* (here the decided key 0 rides after an unrelated key 1).             *)
Definition frozen_denom_row_multi : ledger_row :=
  Mk_row 32 7 2 Rv_1_4r1 16
    [(1%nat, (2#3)%Q); (0%nat, (1#1)%Q)] Av_admitted 3 5 302.
Theorem frozen_metric_decided_first_match :
  metric_decided frozen_denom_row_multi = Some (1#1)%Q.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (first-match face).    *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_metric_decided_first_match.

(* The gate has teeth: decided 17 against pilot_n 16 fails the face.    *)
Definition frozen_denom_row_over : ledger_row :=
  Mk_row 33 7 3 Rv_1_2 16 [(0%nat, (17#1)%Q)] Av_admitted 3 5 303.
Theorem frozen_decided_bound_over_reject :
  valid_decided_bound frozen_denom_row_over = false.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (the rejection face).  *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_decided_bound_over_reject.

(* A row without the decided key: the face is vacuously true (None).    *)
Definition frozen_denom_row_none : ledger_row :=
  Mk_row 34 8 1 Rv_1_2 0 [] Av_pending 4 6 304.
Theorem frozen_metric_decided_none :
  metric_decided frozen_denom_row_none = None.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (the None face).       *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_metric_decided_none.

(* ==================== Tail audit block (measured 2026-12-15) ========

   Local 9.3 leg (charter binary, bare PATH coqc = 9.1 era banned):
   - command: coqc.exe -Q . "" -Q <verified/ledger> "" route_score_rt_l_denom.v
     (cwd verified/route_score; D:/ComplexAnalysis/attn/ocaml_work_20261101/
     opam-root/default/bin/).
   - see the seat findings volume for the measured rc, PA count, .vo magic,
     coqchk verdict, forbidden-word scan, and the live-ledger differential
     probe (18/18 decided rows within the pilot_n bound, 13 equality
     breaks registered). *)
