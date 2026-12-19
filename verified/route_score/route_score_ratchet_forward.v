(* ====================================================================
   route_score_ratchet_forward.v - forward-only theorem face of the
   BP-03-ratchet target (the nine metrics only roll forward).
   Purpose.  Theorems over route_score_ratchet_model: the gate green
     reflection, the red witness localization, the None-propagation
     arms (measured-to-unmeasured is a regression, first measurement is
     a rise), the per-metric wall (one dropped metric blocks the whole
     gate, so no family average can hide a single drop), the pointwise
     monotone closure (forward of forward is forward), and the
     per-metric coverage conjunction over all nine frozen names.
   Interface.  Consumes route_score_ratchet_model only.  Statements
     carry Set comparators only (Z.leb / Qle_bool / andb / = true).
   Dependencies.  Rocq 9.3 stdlib: List Bool PeanoNat ZArith QArith
     Lia.
   Evidence.  Target anchors: tools/capability_ratchet.py judge_gate
     :704-727 (strictly-below red, flat or above green, None
     semantics), per-metric wall :32-37 (no family average can hide a
     single drop), GATE RED line: the ratchet only rolls forward
     :942-945;
     source targets s04-ratchet R2 (gate direction) and R5 (None
     arms).
   Exit-codes.  None of its own; coqc and coqchk keep their own
     semantics.
   ==================================================================== *)

From Stdlib Require Import List Bool PeanoNat ZArith QArith Lia.
Import ListNotations.

Require Import route_score_ratchet_model.

(* ------------------------------------------------------------------ *)
(* Order lemmas on mval                                                *)
(* ------------------------------------------------------------------ *)

Lemma mval_lt_implies_not_le :
  forall w v, mval_lt w v = true -> mval_le v w = false.
Proof.
  intros w v H. unfold mval_lt in H.
  destruct w as [x|x]; destruct v as [y|y]; simpl in H |- *.
  - (* Count arm: x at-or-below y, x <> y, so y at-or-below x fails. *)
    apply andb_true_iff in H. destruct H as [Hle Hne].
    destruct ((y <=? x)%Z) eqn:Hvx; [| reflexivity].
    exfalso. apply Z.leb_le in Hle. apply Z.leb_le in Hvx.
    apply negb_true_iff in Hne. apply Z.eqb_neq in Hne. lia.
  - discriminate H.
  - discriminate H.
  - (* Rate arm: x <= y, x <> y, so y <= x fails. *)
    apply andb_true_iff in H. destruct H as [Hle Hne].
    destruct (Qle_bool y x) eqn:Hxy; [| reflexivity].
    exfalso. apply Qle_bool_iff in Hle. apply Qle_bool_iff in Hxy.
    assert (Hanti : x == y) by (apply Qle_antisym; assumption).
    assert (Hqeq : Qeq_bool x y = true) by (apply Qeq_eq_bool; exact Hanti).
    rewrite Hqeq in Hne. simpl in Hne. discriminate Hne.
Defined.
(* GRADE: T - case analysis over the four comparison arms plus the
   antisymmetry step (Z via lia, Q via Qle_antisym); the M arithmetic
   fragment inside the Count arm is a closing step, not the structure. *)

Lemma mval_le_trans :
  forall a b c,
  mval_le a b = true -> mval_le b c = true -> mval_le a c = true.
Proof.
  intros a b c Hab Hbc.
  destruct a as [x|x]; destruct b as [y|y]; destruct c as [z|z];
    simpl in Hab, Hbc |- *.
  - apply Z.leb_le in Hab. apply Z.leb_le in Hbc. apply Z.leb_le. lia.
  - discriminate Hbc.
  - discriminate Hab.
  - discriminate Hab.
  - discriminate Hab.
  - discriminate Hab.
  - discriminate Hbc.
  - apply Qle_bool_iff in Hab. apply Qle_bool_iff in Hbc.
    apply Qle_bool_iff. apply Qle_trans with y; assumption.
Defined.
(* GRADE: T - eight-arm case analysis collapsing the cross-kind arms,
   then transitivity on each total order (lia on Z, Qle_trans on Q). *)

(* ------------------------------------------------------------------ *)
(* Witness extraction from a failing per-metric conjunction            *)
(* ------------------------------------------------------------------ *)

Lemma forallb_false_witness :
  forall (A : Type) (f : A -> bool) (l : list A),
  forallb f l = false -> exists x, In x l /\ f x = false.
