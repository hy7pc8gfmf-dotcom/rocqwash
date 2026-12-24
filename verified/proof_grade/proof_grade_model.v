(* ==================================================================
   Proof grading model: corrected CMT ladder and toy gates G1-G7
   (wave RW-UPG8, seat impl8-grade, lane A proof_grade).
   Mission.        Pure Set-carried grading decisions: the tactic-kind
                   AST, the corrected grade_cmt with the
                   GradeUnclassified bucket, the five-clause positive
                   evidence whitelist, the toy scan class, the G5 gate
                   under the fixed ruling (T-grade zero same-face
                   Definition consumption = hard red TOY_T_MASQUERADE;
                   C/M zero consumption = the certificate-only record;
                   strict_g5 defaults to false), and the G6
                   self-reference and G7 annotation gates.  Zero IO,
                   zero wall clock, zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool List Arith.
   References.     Wave design document part 5; matrices D-2, D-10.
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context (file
                   tail).  Prototype theorems ported verbatim; the
                   datatypes extend additively; grade_cmt_ext extends
                   the ported grade_cmt without rewriting it.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/proof_grade "";
                   the bare PATH name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool List Arith.
Import ListNotations.

(* ------------------------------------------------------------------
   Ported core, verbatim from the kernel-verified prototype
   (models/proof_grade_core.v).  Two additive datatype extensions are
   applied and are the only edits inside this block: the constructor
   TKAssumption joins tac_kind before TKOther (the corrected table names
   assumption as its own kind), and four fields join the tail of
   proof_sig (the clause-4 and clause-5 evidence observations plus the
   G5 consumption count).  Every definition and every theorem below
   keeps its prototype statement and proof unchanged.
   ------------------------------------------------------------------ *)

Inductive tac_kind : Set :=
| TKVmCompute | TKReflexivity | TKExact | TKLia | TKLqa | TKOmega | TKIntuition
| TKInduction | TKDestruct | TKRewrite | TKApply | TKUnfold | TKContradiction
| TKAssert | TKExists | TKIntros | TKAuto | TKAssumption | TKOther.

Record proof_sig : Set := mkSig {
  tactics : list tac_kind;
  consumes_same_def : bool;
  self_references : bool;
  def_projection_only : bool;
  has_apply_def_ref : bool;
  second_step_after_apply : bool;
  prior_nontrivial_assert : bool;
  def_consumptions : nat
}.

Definition all_in (pred : tac_kind -> bool) (l : list tac_kind) : bool :=
  forallb pred l.

Definition is_c_tactic (t : tac_kind) : bool :=
  match t with TKVmCompute | TKReflexivity | TKExact => true | _ => false end.
Definition is_m_tactic (t : tac_kind) : bool :=
  match t with TKLia | TKLqa | TKOmega | TKIntuition => true | _ => false end.
Definition is_structural_tactic (t : tac_kind) : bool :=
  match t with TKInduction | TKDestruct | TKRewrite | TKApply | TKContradiction | TKUnfold => true | _ => false end.

Inductive cmt_grade : Set := GradeC | GradeM | GradeT | GradeUnclassified.

(* Corrected positive-evidence grading: no default-fallback to T *)
Fixpoint any_structural_chain (ts : list tac_kind) : nat :=
  match ts with
  | [] => 0
  | TKRewrite :: rest => S (any_structural_chain rest)
  | _ :: rest => any_structural_chain rest
  end.

Definition grade_cmt (s : proof_sig) : cmt_grade :=
  let ts := tactics s in
  match ts with
  | [] => GradeUnclassified
  | _ =>
    if all_in is_c_tactic ts then GradeC
    else if andb (all_in is_m_tactic ts) (negb (existsb is_structural_tactic ts)) then GradeM
    else if existsb (fun t => match t with TKInduction | TKDestruct | TKContradiction => true | _ => false end) ts then GradeT
    else if Nat.ltb 1 (any_structural_chain ts) then GradeT
    else GradeUnclassified
  end.

Definition counts_as_nontrivial_t (g : cmt_grade) : bool :=
  match g with GradeT => true | _ => false end.

Theorem grade_CM_never_counts_as_T : forall s,
  grade_cmt s = GradeC \/ grade_cmt s = GradeM -> counts_as_nontrivial_t (grade_cmt s) = false.
Proof. intros s H. destruct H as [H|H]; rewrite H; reflexivity. Qed.

Theorem gradeT_requires_structural_evidence : forall s,
  grade_cmt s = GradeT ->
  existsb (fun t => match t with TKInduction | TKDestruct | TKContradiction => true | _ => false end) (tactics s) = true
  \/ Nat.ltb 1 (any_structural_chain (tactics s)) = true.
Proof.
  intros s H. unfold grade_cmt in H. destruct (tactics s) as [|t ts]; try discriminate.
  destruct (all_in is_c_tactic (t :: ts)) eqn:E1; try discriminate.
  destruct (all_in is_m_tactic (t :: ts) && negb (existsb is_structural_tactic (t :: ts))) eqn:E2; try discriminate.
  destruct (existsb (fun t0 => match t0 with TKInduction | TKDestruct | TKContradiction => true | _ => false end) (t :: ts)) eqn:E3.
  - left. reflexivity.
  - destruct (Nat.ltb 1 (any_structural_chain (t :: ts))) eqn:E4; [|discriminate].
    right. reflexivity.
Qed.

(* Toy STRONG / TOY LIGHT as separate independent function (never mixed into CMT label) *)
Inductive toy_class : Set := ToyStrong | ToyLight | ToyNonTrivial.

Definition is_heavy_tactic (t : tac_kind) : bool :=
  match t with TKInduction | TKDestruct | TKContradiction => true | _ => false end.

Definition toy_scan_class (s : proof_sig) : toy_class :=
  let n := length (tactics s) in
  if Nat.leb n 2 && all_in is_c_tactic (tactics s) then ToyStrong
  else if Nat.leb n 5 && negb (existsb is_heavy_tactic (tactics s)) then ToyLight
  else ToyNonTrivial.

(* G5 engineering value & G6 self-reference & G7 annotation gate
   (prototype binary form, kept verbatim; the corrected graded form of
   the same gates follows in the extension section) *)
Inductive gate_verdict : Set := GateGreen | GateRed.

Definition g5_gate (s : proof_sig) : gate_verdict :=
  if self_references s then GateRed
  else if consumes_same_def s && negb (def_projection_only s) then GateGreen
  else GateRed.

Definition g7_gate (annotated : option cmt_grade) (s : proof_sig) : gate_verdict :=
  match annotated with
  | Some g => if (match g, grade_cmt s with GradeC, GradeC | GradeM, GradeM | GradeT, GradeT | _, _ => false end) then GateGreen else GateRed
  | None => GateRed
  end.

Theorem self_reference_always_red : forall s, self_references s = true -> g5_gate s = GateRed.
Proof. intros s H. unfold g5_gate. rewrite H. reflexivity. Qed.

Theorem c_grade_cannot_be_annotated_T : forall s, grade_cmt s = GradeC -> g7_gate (Some GradeT) s = GateRed.
Proof. intros s H. unfold g7_gate. rewrite H. reflexivity. Qed.

(* ------------------------------------------------------------------
   Corrected grading (the wave table).  grade_cmt_ext implements the
   corrected short-circuit order: C on the all-certificate face, M when
   the closing tactic is an M-closer and no structural tactic appears
   (exists, intros and unfold pre-steps do not break M), T only on one
   of the five positive structural evidence clauses, U otherwise.
   ------------------------------------------------------------------ *)

Fixpoint last_kind (ts : list tac_kind) : tac_kind :=
  match ts with
  | [] => TKOther
  | [t] => t
  | _ :: rest => last_kind rest
  end.

Definition last_is_m_closer (ts : list tac_kind) : bool :=
  match ts with
  | [] => false
  | _ :: _ => is_m_tactic (last_kind ts)
  end.

(* the corrected no-structural set for the M check: the corrected table
   lists induction, destruct, rewrite, apply, contradiction and no
   longer counts unfold (unfold pre-steps do not break M) *)
Definition is_struct_mcheck (t : tac_kind) : bool :=
  match t with TKInduction | TKDestruct | TKRewrite | TKApply | TKContradiction => true | _ => false end.

Definition is_rewrite_kind (t : tac_kind) : bool :=
  match t with TKRewrite => true | _ => false end.
Definition is_contradiction_kind (t : tac_kind) : bool :=
  match t with TKContradiction => true | _ => false end.

(* the trivial-face set: single-step apply of a context assumption or a
   non-referenced name, assumption, the automated trivial closures
   (auto, trivial), reflexivity, and the residual kind.  Whenever every
   tactic lands here and no apply references a same-face Definition
   name, no positive evidence clause can fire. *)
Definition is_trivial_kind (t : tac_kind) : bool :=
  match t with TKApply | TKAssumption | TKAuto | TKReflexivity | TKOther => true | _ => false end.

Definition has_only_trivial_apply_or_auto (s : proof_sig) : bool :=
  match tactics s with
  | [] => false
  | _ => all_in is_trivial_kind (tactics s) && negb (has_apply_def_ref s)
  end.

(* clause 1 and clause 2: induction or elim, and destruct (the
   conservative reading keeps destruct as structural evidence) *)
Definition is_struct_evidence_kind (t : tac_kind) : bool :=
  match t with TKInduction | TKDestruct => true | _ => false end.

(* the five-clause positive structural evidence whitelist:
   1-2 induction/elim or destruct; 3 a rewrite chain of at least two;
   4 apply (or rewrite) referencing a same-face Definition or Fixpoint
     name accompanied by a second reasoning step beyond unfold/intros;
   5 contradiction preceded by a nontrivial assert/have. *)
Definition positive_evidence (s : proof_sig) : bool :=
  existsb is_struct_evidence_kind (tactics s)
  || Nat.ltb 1 (any_structural_chain (tactics s))
  || (has_apply_def_ref s && second_step_after_apply s)
  || (existsb is_contradiction_kind (tactics s) && prior_nontrivial_assert s).

Definition grade_cmt_ext (s : proof_sig) : cmt_grade :=
  let ts := tactics s in
  match ts with
  | [] => GradeUnclassified
  | _ =>
    if all_in is_c_tactic ts then GradeC
    else if last_is_m_closer ts && negb (existsb is_struct_mcheck ts) then GradeM
    else if positive_evidence s then GradeT
    else GradeUnclassified
  end.

(* ------------------------------------------------------------------
   The G5 ruling.  Consumption scope: references to same-face
   Definition or Fixpoint names issued by apply, rewrite, unfold or
   destruct (the corrected table's verb set; vm_compute is outside the
   verb set, so a pure vm_compute C-face certificate genuinely has zero
   consumption).  T-grade zero consumption is the hard red
   TOY_T_MASQUERADE; C/M-grade zero consumption is the certificate-only
   record and never a red; the strict flag forces a red on zero
   consumption at every grade and defaults to false.
   ------------------------------------------------------------------ *)

Inductive g5_verdict : Set :=
| G5Consumed | G5CertificateOnly | G5ToyTMasquerade | G5StrictViolation.

Definition strict_g5_default : bool := false.

Definition g5_verdict_of (s : proof_sig) (strict : bool) : g5_verdict :=
  if Nat.ltb 0 (def_consumptions s) then G5Consumed
  else if strict then G5StrictViolation
  else match grade_cmt_ext s with
       | GradeT => G5ToyTMasquerade
       | _ => G5CertificateOnly
       end.

Definition g5_hard_red (v : g5_verdict) : bool :=
  match v with G5ToyTMasquerade | G5StrictViolation => true | _ => false end.

Definition g6_verdict (s : proof_sig) : gate_verdict :=
  if self_references s then GateRed else GateGreen.

(* corrected G7: the annotation must be present and must equal the
   corrected grade; a U-grade theorem annotated T lands red through the
   mismatch arm *)
Definition g7_gate_ext (annotated : option cmt_grade) (s : proof_sig) : gate_verdict :=
  match annotated with
  | None => GateRed
  | Some g =>
      if match g, grade_cmt_ext s with
         | GradeC, GradeC | GradeM, GradeM | GradeT, GradeT
         | GradeUnclassified, GradeUnclassified => true
         | _, _ => false
         end
      then GateGreen else GateRed
  end.

(* ------------------------------------------------------------------
   Packing for the differential bridge: one nat per decision row.
   row_of_sig = kpi + 2 * g5 + 8 * toy + 24 * grade (range 0..95).
   ------------------------------------------------------------------ *)

Definition grade_nat (g : cmt_grade) : nat :=
  match g with GradeC => 0 | GradeM => 1 | GradeT => 2 | GradeUnclassified => 3 end.
Definition toy_nat (t : toy_class) : nat :=
  match t with ToyStrong => 0 | ToyLight => 1 | ToyNonTrivial => 2 end.
Definition g5_nat (v : g5_verdict) : nat :=
  match v with G5Consumed => 0 | G5CertificateOnly => 1 | G5ToyTMasquerade => 2 | G5StrictViolation => 3 end.

Definition row_of_sig (s : proof_sig) : nat :=
  (if counts_as_nontrivial_t (grade_cmt_ext s) then 1 else 0)
  + 2 * g5_nat (g5_verdict_of s strict_g5_default)
  + 8 * toy_nat (toy_scan_class s)
  + 24 * grade_nat (grade_cmt_ext s).

(* ------------------------------------------------------------------
   List helper lemmas.
   ------------------------------------------------------------------ *)

Lemma trivial_heavy_disjoint : forall t,
  is_trivial_kind t = true -> is_heavy_tactic t = false.
Proof.
  intros t H. destruct t; simpl in H; simpl; try reflexivity;
    exfalso; discriminate H.
Qed.

Lemma all_trivial_no_heavy : forall ts,
  all_in is_trivial_kind ts = true -> existsb is_heavy_tactic ts = false.
Proof.
  induction ts as [|t ts IH]; simpl; intros H.
  - reflexivity.
  - unfold all_in in H. simpl in H. apply andb_prop in H.
    destruct H as [Ht Hr]. rewrite (trivial_heavy_disjoint t Ht).
    simpl. apply IH. exact Hr.
Qed.

Lemma trivial_struct_evidence_disjoint : forall t,
  is_trivial_kind t = true -> is_struct_evidence_kind t = false.
Proof.
  intros t H. destruct t; simpl in H; simpl; try reflexivity;
    exfalso; discriminate H.
Qed.

Lemma all_trivial_no_struct_evidence : forall ts,
  all_in is_trivial_kind ts = true -> existsb is_struct_evidence_kind ts = false.
Proof.
  induction ts as [|t ts IH]; simpl; intros H.
  - reflexivity.
  - unfold all_in in H. simpl in H. apply andb_prop in H.
    destruct H as [Ht Hr]. rewrite (trivial_struct_evidence_disjoint t Ht).
    simpl. apply IH. exact Hr.
Qed.

Lemma trivial_contra_disjoint : forall t,
  is_trivial_kind t = true -> is_contradiction_kind t = false.
Proof.
  intros t H. destruct t; simpl in H; simpl; try reflexivity;
    exfalso; discriminate H.
Qed.

Lemma all_trivial_no_contra : forall ts,
  all_in is_trivial_kind ts = true -> existsb is_contradiction_kind ts = false.
Proof.
  induction ts as [|t ts IH]; simpl; intros H.
  - reflexivity.
  - unfold all_in in H. simpl in H. apply andb_prop in H.
    destruct H as [Ht Hr]. rewrite (trivial_contra_disjoint t Ht).
    simpl. apply IH. exact Hr.
Qed.

Lemma all_trivial_no_rewrite_exists : forall ts,
  all_in is_trivial_kind ts = true -> existsb is_rewrite_kind ts = false.
Proof.
  induction ts as [|t ts IH]; simpl; intros H.
  - reflexivity.
  - unfold all_in in H. simpl in H. apply andb_prop in H.
    destruct H as [Ht Hr].
    destruct t; simpl in Ht; try discriminate;
      simpl; apply IH; exact Hr.
Qed.

Lemma no_rewrite_no_chain : forall ts,
  existsb is_rewrite_kind ts = false -> any_structural_chain ts = 0.
Proof.
  induction ts as [|t ts IH]; simpl; intro H.
  - reflexivity.
  - destruct t; simpl in H; try discriminate;
    apply IH; exact H.
Qed.

Lemma chain_pos_implies_rewrite_exists : forall ts,
  Nat.ltb 1 (any_structural_chain ts) = true ->
  existsb is_rewrite_kind ts = true.
Proof.
  intros ts H. destruct (existsb is_rewrite_kind ts) eqn:E; [|exfalso].
  - reflexivity.
  - rewrite (no_rewrite_no_chain ts E) in H. simpl in H. discriminate H.
Qed.

Lemma all_in_last : forall (p : tac_kind -> bool) ts,
  all_in p ts = true -> ts <> [] -> p (last_kind ts) = true.
Proof.
  intros p ts. induction ts as [|t ts IH]; simpl; intros H Hne.
  - exfalso. apply Hne. reflexivity.
  - destruct ts as [|t2 ts2].
    + unfold all_in in H. simpl in H. apply andb_prop in H.
      destruct H as [Ht _]. exact Ht.
    + unfold all_in in H. simpl in H. apply andb_prop in H.
      destruct H as [_ Hr]. apply IH; [exact Hr |].
      intros Heq. discriminate Heq.
Qed.

Lemma struct_mcheck_member : forall t,
  is_struct_mcheck t = true -> is_structural_tactic t = true.
Proof.
  intros t H. destruct t; simpl in H; simpl; try reflexivity;
    exfalso; discriminate H.
Qed.

Lemma heavy_member_mcheck : forall t,
  is_heavy_tactic t = true -> is_struct_mcheck t = true.
Proof.
  intros t H. destruct t; simpl in H; simpl; try reflexivity;
    exfalso; discriminate H.
Qed.

Lemma rewrite_member_mcheck : forall t,
  is_rewrite_kind t = true -> is_struct_mcheck t = true.
Proof.
  intros t H. destruct t; simpl in H; simpl; try reflexivity;
    exfalso; discriminate H.
Qed.

Lemma existsb_weaken : forall (p q : tac_kind -> bool) ts,
  (forall t, p t = true -> q t = true) ->
  existsb p ts = true -> existsb q ts = true.
Proof.
  intros p q ts rel. revert rel.
  induction ts as [|t ts IH]; simpl; intros H Hc.
  - discriminate Hc.
  - destruct (p t) eqn:E.
    + rewrite (H t E). reflexivity.
    + apply orb_true_iff. right. apply IH; [exact H | exact Hc].
Qed.

Lemma mcheck_absent_from_struct_absent : forall ts,
  existsb is_structural_tactic ts = false -> existsb is_struct_mcheck ts = false.
Proof.
  intros ts H. destruct (existsb is_struct_mcheck ts) eqn:E; [|reflexivity].
  exfalso.
  assert (Hc : existsb is_structural_tactic ts = true).
  { apply (existsb_weaken is_struct_mcheck is_structural_tactic).
    - intros t Hm. apply (struct_mcheck_member t Hm).
    - exact E. }
  rewrite Hc in H. discriminate H.
Qed.

(* ------------------------------------------------------------------
   The corrected-table companion theorems.
   ------------------------------------------------------------------ *)

Theorem gradeT_positive_evidence : forall s,
  grade_cmt_ext s = GradeT -> positive_evidence s = true.
Proof.
  intros s H. unfold grade_cmt_ext in H.
  destruct (tactics s) as [|t ts]; try discriminate.
  destruct (all_in is_c_tactic (t :: ts)) eqn:E1; try discriminate.
  destruct (last_is_m_closer (t :: ts) && negb (existsb is_struct_mcheck (t :: ts))) eqn:E2;
    try discriminate.
  destruct (positive_evidence s) eqn:E3; [reflexivity | discriminate].
Qed.

Theorem grade_CM_U_kpi_zero : forall s,
  grade_cmt_ext s <> GradeT -> counts_as_nontrivial_t (grade_cmt_ext s) = false.
Proof.
  intros s H. destruct (grade_cmt_ext s) eqn:E; simpl; try reflexivity;
    exfalso; apply H; reflexivity.
Qed.

Theorem unclassified_kpi_zero : forall s,
  grade_cmt_ext s = GradeUnclassified -> counts_as_nontrivial_t (grade_cmt_ext s) = false.
Proof. intros s H. rewrite H. reflexivity. Qed.

Theorem kpi_iff_T : forall s,
  counts_as_nontrivial_t (grade_cmt_ext s) = true <-> grade_cmt_ext s = GradeT.
Proof.
  intros s. destruct (grade_cmt_ext s) eqn:E; simpl; split; intro Hc;
    try discriminate Hc; try reflexivity.
Qed.

Theorem unclassified_blocks_auto_T : forall s,
  has_only_trivial_apply_or_auto s = true -> grade_cmt_ext s <> GradeT.
Proof.
  intros s H.
  unfold has_only_trivial_apply_or_auto in H.
  assert (Htriv : all_in is_trivial_kind (tactics s) = true).
  { destruct (tactics s) as [|t ts]; [discriminate H|].
    apply andb_prop in H. destruct H as [H1 _]. exact H1. }
  assert (Hnar : has_apply_def_ref s = false).
  { destruct (tactics s) as [|t ts]; [discriminate H|].
    apply andb_prop in H. destruct H as [_ H2].
    apply negb_true_iff in H2. exact H2. }
  assert (Hpe : positive_evidence s = false).
  { unfold positive_evidence.
    rewrite (all_trivial_no_struct_evidence (tactics s) Htriv).
    rewrite (no_rewrite_no_chain (tactics s)
              (all_trivial_no_rewrite_exists (tactics s) Htriv)).
    rewrite Hnar.
    rewrite (all_trivial_no_contra (tactics s) Htriv).
    reflexivity. }
  unfold grade_cmt_ext. cbv zeta. destruct (tactics s) as [|t ts].
  - exfalso. discriminate H.
  - destruct (all_in is_c_tactic (t :: ts));
    [ intro Hc; discriminate Hc
    | destruct (last_is_m_closer (t :: ts) && negb (existsb is_struct_mcheck (t :: ts)));
      [ intro Hc; discriminate Hc
      | rewrite Hpe; intro Hc; discriminate Hc ] ].
Qed.

(* the corrected grader agrees with the ported prototype on the C and M
   faces; on the T face the corrected grader is narrower by design: the
   prototype fires T on a bare contradiction while the corrected clause
   5 additionally demands a prior nontrivial assert (see
   bare_contradiction_without_assert_is_unclassified) *)

Theorem grade_cmt_ext_agrees_C : forall s,
  grade_cmt s = GradeC -> grade_cmt_ext s = GradeC.
Proof.
  intros s H. unfold grade_cmt in H. unfold grade_cmt_ext.
  destruct (tactics s) as [|t ts]; try discriminate.
  destruct (all_in is_c_tactic (t :: ts)) eqn:E1.
  - reflexivity.
  - exfalso.
    destruct (all_in is_m_tactic (t :: ts));
      destruct (existsb is_structural_tactic (t :: ts));
      destruct (existsb (fun t0 => match t0 with TKInduction | TKDestruct | TKContradiction => true | _ => false end) (t :: ts));
      destruct (Nat.ltb 1 (any_structural_chain (t :: ts)));
      discriminate H.
Qed.

Theorem grade_cmt_ext_agrees_M : forall s,
  grade_cmt s = GradeM -> grade_cmt_ext s = GradeM.
Proof.
  intros s H. unfold grade_cmt in H. unfold grade_cmt_ext.
  destruct (tactics s) as [|t ts]; try discriminate.
  destruct (all_in is_c_tactic (t :: ts)) eqn:E1; try discriminate.
  destruct (all_in is_m_tactic (t :: ts)) eqn:E2.
  - destruct (existsb is_structural_tactic (t :: ts)) eqn:E3.
    + exfalso.
      apply existsb_exists in E3. destruct E3 as [x [Hin Hx]].
      assert (Hm : is_m_tactic x = true).
      { unfold all_in in E2.
        exact (proj1 (forallb_forall is_m_tactic (t :: ts)) E2 x Hin). }
      destruct x; simpl in Hm; simpl in Hx; discriminate.
    + assert (Hlast : last_is_m_closer (t :: ts) = true).
      { unfold last_is_m_closer. cbv beta iota zeta.
        apply (all_in_last is_m_tactic (t :: ts) E2). discriminate. }
      assert (Hmc : existsb is_struct_mcheck (t :: ts) = false)
        by (apply mcheck_absent_from_struct_absent; exact E3).
      cbv beta iota zeta. rewrite Hlast. rewrite Hmc. reflexivity.
  - exfalso.
    destruct (existsb (fun t0 => match t0 with TKInduction | TKDestruct | TKContradiction => true | _ => false end) (t :: ts));
      destruct (Nat.ltb 1 (any_structural_chain (t :: ts)));
      discriminate H.
Qed.

Theorem bare_contradiction_without_assert_is_unclassified : forall s,
  tactics s = [TKContradiction] -> has_apply_def_ref s = false ->
  prior_nontrivial_assert s = false ->
  grade_cmt_ext s = GradeUnclassified.
Proof.
  intros s H Hb1 Hpa. unfold grade_cmt_ext. cbv zeta. rewrite H.
  cbv beta iota zeta.
  destruct (all_in is_c_tactic [TKContradiction]) eqn:E1;
    try discriminate.
  destruct (last_is_m_closer [TKContradiction] && negb (existsb is_struct_mcheck [TKContradiction])) eqn:E2;
    try discriminate.
  unfold positive_evidence. rewrite H. rewrite Hb1. rewrite Hpa.
  cbv beta iota zeta. reflexivity.
Qed.

(* ------------------------------------------------------------------
   G5 ruling theorems.
   ------------------------------------------------------------------ *)

Theorem g5_default_off : strict_g5_default = false.
Proof. reflexivity. Qed.

Theorem g5_t_grade_zero_consumption_is_masquerade : forall s,
  grade_cmt_ext s = GradeT -> def_consumptions s = 0 ->
  g5_verdict_of s strict_g5_default = G5ToyTMasquerade.
Proof.
  intros s Hg Hc. unfold g5_verdict_of, strict_g5_default.
  rewrite Hc. simpl. rewrite Hg. reflexivity.
Qed.

Theorem g5_t_masquerade_is_hard_red : forall s,
  grade_cmt_ext s = GradeT -> def_consumptions s = 0 ->
  g5_hard_red (g5_verdict_of s strict_g5_default) = true.
Proof.
  intros s Hg Hc.
  rewrite (g5_t_grade_zero_consumption_is_masquerade s Hg Hc). reflexivity.
Qed.

Theorem g5_cm_zero_consumption_certificate_only : forall s,
  (grade_cmt_ext s = GradeC \/ grade_cmt_ext s = GradeM) ->
  def_consumptions s = 0 ->
  g5_verdict_of s strict_g5_default = G5CertificateOnly.
Proof.
  intros s [Hg|Hg] Hc; unfold g5_verdict_of, strict_g5_default;
    rewrite Hc; simpl; rewrite Hg; reflexivity.
Qed.

Theorem g5_cm_zero_consumption_not_hard_red : forall s,
  (grade_cmt_ext s = GradeC \/ grade_cmt_ext s = GradeM) ->
  def_consumptions s = 0 ->
  g5_hard_red (g5_verdict_of s strict_g5_default) = false.
Proof.
  intros s Hg Hc.
  rewrite (g5_cm_zero_consumption_certificate_only s Hg Hc). reflexivity.
Qed.

Theorem g5_strict_zero_consumption_red : forall s,
  def_consumptions s = 0 -> g5_hard_red (g5_verdict_of s true) = true.
Proof.
  intros s Hc. unfold g5_verdict_of. rewrite Hc. reflexivity.
Qed.

(* ------------------------------------------------------------------
   G6 and corrected G7 theorems.
   ------------------------------------------------------------------ *)

Theorem g6_self_reference_red : forall s,
  self_references s = true -> g6_verdict s = GateRed.
Proof. intros s H. unfold g6_verdict. rewrite H. reflexivity. Qed.

Theorem g7_ext_missing_red : forall s, g7_gate_ext None s = GateRed.
Proof. reflexivity. Qed.

Theorem g7_ext_c_annotated_t_red : forall s,
  grade_cmt_ext s = GradeC -> g7_gate_ext (Some GradeT) s = GateRed.
Proof. intros s H. unfold g7_gate_ext. rewrite H. reflexivity. Qed.

Theorem g7_ext_unclassified_annotated_t_red : forall s,
  grade_cmt_ext s = GradeUnclassified -> g7_gate_ext (Some GradeT) s = GateRed.
Proof. intros s H. unfold g7_gate_ext. rewrite H. reflexivity. Qed.

(* ------------------------------------------------------------------
   Assumption-closure receipts for every named theorem.
   ------------------------------------------------------------------ *)

Print Assumptions grade_CM_never_counts_as_T.
Print Assumptions gradeT_requires_structural_evidence.
Print Assumptions self_reference_always_red.
Print Assumptions c_grade_cannot_be_annotated_T.
Print Assumptions gradeT_positive_evidence.
Print Assumptions grade_CM_U_kpi_zero.
Print Assumptions unclassified_kpi_zero.
Print Assumptions kpi_iff_T.
Print Assumptions unclassified_blocks_auto_T.
Print Assumptions grade_cmt_ext_agrees_C.
Print Assumptions grade_cmt_ext_agrees_M.
Print Assumptions bare_contradiction_without_assert_is_unclassified.
Print Assumptions g5_default_off.
Print Assumptions g5_t_grade_zero_consumption_is_masquerade.
Print Assumptions g5_t_masquerade_is_hard_red.
Print Assumptions g5_cm_zero_consumption_certificate_only.
Print Assumptions g5_cm_zero_consumption_not_hard_red.
Print Assumptions g5_strict_zero_consumption_red.
Print Assumptions g6_self_reference_red.
Print Assumptions g7_ext_missing_red.
Print Assumptions g7_ext_c_annotated_t_red.
Print Assumptions g7_ext_unclassified_annotated_t_red.
