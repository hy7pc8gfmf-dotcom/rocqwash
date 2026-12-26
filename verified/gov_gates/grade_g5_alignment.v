(* ==================================================================
   Governance gate model 5: grading-ladder and G5 alignment (wave
   RW-GOVGATES-20261225, package A-1, lane gov_gates).
   Mission.        Pure Set-carried grading decisions shared with the
                   proof-parse runtime.  The kernel-locked facts: a
                   hypothesis-only rewrite chain never earns the T
                   grade by itself; a T grade implies one of the five
                   positive-evidence clauses; an engaged T never trips
                   the G5 hard red (no false kills), while a
                   disengaged T always trips it (G5 is not a rubber
                   stamp); a C grade under non-strict G5 is note-only.
                   Zero IO, zero wall clock, zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool Nat.
   References.     Work-order document sections 2.2 (model 5), 4.6;
                   whitepaper v1.1 G5 disambiguation (193 hard-red
                   false kills reduced to 0 on the 591-theorem sweep).
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context
                   (file tail).  Prototype theorems ported verbatim
                   from assets/models/grade_g5_final.v.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/gov_gates "";
                   the bare PATH name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool Nat.

Inductive cmt_grade : Set := GC | GM | GT | GU.

Record t_evidence : Set := mkEv {
  has_ind : bool;
  has_destruct : bool;
  rewrite_ge2 : bool;
  rewrite_hits_ref : bool;
  lemma_apply_pair : bool;
  assert_contradiction : bool
}.

Definition grade_t_ev (e : t_evidence) : cmt_grade :=
  if has_ind e then GT
  else if has_destruct e then GT
  else if rewrite_ge2 e && rewrite_hits_ref e then GT
  else if lemma_apply_pair e then GT
  else if assert_contradiction e then GT
  else GU.

Theorem hypothesis_only_rewrites_alone_never_T : forall (e : t_evidence),
  has_ind e = false -> has_destruct e = false -> rewrite_hits_ref e = false ->
  lemma_apply_pair e = false -> assert_contradiction e = false ->
  grade_t_ev e <> GT.
Proof.
  intros [ind destr rge2 rhit lpair ac] E1 E2 E3 E4 E5 H.
  destruct ind, destr, rge2, rhit, lpair, ac;
    simpl in E1, E2, E3, E4, E5, H;
    try discriminate E1; try discriminate E2; try discriminate E3;
    try discriminate E4; try discriminate E5; discriminate H.
Qed.

Theorem grade_ev_GT_positive_evidence : forall (e : t_evidence),
  grade_t_ev e = GT ->
  has_ind e = true \/ has_destruct e = true
  \/ (rewrite_ge2 e = true /\ rewrite_hits_ref e = true)
  \/ lemma_apply_pair e = true \/ assert_contradiction e = true.
Proof.
  intros e H. unfold grade_t_ev in H.
  destruct (has_ind e) eqn:E1; [left; reflexivity |].
  destruct (has_destruct e) eqn:E2; [right; left; reflexivity |].
  destruct (rewrite_ge2 e && rewrite_hits_ref e) eqn:E3.
  - apply andb_true_iff in E3. right. right. left. exact E3.
  - destruct (lemma_apply_pair e) eqn:E4.
    + right. right. right. left. reflexivity.
    + destruct (assert_contradiction e) eqn:E5; [| discriminate].
      right. right. right. right. reflexivity.
Qed.

(* Aligned G5 gate: engaged = has_struct \/ has_red \/ has_lemma_move *)
Definition g5_hard_red (g : cmt_grade) (engaged strict : bool) : bool :=
  if engaged then false
  else match g with GT => true | _ => strict end.

Theorem engaged_T_never_g5_hard_red : forall strict,
  g5_hard_red GT true strict = false.
Proof. intros. reflexivity. Qed.

Theorem disengaged_T_always_g5_hard_red : forall strict,
  g5_hard_red GT false strict = true.
Proof. intros. reflexivity. Qed.

Theorem c_grade_non_strict_only_note : forall engaged,
  g5_hard_red GC engaged false = false.
Proof. intros engaged. unfold g5_hard_red. destruct engaged; reflexivity. Qed.

Print Assumptions hypothesis_only_rewrites_alone_never_T.
Print Assumptions grade_ev_GT_positive_evidence.
Print Assumptions engaged_T_never_g5_hard_red.
Print Assumptions disengaged_T_always_g5_hard_red.
