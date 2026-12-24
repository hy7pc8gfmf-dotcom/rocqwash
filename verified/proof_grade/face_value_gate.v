(* ==================================================================
   Face audit and value gate: the 800-character statement window, the
   down-to-Prop bridge three-condition test, the extraction value gate
   and the four-evidence ladder (wave RW-UPG8, seat impl8-grade).
   Mission.        The face and value decisions beside the grading
                   model: the Set-comparator statement window verdict,
                   the legal iff three-condition shape of the
                   down-to-Prop bridge, the extraction value gate under
                   the D-3 refinement (a name mentioned only in a type
                   declaration is not a witness value), and the ladder
                   whose every reached stage implies all lower stage
                   flags.  Zero IO, zero wall clock, zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool List Arith, plus the
                   sibling module proof_grade_model (shared
                   gate_verdict type).
   References.     Wave design document part 5; empirical matrix D-3;
                   the common data document section 2 ladder.
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context (file
                   tail).  Prototype theorems ported verbatim; the
                   other definitions extend, never rewrite.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/proof_grade "";
                   compiled after proof_grade_model.v; the bare PATH
                   name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool List Arith.
Require Import proof_grade_model.

(* ------------------------------------------------------------------
   Ported core, verbatim from the kernel-verified prototype
   (models/proof_grade_core.v): the extraction record, the value gate,
   and their two named theorems.
   ------------------------------------------------------------------ *)

(* value_gate: magic 0/0 is only the entry ticket, never engineering value *)
Record extraction_sig : Set := mkExt {
  ml_bytes : nat;
  has_witness_symbol : bool;
  obj_magic_count : nat
}.

Definition value_gate (e : extraction_sig) : gate_verdict :=
  if ml_bytes e <=? 399 then GateRed
  else if negb (has_witness_symbol e) then GateRed
  else if obj_magic_count e =? 0 then GateGreen
  else GateRed.

Theorem ml_vacuous_even_with_magic_zero : forall e,
  obj_magic_count e = 0 -> ml_bytes e <=? 399 = true -> value_gate e = GateRed.
Proof. intros e Hm Hb. unfold value_gate. rewrite Hb. reflexivity. Qed.

Theorem missing_witness_symbol_is_red : forall e,
  has_witness_symbol e = false -> value_gate e = GateRed.
Proof. intros e Hw. unfold value_gate. destruct (ml_bytes e <=? 399); [reflexivity | rewrite Hw; simpl; reflexivity]. Qed.

(* ------------------------------------------------------------------
   The D-3 refinement: a witness candidate that appears only inside a
   type declaration is not a witness value; only a value binding (a
   let in the extracted module) counts.
   ------------------------------------------------------------------ *)

Record witness_sig : Set := mkWit {
  type_only_mention : bool;
  let_binding : bool
}.

Definition ml_has_let_binding (w : witness_sig) : bool := let_binding w.

Theorem type_only_name_not_witness_value : forall (e : extraction_sig) (w : witness_sig),
  ml_has_let_binding w = false ->
  value_gate (mkExt (ml_bytes e) (ml_has_let_binding w) (obj_magic_count e)) = GateRed.
Proof.
  intros e w H. rewrite H. apply missing_witness_symbol_is_red. reflexivity.
Qed.

(* ------------------------------------------------------------------
   The value gate with the split magic faces: Obj.magic must be zero in
   both the .ml and the .mli extraction products.
   ------------------------------------------------------------------ *)

Record extraction_sig_ext : Set := mkExt2 {
  vl_bytes : nat;
  vl_witness : bool;
  obj_magic_ml : nat;
  obj_magic_mli : nat
}.

Definition value_gate_ext (e : extraction_sig_ext) : gate_verdict :=
  if vl_bytes e <=? 399 then GateRed
  else if negb (vl_witness e) then GateRed
  else if obj_magic_ml e =? 0 then
         (if obj_magic_mli e =? 0 then GateGreen else GateRed)
       else GateRed.

Theorem value_gate_ext_green_all_four : forall e,
  (vl_bytes e <=? 399) = false -> vl_witness e = true ->
  obj_magic_ml e = 0 -> obj_magic_mli e = 0 ->
  value_gate_ext e = GateGreen.
Proof.
  intros e Hb Hw Hm1 Hm2. unfold value_gate_ext.
  rewrite Hb. rewrite Hw. rewrite Hm1. rewrite Hm2. reflexivity.
Qed.

Theorem value_gate_ext_bytes_under_red : forall e,
  (vl_bytes e <=? 399) = true -> value_gate_ext e = GateRed.
Proof. intros e Hb. unfold value_gate_ext. rewrite Hb. reflexivity. Qed.

Theorem value_gate_ext_missing_witness_red : forall e,
  vl_witness e = false -> value_gate_ext e = GateRed.
Proof.
  intros e Hw. unfold value_gate_ext.
  destruct (vl_bytes e <=? 399); [reflexivity | rewrite Hw; reflexivity].
Qed.

Theorem value_gate_ext_ml_magic_red : forall e,
  obj_magic_ml e <> 0 -> value_gate_ext e = GateRed.
Proof.
  intros e H. unfold value_gate_ext.
  destruct (vl_bytes e <=? 399); [reflexivity |].
  destruct (vl_witness e); [ | reflexivity].
  destruct (obj_magic_ml e =? 0) eqn:E.
  - exfalso. apply H. apply Nat.eqb_eq. exact E.
  - reflexivity.
Qed.

Theorem value_gate_ext_mli_magic_red : forall e,
  obj_magic_mli e <> 0 -> value_gate_ext e = GateRed.
Proof.
  intros e H. unfold value_gate_ext.
  destruct (vl_bytes e <=? 399); [reflexivity |].
  destruct (vl_witness e); [ | reflexivity].
  destruct (obj_magic_ml e =? 0); [ | reflexivity].
  destruct (obj_magic_mli e =? 0) eqn:E.
  - exfalso. apply H. apply Nat.eqb_eq. exact E.
  - reflexivity.
Qed.

(* ------------------------------------------------------------------
   The 800-character statement window face audit.  The Python side
   extracts the window text and the comparator vocabulary; the model
   consumes the five boolean observations: a bare (non-suffixed) Qle or
   Qlt in the window, whether the down-to-Prop bridge is used, and the
   three bridge-legality conditions.
   ------------------------------------------------------------------ *)

Definition andb3 (a b c : bool) : bool := a && b && c.

Lemma andb3_true_inv : forall a b c : bool,
  a && b && c = true -> a = true /\ b = true /\ c = true.
Proof.
  intros a b c H. destruct a; destruct b; destruct c;
    cbv beta iota zeta in H; repeat split; try reflexivity;
    discriminate H.
Qed.

Lemma andb3_true_intro : forall a b c : bool,
  a = true -> b = true -> c = true -> a && b && c = true.
Proof.
  intros a b c Ha Hb Hc. rewrite Ha, Hb, Hc. reflexivity.
Qed.

Definition prop_bridge_legal
  (set_carried_stmt set_witness_computed product_has_witness : bool) : bool :=
  andb3 set_carried_stmt set_witness_computed product_has_witness.

Theorem prop_bridge_legal_iff_three : forall a b c : bool,
  prop_bridge_legal a b c = true <-> a = true /\ b = true /\ c = true.
Proof.
  intros a b c. unfold prop_bridge_legal, andb3. cbv beta zeta. split.
  - intro H. apply andb3_true_inv. exact H.
  - intros [H1 [H2 H3]]. apply andb3_true_intro; assumption.
Qed.

Definition face_audit_verdict
  (bare_qle bridge_used set_carried set_witness product_witness : bool) : gate_verdict :=
  if bare_qle then GateRed
  else if bridge_used then
         (if prop_bridge_legal set_carried set_witness product_witness
          then GateGreen else GateRed)
       else GateGreen.

Theorem bare_qle_window_is_red : forall bridge_used sc sw pw,
  face_audit_verdict true bridge_used sc sw pw = GateRed.
Proof.
  intros bridge_used sc sw pw. unfold face_audit_verdict.
  destruct bridge_used; destruct sc; destruct sw; destruct pw; reflexivity.
Qed.

Theorem illegal_bridge_is_red : forall bare_qle sc sw pw,
  prop_bridge_legal sc sw pw = false ->
  face_audit_verdict bare_qle true sc sw pw = GateRed.
Proof.
  intros bare_qle sc sw pw Hlegal. unfold face_audit_verdict.
  destruct bare_qle; [reflexivity |].
  rewrite Hlegal. reflexivity.
Qed.

Theorem legal_bridge_is_green : forall sc sw pw,
  prop_bridge_legal sc sw pw = true ->
  face_audit_verdict false true sc sw pw = GateGreen.
Proof.
  intros sc sw pw Hlegal. unfold face_audit_verdict.
  rewrite Hlegal. reflexivity.
Qed.

(* ------------------------------------------------------------------
   The four-evidence ladder: 4a extractable, 4b executable, 4c usable,
   4d performant, 4e meets expectation.  A reached stage implies every
   lower stage flag.
   ------------------------------------------------------------------ *)

Inductive ladder_stage : Set :=
| L4aExtractable | L4bExecutable | L4cUsable | L4dPerformant | L4eMeetsExpectation.

Record ladder_evidence : Set := mkLadder {
  l4a_ok : bool;
  l4b_ok : bool;
  l4c_ok : bool;
  l4d_ok : bool;
  l4e_ok : bool
}.

Definition stage_nat (st : ladder_stage) : nat :=
  match st with
  | L4aExtractable => 0 | L4bExecutable => 1 | L4cUsable => 2
  | L4dPerformant => 3 | L4eMeetsExpectation => 4
  end.

Definition stage_ge (a b : ladder_stage) : bool :=
  Nat.leb (stage_nat b) (stage_nat a).

Definition highest_stage (e : ladder_evidence) : ladder_stage :=
  if l4a_ok e && l4b_ok e && l4c_ok e && l4d_ok e && l4e_ok e
  then L4eMeetsExpectation
  else if l4a_ok e && l4b_ok e && l4c_ok e && l4d_ok e
  then L4dPerformant
  else if l4a_ok e && l4b_ok e && l4c_ok e
  then L4cUsable
  else if l4a_ok e && l4b_ok e
  then L4bExecutable
  else L4aExtractable.

Theorem stage_reach_4b_implies_4a : forall e,
  stage_ge (highest_stage e) L4bExecutable = true -> l4a_ok e = true.
Proof.
  intros e H. unfold highest_stage, stage_ge in H.
  destruct (l4a_ok e) eqn:A; destruct (l4b_ok e) eqn:B;
    destruct (l4c_ok e) eqn:Cc; destruct (l4d_ok e) eqn:D;
    destruct (l4e_ok e) eqn:Ec; cbn in H; try discriminate; reflexivity.
Qed.

Theorem stage_reach_4c_implies_4b : forall e,
  stage_ge (highest_stage e) L4cUsable = true -> l4b_ok e = true.
Proof.
  intros e H. unfold highest_stage, stage_ge in H.
  destruct (l4a_ok e) eqn:A; destruct (l4b_ok e) eqn:B;
    destruct (l4c_ok e) eqn:Cc; destruct (l4d_ok e) eqn:D;
    destruct (l4e_ok e) eqn:Ec; cbn in H; try discriminate; reflexivity.
Qed.

Theorem stage_reach_4d_implies_4c : forall e,
  stage_ge (highest_stage e) L4dPerformant = true -> l4c_ok e = true.
Proof.
  intros e H. unfold highest_stage, stage_ge in H.
  destruct (l4a_ok e) eqn:A; destruct (l4b_ok e) eqn:B;
    destruct (l4c_ok e) eqn:Cc; destruct (l4d_ok e) eqn:D;
    destruct (l4e_ok e) eqn:Ec; cbn in H; try discriminate; reflexivity.
Qed.

Theorem stage_reach_4e_implies_4d : forall e,
  stage_ge (highest_stage e) L4eMeetsExpectation = true -> l4d_ok e = true.
Proof.
  intros e H. unfold highest_stage, stage_ge in H.
  destruct (l4a_ok e) eqn:A; destruct (l4b_ok e) eqn:B;
    destruct (l4c_ok e) eqn:Cc; destruct (l4d_ok e) eqn:D;
    destruct (l4e_ok e) eqn:Ec; cbn in H; try discriminate; reflexivity.
Qed.

Theorem stage_ge_transitive : forall a b c : ladder_stage,
  stage_ge a b = true -> stage_ge b c = true -> stage_ge a c = true.
Proof.
  intros a b c H1 H2. unfold stage_ge in *.
  apply Nat.leb_le in H1. apply Nat.leb_le in H2.
  apply Nat.leb_le. apply Nat.le_trans with (m := stage_nat b); assumption.
Qed.

(* ------------------------------------------------------------------
   Packing for the differential bridge.
   row_of_value  = four observation bits + 16 * verdict (range 0..31).
   row_of_ladder = five flag bits + 32 * stage (range 0..127).
   row_of_face   = five observation bits + 32 * verdict (range 0..63).
   ------------------------------------------------------------------ *)

Definition verdict_nat (v : gate_verdict) : nat :=
  match v with GateGreen => 0 | GateRed => 1 end.

Definition row_of_value (e : extraction_sig_ext) : nat :=
  (if vl_bytes e <=? 399 then 1 else 0)
  + 2 * (if vl_witness e then 0 else 1)
  + 4 * (if obj_magic_ml e =? 0 then 0 else 1)
  + 8 * (if obj_magic_mli e =? 0 then 0 else 1)
  + 16 * verdict_nat (value_gate_ext e).

Definition row_of_ladder (e : ladder_evidence) : nat :=
  (if l4a_ok e then 1 else 0) + 2 * (if l4b_ok e then 1 else 0)
  + 4 * (if l4c_ok e then 1 else 0) + 8 * (if l4d_ok e then 1 else 0)
  + 16 * (if l4e_ok e then 1 else 0)
  + 32 * stage_nat (highest_stage e).

Definition row_of_face (bare bridge sc sw pw : bool) : nat :=
  (if bare then 1 else 0) + 2 * (if bridge then 1 else 0)
  + 4 * (if sc then 1 else 0) + 8 * (if sw then 1 else 0)
  + 16 * (if pw then 1 else 0)
  + 32 * verdict_nat (face_audit_verdict bare bridge sc sw pw).

(* ------------------------------------------------------------------
   Assumption-closure receipts for every named theorem.
   ------------------------------------------------------------------ *)

Print Assumptions ml_vacuous_even_with_magic_zero.
Print Assumptions missing_witness_symbol_is_red.
Print Assumptions type_only_name_not_witness_value.
Print Assumptions andb3_true_inv.
Print Assumptions andb3_true_intro.
Print Assumptions value_gate_ext_green_all_four.
Print Assumptions value_gate_ext_bytes_under_red.
Print Assumptions value_gate_ext_missing_witness_red.
Print Assumptions value_gate_ext_ml_magic_red.
Print Assumptions value_gate_ext_mli_magic_red.
Print Assumptions prop_bridge_legal_iff_three.
Print Assumptions bare_qle_window_is_red.
Print Assumptions illegal_bridge_is_red.
Print Assumptions legal_bridge_is_green.
Print Assumptions stage_reach_4b_implies_4a.
Print Assumptions stage_reach_4c_implies_4b.
Print Assumptions stage_reach_4d_implies_4c.
Print Assumptions stage_reach_4e_implies_4d.
Print Assumptions stage_ge_transitive.
