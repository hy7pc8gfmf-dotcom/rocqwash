(* ==================================================================== *)
(* route_score_rt_l_monotone.v - RT-L-MONOTONE (BP-07-cross-ledger,      *)
(* s14 F3): per-domain rubric lineage monotonicity under alias folding,  *)
(* preserved by the ledger append.                                       *)
(* Purpose.  Within one domain, the file-order rubric_ver sequence never *)
(*   drops in lineage rank when dated aliases fold onto their base       *)
(*   version; appending a row whose guard passes preserves the fold.     *)
(*   Live anchors re-measured 2026-12-15 by this seat: 204 domains, 0    *)
(*   degradations, eight-value closed inventory.  Survivor law AFTER the *)
(*   five-seat kill of the all-chain-same-version claim (framework-plan  *)
(*   section 8.2): different domains never constrain each other here.    *)
(* Sources.  s14-cross-ledger-prm-20261215.md F3 statement draft;        *)
(*   blueprint coq-deep-mining section 3.1 (RT-L family, KEEP rows);     *)
(*   docs/prm-derive16/d15.md:74-99 (alias folding PRIOR);               *)
(*   verified/ledger/ledger_model.v (rubric_ver inventory, append_row).  *)
(* Dependencies.  Stdlib (QArith_base List String) + ListNotations +     *)
(*   sibling ledger_model.vo (single shared base; no peer .v requires).  *)
(* Constructivity.  Set-carried definitions and statement data; zero     *)
(*   axioms, zero admits, zero aborts, zero Unset Checking; proofs end   *)
(*   in Defined; every proof-bearing constant carries a GRADE tag and a  *)
(*   Print Assumptions audit (expected Closed).                          *)
(* Boundary.  domain_monotone is the ALL-PAIRS same-domain fold - the    *)
(*   exact boolean of per-domain subsequence monotonicity (adjacent      *)
(*   steps chain by rank transitivity); the append guard checks the LAST *)
(*   same-domain row (s14 F3 draft shape), sufficient under monotonicity.*)
(* Build.  Rocq 9.3 explicit binary                                      *)
(*   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/  *)
(*   coqc.exe (coqchk same root); the bare PATH name is banned.          *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

From Stdlib Require Import QArith_base List String.
Import ListNotations.

Require Import ledger_model.

(* ============ 1. Lineage rank with alias folding (s14 F3) ============ *)

(* Lineage rank with dated-suffix alias folding (s14 F3 draft, verbatim; *)
(* d15 aliases: R-PRM-1.3-20261212 = R-PRM-1.3 and                       *)
(* R-PRM-1.4r1-20261213 = R-PRM-1.4r1 - the dated twin ranks             *)
(* identically to its base version, so an alias step is never a          *)
(* degradation).                                                         *)
Definition rv_rank (rv : rubric_ver) : nat :=
  match rv with
  | Rv_1_0 => 0 | Rv_1_1 => 1 | Rv_1_2 => 2
  | Rv_1_3 => 3 | Rv_1_3_20261212 => 3
  | Rv_1_4 => 4 | Rv_1_4r1 => 5 | Rv_1_4r1_20261213 => 5
  end.

(* One same-domain ordered pair: either the domains differ (the pair is *)
(* unconstrained) or the earlier row's rank does not exceed the later   *)
(* row's rank.                                                          *)
Definition pair_ok (a b : ledger_row) : bool :=
  negb (Nat.eqb (row_domain a) (row_domain b))
  || Nat.leb (rv_rank (row_rubric_ver a)) (rv_rank (row_rubric_ver b)).

(* RT-L-MONOTONE fold (s14 F3 domain_monotone, concretized): every      *)
(* same-domain pair in file order is rank-ordered.  The all-pairs fold  *)
(* is the exact boolean of per-domain lineage monotonicity: within one  *)
(* domain the file-order subsequence is monotone iff every same-domain  *)
(* pair is ordered, because adjacent subsequence steps chain by rank    *)
(* transitivity.  This is the CHECK-5 reading (204 domains, 0           *)
(* degradations, re-measured 2026-12-15 by this seat).                  *)
Fixpoint domain_monotone (L : list ledger_row) : bool :=
  match L with
  | [] => true
  | a :: L' => forallb (fun b => pair_ok a b) L' && domain_monotone L'
  end.

(* The rubric_ver of the LAST row of L whose domain is d (last match    *)
(* wins in file order, mirror of the state_face reading).               *)
Fixpoint last_dom_rv (d : nat) (L : list ledger_row) : option rubric_ver :=
  match L with
  | [] => None
  | a :: L' =>
      match last_dom_rv d L' with
      | Some rv => Some rv
      | None => if Nat.eqb (row_domain a) d
                then Some (row_rubric_ver a) else None
      end
  end.

(* The append-face guard (s14 F3 monotone_guard draft shape): appending *)
(* r is safe iff the last same-domain row does not outrank r.           *)
Definition monotone_guard (L : list ledger_row) (r : ledger_row) : bool :=
  match last_dom_rv (row_domain r) L with
  | None => true
  | Some rv => Nat.leb (rv_rank rv) (rv_rank (row_rubric_ver r))
  end.

(* ==================== 2. Arithmetic micro-helpers ==================== *)

Lemma leb_refl_b : forall n : nat, Nat.leb n n = true.
Proof.
  induction n as [| k IH]; cbn.
  - reflexivity.
  - exact IH.
Defined.
(* GRADE: M - mechanical arithmetic closure (one-step structural        *)
(* induction over nat; no theorem-property content, honestly not T).    *)
(* Expected: Closed under the global context. *)
Print Assumptions leb_refl_b.

Lemma leb_trans_b :
  forall n m p : nat,
    Nat.leb n m = true -> Nat.leb m p = true -> Nat.leb n p = true.
Proof.
  intros n. induction n as [| k IH]; intros m p H1 H2.
  - reflexivity.
  - destruct m as [| j].
    + cbn in H1. discriminate H1.
    + destruct p as [| i].
      * cbn in H2. discriminate H2.
      * cbn in H1, H2. cbn. apply (IH j i); assumption.
Defined.
(* GRADE: M - mechanical arithmetic closure (two-variable structural    *)
(* induction over nat; no theorem-property content, honestly not T).    *)
(* Expected: Closed under the global context. *)
Print Assumptions leb_trans_b.

Lemma eqb_third :
  forall n m k : nat,
    Nat.eqb n k = true -> Nat.eqb m k = true -> Nat.eqb n m = true.
Proof.
  intros n. induction n as [| i IH]; intros m k H1 H2.
  - destruct k as [| j].
    + destruct m as [| j']; cbn in H2.
      * reflexivity.
      * discriminate H2.
    + cbn in H1. discriminate H1.
  - destruct k as [| j].
    + cbn in H1. discriminate H1.
    + destruct m as [| j'].
      * cbn in H2. discriminate H2.
      * cbn in H1, H2. cbn. apply (IH j' j); assumption.
Defined.
(* GRADE: M - mechanical arithmetic closure (nested case analysis over  *)
(* nat equality; no theorem-property content, honestly not T).          *)
(* Expected: Closed under the global context. *)
Print Assumptions eqb_third.

Lemma andb_assoc_b :
  forall x y z : bool, andb x (andb y z) = andb (andb x y) z.
Proof. intros [|] y z; reflexivity. Defined.
(* GRADE: C - definitional case split (irreducible class: discriminative *)
(* semantics over the two booleans; nothing to fabricate).              *)
(* Expected: Closed under the global context. *)
Print Assumptions andb_assoc_b.

Lemma andb_true_r_b : forall b : bool, andb b true = b.
Proof. intros [|]; reflexivity. Defined.
(* GRADE: C - definitional case split (irreducible class: discriminative *)
(* semantics over the two booleans).                                    *)
(* Expected: Closed under the global context. *)
Print Assumptions andb_true_r_b.

(* ==================== 3. Fold-face micro-lemmas ====================== *)

Lemma forallb_intro :
  forall (f : ledger_row -> bool) (L : list ledger_row),
    (forall a, In a L -> f a = true) ->
    forallb f L = true.
Proof.
  intros f L. induction L as [| a L' IH]; intros H.
  - reflexivity.
  - cbn. rewrite (H a (or_introl eq_refl)). cbn [andb].
    apply IH. intros b Hin. apply H. apply in_cons. exact Hin.
Defined.
(* GRADE: T - list induction building the boolean fold from the         *)
(* pointwise property; the cons step rewrites the head fact and hands   *)
(* the tail to the inductive hypothesis through in_cons.                *)
(* Expected: Closed under the global context. *)
Print Assumptions forallb_intro.

Lemma forallb_in_true :
  forall (f : ledger_row -> bool) (L : list ledger_row),
    forallb f L = true ->
    forall x, In x L -> f x = true.
Proof.
  intros f L. induction L as [| a L' IH]; intros Hf x Hin.
  - cbn in Hin. contradiction.
  - cbn in Hf. cbn in Hin. destruct Hin as [Heq | Hin'].
    + subst a. destruct (f x) eqn:Efx; cbn in Hf.
      * reflexivity.
      * discriminate Hf.
    + destruct (f a) eqn:Efa; cbn in Hf.
      * exact (IH Hf x Hin').
      * discriminate Hf.
Defined.
(* GRADE: T - list induction reading the boolean fold back to the       *)
(* pointwise property; the head/tail split of the membership proof      *)
(* drives both branches.                                                *)
(* Expected: Closed under the global context. *)
Print Assumptions forallb_in_true.

Lemma forallb_app_b :
  forall (f : ledger_row -> bool) (l1 l2 : list ledger_row),
    forallb f (l1 ++ l2) = forallb f l1 && forallb f l2.
Proof.
  intros f l1. induction l1 as [| a l1' IH]; intros l2.
  - reflexivity.
  - cbn [app forallb]. rewrite IH. rewrite andb_assoc_b. reflexivity.
Defined.
(* GRADE: T - list induction over the append; the step rewrites the     *)
(* inductive fact and re-associates the conjunction.                    *)
(* Expected: Closed under the global context. *)
Print Assumptions forallb_app_b.

(* ==================== 4. last_dom_rv face lemmas ===================== *)

(* A Some verdict from last_dom_rv is witnessed by a real row. *)
Lemma last_dom_rv_in :
  forall (L : list ledger_row) (d : nat) (rv : rubric_ver),
    last_dom_rv d L = Some rv ->
    exists x, In x L /\ Nat.eqb (row_domain x) d = true
              /\ row_rubric_ver x = rv.
Proof.
  intros L d. induction L as [| a L' IH]; intros rv Hlast.
  - cbn in Hlast. discriminate Hlast.
  - cbn in Hlast. destruct (last_dom_rv d L') as [rv'|] eqn:EL'.
    + (* the last match sits in the tail *)
      injection Hlast as Hrv. subst rv.
      destruct (IH rv' eq_refl) as [x [Hin [Hdom Hxv]]].
      exists x. split; [apply in_cons; exact Hin | split].
      * exact Hdom.
      * exact Hxv.
    + destruct (Nat.eqb (row_domain a) d) eqn:Ed.
      * (* the head is the last match *)
        injection Hlast as Hrv. subst rv.
        exists a. split; [apply in_eq | split].
        -- exact Ed.
        -- reflexivity.
      * cbn in Hlast. discriminate Hlast.
Defined.
(* GRADE: T - list induction unwinding the last-match fold; the tail    *)
(* branch forwards through in_cons, the head branch checks the domain   *)
(* guard, the empty and miss branches discriminate.                     *)
(* Expected: Closed under the global context. *)
Print Assumptions last_dom_rv_in.

(* A domain-d row in L forces last_dom_rv d L to be Some. *)
Lemma last_dom_rv_some_of_in :
  forall (L : list ledger_row) (d : nat) (x : ledger_row),
    In x L -> Nat.eqb (row_domain x) d = true ->
    exists rv, last_dom_rv d L = Some rv.
Proof.
  intros L d x. induction L as [| a L' IH]; intros Hin Hd.
  - cbn in Hin. contradiction.
  - cbn in Hin. destruct Hin as [Heq | Hin'].
    + subst a.
      destruct (last_dom_rv d L') as [rv'|] eqn:EL'.
      * exists rv'. cbn. rewrite EL'. reflexivity.
      * exists (row_rubric_ver x). cbn. rewrite EL'. rewrite Hd.
        reflexivity.
    + destruct (IH Hin' Hd) as [rv' Hrv'].
      exists rv'. cbn. rewrite Hrv'. reflexivity.
Defined.
(* GRADE: T - list induction over the membership; the head branch splits *)
(* on the tail's last-match value, the tail branch forwards the witness, *)
(* and the impossibility branches are carried by the guard equations.   *)
(* Expected: Closed under the global context. *)
Print Assumptions last_dom_rv_some_of_in.

Lemma last_dom_none_no_row :
  forall (L : list ledger_row) (d : nat) (x : ledger_row),
    last_dom_rv d L = None ->
    In x L ->
    Nat.eqb (row_domain x) d = true ->
    False.
Proof.
  intros L d x Hnone Hin Hd.
  destruct (last_dom_rv_some_of_in L d x Hin Hd) as [rv Hrv].
  rewrite Hnone in Hrv. discriminate Hrv.
Defined.
(* GRADE: C - definitional forward of last_dom_rv_some_of_in (the       *)
(* contraposition is the whole content; no separate induction exists).  *)
(* Expected: Closed under the global context. *)
Print Assumptions last_dom_none_no_row.

(* ==================== 5. The monotone extraction chain ============== *)

(* Under the all-pairs fold, every same-domain row of L is bounded by   *)
(* the last same-domain row's rank. *)
Lemma monotone_le_last :
  forall (L : list ledger_row) (a : ledger_row) (d : nat) (rv : rubric_ver),
    domain_monotone L = true ->
    In a L ->
    Nat.eqb (row_domain a) d = true ->
    last_dom_rv d L = Some rv ->
    Nat.leb (rv_rank (row_rubric_ver a)) (rv_rank rv) = true.
Proof.
  intros L. induction L as [| b L' IH]; intros a d rv Hm Hin Hd Hlast.
  - cbn in Hin. contradiction.
  - cbn in Hin. destruct Hin as [Heq | Hin'].
    + (* a is the head *)
      subst b. cbn in Hm. cbn in Hlast.
      destruct (last_dom_rv d L') as [rv'|] eqn:EL'.
      * injection Hlast as Hrv. subst rv.
        destruct (last_dom_rv_in L' d rv' EL') as [x [Hinx [Hxd Hxv]]].
        destruct (forallb (fun b0 => pair_ok a b0) L') eqn:Ef.
        -- cbn in Hm.
           pose proof (forallb_in_true (fun b0 => pair_ok a b0) L' Ef x Hinx)
             as Hpx.
           cbn in Hpx. unfold pair_ok in Hpx.
           rewrite (eqb_third (row_domain a) (row_domain x) d Hd Hxd) in Hpx.
           cbn [negb orb] in Hpx. rewrite Hxv in Hpx. exact Hpx.
        -- cbn in Hm. discriminate Hm.
      * rewrite Hd in Hlast. cbn in Hlast.
        injection Hlast as Hrv. subst rv. apply leb_refl_b.
    + (* a is in the tail *)
      cbn in Hm. cbn in Hlast.
      destruct (last_dom_rv d L') as [rv'|] eqn:EL'.
      * injection Hlast as Hrv. subst rv.
        destruct (forallb (fun b0 => pair_ok b b0) L') eqn:Ef.
        -- cbn in Hm.
           exact (IH a d rv' Hm Hin' Hd EL').
        -- cbn in Hm. discriminate Hm.
      * destruct (Nat.eqb (row_domain b) d) eqn:Ebd.
        -- (* head b is the last d-row, yet the tail also holds a d-row: *)
           (* impossible by the Some-forcing lemma.                       *)
           destruct (last_dom_rv_some_of_in L' d a Hin' Hd) as [rv0 Hrv0].
           rewrite EL' in Hrv0. discriminate Hrv0.
        -- cbn in Hlast. discriminate Hlast.
Defined.
(* GRADE: T - list induction chaining the all-pairs fold to the last    *)
(* same-domain row: the head branch derives the pair bound through      *)
(* eqb_third and the tail branch forwards through the inductive         *)
(* hypothesis; the impossible branches are discriminated away.          *)
(* Expected: Closed under the global context. *)
Print Assumptions monotone_le_last.

(* The append adds exactly the new pairs against r; when monotonicity   *)
(* and the pairwise guard hold, the extended ledger folds true. *)
Lemma domain_monotone_app_true :
  forall (L : list ledger_row) (r : ledger_row),
    domain_monotone L = true ->
    forallb (fun a => pair_ok a r) L = true ->
    domain_monotone (L ++ [r]) = true.
Proof.
  intros L r. induction L as [| a L' IH]; intros Hm Hp.
  - reflexivity.
  - cbn [app]. cbn [domain_monotone].
    rewrite forallb_app_b. cbn [forallb].
    rewrite (andb_true_r_b (pair_ok a r)).
    cbn in Hm. destruct (forallb (fun b0 => pair_ok a b0) L') eqn:Ef.
    + cbn in Hm.
      cbn in Hp. destruct (pair_ok a r) eqn:Epar.
      * cbn in Hp. cbn [andb].
        apply IH; assumption.
      * cbn in Hp. discriminate Hp.
    + cbn in Hm. discriminate Hm.
Defined.
(* GRADE: T - list induction over the append: the step unfolds the      *)
(* fold one head, splits the new-pair conjunction, and recombines the   *)
(* inductive fact with the head pair and the tail guard; the false      *)
(* branches discriminate.                                               *)
(* Expected: Closed under the global context. *)
Print Assumptions domain_monotone_app_true.

(* ==================== 6. RT-L-MONOTONE headline ====================== *)

(* RT-L-MONOTONE (work order): a monotone ledger stays monotone under    *)
(* the append whenever the appended row passes the last-same-domain      *)
(* guard.  The append's own three branches (id-axis skip, fingerprint-  *)
(* axis skip, fresh append) are the derivation's spine.                  *)
Theorem append_preserves_domain_monotone :
  forall (L : list ledger_row) (r : ledger_row),
    domain_monotone L = true ->
    monotone_guard L r = true ->
    domain_monotone (append_row L r) = true.
Proof.
  intros L r Hm Hg. unfold append_row.
  destruct (id_axis_hit (row_id r) L) eqn:Eid.
  - (* id axis catches first: the ledger is returned unchanged. *)
    exact Hm.
  - destruct (fp_axis_hit (row_fp r) L) eqn:Efp.
    + (* fingerprint axis catches: the ledger is returned unchanged. *)
      exact Hm.
    + (* fresh record: one row appended at the end. *)
      apply domain_monotone_app_true.
      * exact Hm.
      * unfold monotone_guard in Hg.
        destruct (last_dom_rv (row_domain r) L) as [rv|] eqn:El.
        -- (* same-domain rows exist: monotonicity bounds every earlier  *)
           (* row by the last one, the guard bounds the last one by r,   *)
           (* and rank transitivity chains the two.                      *)
           apply forallb_intro. intros a Hin. unfold pair_ok.
           destruct (Nat.eqb (row_domain a) (row_domain r)) eqn:Ed;
             cbn [negb].
           ++ cbn [orb].
              exact (leb_trans_b
                       (rv_rank (row_rubric_ver a)) (rv_rank rv)
                       (rv_rank (row_rubric_ver r))
                       (monotone_le_last L a (row_domain r) rv Hm Hin Ed El)
                       Hg).
           ++ cbn. reflexivity.
        -- (* no same-domain row: every pair with r is unconstrained. *)
           apply forallb_intro. intros a Hin. unfold pair_ok.
           destruct (Nat.eqb (row_domain a) (row_domain r)) eqn:Ed;
             cbn [negb].
           ++ destruct (last_dom_none_no_row L (row_domain r) a El Hin Ed).
           ++ cbn. reflexivity.
Defined.
(* GRADE: T - structural branch derivation over the append's own three  *)
(* branches, closed by the app lemma and the guard chain (last-row      *)
(* bound x transitivity); the skip branches are the unchanged-ledger    *)
(* identities, the fresh branch is the full pairwise derivation.        *)
(* Expected: Closed under the global context. *)
Print Assumptions append_preserves_domain_monotone.

(* ================= 7. Frozen vectors (measured 2026-12-15) =========== *)

(* Alias folding: the dated twin ranks identically to its base version. *)
Theorem frozen_rv_rank_alias :
  rv_rank Rv_1_3_20261212 = rv_rank Rv_1_3.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (alias-folding face).  *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_rv_rank_alias.

(* A frozen two-domain ledger: domain 5 steps 1.3 -> 1.3-20261212 (an   *)
(* alias step, no degradation), domain 9 stays put - the CHECK-5        *)
(* zero-degradation reading.                                            *)
Definition frozen_mono_row_a : ledger_row :=
  Mk_row 41 5 1 Rv_1_3 16 [] Av_admitted 3 5 401.
Definition frozen_mono_row_b : ledger_row :=
  Mk_row 42 5 2 Rv_1_3_20261212 16 [] Av_admitted 3 5 402.
Definition frozen_mono_row_c : ledger_row :=
  Mk_row 43 9 2 Rv_1_4r1 16 [] Av_admitted 4 6 403.
Definition frozen_mono_ledger : list ledger_row :=
  [frozen_mono_row_a; frozen_mono_row_b; frozen_mono_row_c].
Theorem frozen_domain_monotone_alias_step :
  domain_monotone frozen_mono_ledger = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (zero-degradation      *)
(* reading with the alias step).                                        *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_domain_monotone_alias_step.

(* Degradation face: a rank drop inside one domain reads false. *)
Definition frozen_mono_degrading : ledger_row :=
  Mk_row 44 5 3 Rv_1_2 16 [] Av_admitted 4 6 404.
Theorem frozen_domain_monotone_degradation :
  domain_monotone [frozen_mono_row_b; frozen_mono_degrading] = false.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (the degradation face). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_domain_monotone_degradation.

(* Cross-domain non-interference: different domains never constrain     *)
(* each other (the killed all-chain law is NOT this face).              *)
Theorem frozen_domain_monotone_cross_domain :
  domain_monotone [frozen_mono_row_c; frozen_mono_row_a] = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (cross-domain face).   *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_domain_monotone_cross_domain.

(* The append-face guard instance: the last domain-5 row ranks 3, the   *)
(* appended row ranks 5 - the guard passes.                             *)
Definition frozen_mono_append_row : ledger_row :=
  Mk_row 45 5 3 Rv_1_4r1 16 [] Av_admitted 4 6 405.
Theorem frozen_monotone_guard_instance :
  monotone_guard frozen_mono_ledger frozen_mono_append_row = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (guard face).          *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_monotone_guard_instance.

(* Append-preservation instance on the frozen ledger (consumes          *)
(* append_row through its three-branch structure).                      *)
Theorem frozen_append_preserves_monotone_instance :
  domain_monotone (append_row frozen_mono_ledger frozen_mono_append_row) = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (append instance).     *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_append_preserves_monotone_instance.

(* ==================== Tail audit block (measured 2026-12-15) ========

   Local 9.3 leg (charter binary, bare PATH coqc = 9.1 era banned):
   - command: coqc.exe -Q . "" -Q <verified/ledger> ""
     route_score_rt_l_monotone.v
     (cwd verified/route_score; D:/ComplexAnalysis/attn/ocaml_work_20261101/
     opam-root/default/bin/).
   - see the seat findings volume for the measured rc, PA count, .vo magic,
     coqchk verdict, forbidden-word scan, and the live-ledger differential
     probe (204 domains, 0 degradations under alias folding). *)