Proof.
  intros A f l. induction l as [| a l' IH]; simpl.
  - discriminate.
  - destruct (f a) eqn:Hfa.
    + simpl. intros H. destruct (IH H) as [x [Hx Hfx]].
      exists x. split; [right; exact Hx | exact Hfx].
    + intros _. exists a. split; [left; reflexivity | exact Hfa].
Defined.
(* GRADE: T - structural induction over the list; the failing element
   is constructed, never postulated. *)

(* ------------------------------------------------------------------ *)
(* The forward-only invariant (s04 target R2, the ask's core)          *)
(* ------------------------------------------------------------------ *)

Theorem gate_green_all_forward :
  forall base fresh : metric_vals,
  gate_ok base fresh = true ->
  forall m, In m nine_names -> le_opt (base m) (fresh m) = true.
Proof.
  intros base fresh H m Hm. unfold gate_ok in H.
  rewrite forallb_forall in H. apply H. exact Hm.
Defined.
(* GRADE: T - the reflection bridge from the boolean gate to the
   pointwise forward condition, via the forallb reflection interface. *)

Theorem gate_red_witness_below :
  forall base fresh : metric_vals,
  gate_ok base fresh = false ->
  exists m, In m nine_names /\ le_opt (base m) (fresh m) = false.
Proof.
  intros base fresh H. unfold gate_ok in H.
  destruct (forallb_false_witness metric_name
              (fun m => le_opt (base m) (fresh m)) nine_names H)
    as [m [Hm Hf]].
  exists m. split; [exact Hm | exact Hf].
Defined.
(* GRADE: T - the red verdict is localized: the failing metric is
   constructed by the witness lemma, so a red is always a named drop. *)

Theorem measured_to_unmeasured_is_regression :
  forall m v (base fresh : metric_vals),
  base m = Some v -> fresh m = None ->
  le_opt (base m) (fresh m) = false.
Proof.
  intros m v base fresh Hb Hf. rewrite Hb, Hf. reflexivity.
Defined.
(* GRADE: C - definitional closure of the measured-to-unmeasured arm
   (judge_gate :714-716); certificate face, not counted as a theorem
   KPI. *)

Theorem first_measurement_is_a_rise :
  forall m v (base fresh : metric_vals),
  base m = None -> fresh m = Some v ->
  le_opt (base m) (fresh m) = true.
Proof.
  intros m v base fresh Hb Hf. rewrite Hb, Hf. reflexivity.
Defined.
(* GRADE: C - definitional closure of the first-measurement arm
   (judge_gate :717-718); certificate face, not counted as a theorem
   KPI. *)

Theorem single_metric_drop_blocks_the_gate :
  forall base fresh m v w,
  In m nine_names -> base m = Some v -> fresh m = Some w ->
  mval_lt w v = true -> gate_ok base fresh = false.
Proof.
  intros base fresh m v w Hin Hb Hf Hlt.
  destruct (gate_ok base fresh) eqn:Hg; [| reflexivity].
  exfalso.
  assert (Hle : le_opt (base m) (fresh m) = true)
    by (apply (gate_green_all_forward base fresh Hg m Hin)).
  rewrite Hb, Hf in Hle. simpl in Hle.
  rewrite (mval_lt_implies_not_le w v Hlt) in Hle. discriminate Hle.
Defined.
(* GRADE: T - the per-metric wall: gate reflection plus the strict-drop
   arm; one dropped metric blocks the whole gate, so no family average
   can hide a single drop (extended contract :33-37). *)

Theorem forward_closure :
  forall a b c : reading_val,
  le_opt a b = true -> le_opt b c = true -> le_opt a c = true.
Proof.
  intros a b c H1 H2.
  destruct a as [x|]; destruct b as [y|]; destruct c as [z|]; simpl in *.
  - (* Some Some Some: measured chain closes on mval_le transitivity *)
    apply (mval_le_trans x y z); assumption.
  - discriminate H2.
  - discriminate H1.
  - discriminate H1.
  - (* None Some Some: first measurement then at-or-above *)
    reflexivity.
  - discriminate H2.
  - (* None None Some: flat then first measurement *)
    reflexivity.
  - (* None None None: flat both ways *)
    reflexivity.
Defined.
(* GRADE: T - the pointwise monotone closure: forward of forward is
   forward (transitivity of the per-metric order lifted through the
   None-propagation arms). *)

(* ------------------------------------------------------------------ *)
(* Per-metric coverage conjunction: the gate is exactly nine named     *)
(* clauses, family-strength and gap-fill alike; the family-average     *)
(* form is absent by construction (:32-37).                            *)
(* ------------------------------------------------------------------ *)

Theorem gate_ok_per_metric_conjunction :
  forall base fresh : metric_vals,
  gate_ok base fresh = true <->
    le_opt (base triage_classes) (fresh triage_classes) = true /\
    le_opt (base regression_vectors) (fresh regression_vectors) = true /\
    le_opt (base taxonomy_rows) (fresh taxonomy_rows) = true /\
    le_opt (base cure_patterns) (fresh cure_patterns) = true /\
    le_opt (base mcp_roster) (fresh mcp_roster) = true /\
    le_opt (base selftest_vectors) (fresh selftest_vectors) = true /\
    le_opt (base repair_action_rate) (fresh repair_action_rate) = true /\
    le_opt (base b_gate_ready_classes) (fresh b_gate_ready_classes) = true /\
    le_opt (base calibration_agreement_rate)
           (fresh calibration_agreement_rate) = true.
Proof.
  intros base fresh. unfold gate_ok.
  rewrite forallb_forall. split.
  - intros H. repeat split.
    + apply H. left. reflexivity.
    + apply H. right; left. reflexivity.
    + apply H. right; right; left. reflexivity.
    + apply H. right; right; right; left. reflexivity.
    + apply H. right; right; right; right; left. reflexivity.
    + apply H. right; right; right; right; right; left. reflexivity.
    + apply H. right; right; right; right; right; right; left. reflexivity.
    + apply H.
      right; right; right; right; right; right; right; left. reflexivity.
    + apply H.
      right; right; right; right; right; right; right; right; left.
      reflexivity.
  - intros Hnine m Hm. simpl in Hm.
    destruct Hnine as [H1 [H2 [H3 [H4 [H5 [H6 [H7 [H8 H9]]]]]]]].
    destruct Hm as [Heq|[Heq|[Heq|[Heq|[Heq|[Heq|[Heq|[Heq|[Heq|Hf]]]]]]]]].
    all: try subst m; try assumption; try destruct Hf; try assumption.
Defined.
(* GRADE: T - the per-metric coverage assertion demanded by the p2b
   ratchet ticket: the gate unfolds to exactly nine named clauses
   (six strength + three gap-fill), each metric its own wall; the
   family-average reading has no clause to live in. *)
