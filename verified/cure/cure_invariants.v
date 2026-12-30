(* ==================================================================== *)
(* cure_invariants.v - the PRM three-P0 cure invariant battery over the  *)
(* post-fix semantics of prm_pack (C01), prm_ledger (C22) and            *)
(* verify_prm_install (C29).                                             *)
(* Purpose.  coq-extend seat of the PRM P0 cure wave                     *)
(*   (prm-p0-cure-20261215).  The three P0 defects were cured in the     *)
(*   repo working tree by sibling seats; this leaf transcribes each      *)
(*   POST-fix gate into a constructive Set-carried Rocq model and proves *)
(*   the invariant the cure restores, plus in-model frozen vectors that  *)
(*   reproduce the pre-fix disease as a negative control.  Headline      *)
(*   faces:                                                              *)
(*   - C01 strict-key completeness: every falsy/wrong-type required      *)
(*     spec key is rejected (gate false); every type-correct non-empty   *)
(*     value passes (gate true) - the falsy-scalar empty-evidence pack   *)
(*     disease is closed at every required slot and at spec level.       *)
(*   - C22 tail-newline safe append: appending a row to ANY valid        *)
(*     ledger yields a valid ledger (read rc0) with the row inventory    *)
(*     preserved exactly; the pre-fix naive append provably corrupts     *)
(*     every non-newline-terminated valid ledger (fused row unparseable).*)
(*   - C29 manifest gate: with the manifest-used gate engaged, an empty  *)
(*     used table rejects (DRIFT: every face absent) and a non-empty     *)
(*     used table with matching digests verifies; the pre-fix gate       *)
(*     provably answers the false VERIFIED on the same inputs.           *)
(* Sources.  First-hand 2026-12-15 reads of the post-fix working tree    *)
(*   (rocqwash HEAD 5d7ab37, three files uncommitted per the cure wave): *)
(*   tools/prm_pack.py :244-253 (_is_empty C01 v1.5: every non-container *)
(*   scalar unusable), :256-310 (_validate_spec_top shape-check-first    *)
(*   then the v1.2 emptiness check, wording preserved; build_pack        *)
(*   consumes the gate).  tools/prm_ledger.py :286-297 (_last_byte),     *)
(*   :357-362 (C22 cure: sep = newline iff last byte not in              *)
(*   {absent, newline}; write sep + canon + newline), :252-273           *)
(*   (read_ledger: strip each line, SKIP blank lines, loud               *)
(*   CorruptLedger on any non-object line).                              *)
(*   tools/verify_prm_install.py :118-142 (manifest_used set when the    *)
(*   explicit manifest exists; an unreadable manifest fails loud with an *)
(*   empty table and the gate STILL bites; per-face loop gated by        *)
(*   "if manifest_used:" - the C29 fix; pre-fix this line tested the     *)
(*   parsed table, so an empty table silently skipped every md5 check),  *)
(*   :79 (extension match case-insensitive so .JSON parses as JSON).     *)
(*   Defect cards: docs/prm-verify16-defects-20261214.md C01 (:34, :93), *)
(*   C22 (:55, :492), C29 (:62, :807).                                   *)
(* Dependencies.  Stdlib (List Arith Bool) + ListNotations; no sibling   *)
(*   module (single-file leaf; TG5 consumption is by the cure wave's     *)
(*   receipts and downstream audit, registered as such).                 *)
(* Constructivity.  Born-clean: Set-carried definitions; every theorem   *)
(*   statement face is a decidable equality over Set-level values (no    *)
(*   Prop connectives on statement faces; Prop rides only inside         *)
(*   proofs); zero admits, zero aborts, zero parameters, zero            *)
(*   conjectures; zero Unset Checking; all proofs end in Defined         *)
(*   (transparent); every                                                *)
(*   proof-bearing constant carries a GRADE tag before its Print         *)
(*   Assumptions audit (expected Closed under the global context).       *)
(* Boundary (registered model limits - honest faces, not silent gaps):   *)
(*   1. JSON text is abstracted to the value grammar the C01 gate        *)
(*      consumes: the spec top level is a three-required-key record and  *)
(*      ordinal keys stand for field names (P1b ledger-leaf precedent).  *)
(*   2. The C22 ledger model carries bytes as nat (newline 10, carriage  *)
(*      return 13, record markers 100/101/102, model-local choices that  *)
(*      cannot collide with 10/13).  Row decode is the five-byte marker  *)
(*      shape; the live json.loads face is out of scope exactly as far   *)
(*      as the fused-row disease is captured: any line that is not one   *)
(*      canonical record is unreadable.                                  *)
(*   3. trim_cr1 strips ONE trailing CR byte: the single-CR tail is the  *)
(*      registered C22 edge (cure-c22 findings); multi-CR tails are out  *)
(*      of this model.  Other whitespace the live strip() removes       *)
(*      (spaces, tabs) is out of scope.  Blank lines are SKIP-ok per     *)
(*      read_ledger :271, and the model matches.                         *)
(*   4. C29 abstracts the digest oracle to a face-to-digest function;    *)
(*      no md5 collision-freedom axiom is admissible (constructive red   *)
(*      line), so validity is keyed on entry lookup + digest equality,   *)
(*      the exact predicate the live per-face gate applies.  The .JSON   *)
(*      path-form normalization (:79) lives upstream of the gate; the    *)
(*      model keys the invariant on the table actually USED (the fix's   *)
(*      own gate variable manifest_used), so an uppercase-.JSON manifest *)
(*      that parses empty lands in the same empty-table rejection face.  *)
(*   5. The ledger state/stats rc0 faces ride the same parse the read    *)
(*      face uses (live state_face/stats_face consume read_ledger); one  *)
(*      parse predicate stands for all three, as in the live code.       *)
(* Build.  Rocq 9.3 explicit binary                                      *)
(*   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/  *)
(*   coqc.exe (coqchk same root); the bare PATH name is banned.          *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop);  *)
(*   coqchk rc 0 = kernel green.                                         *)
(* ==================================================================== *)

From Stdlib Require Import List Arith Bool Lia.
Import ListNotations.

(* ============ 0. shared boolean vocabulary ========================== *)

Fixpoint isnilb {A} (l : list A) : bool :=
  match l with
  | [] => true
  | _ :: _ => false
  end.

Fixpoint memb (b : nat) (l : list nat) : bool :=
  match l with
  | [] => false
  | b' :: t => Nat.eqb b b' || memb b t
  end.

(* ============ 1. C01: the strict-key gate (prm_pack) ================ *)

(* Spec JSON values (boundary 1). *)
Inductive jv : Type :=
  | JNull : jv
  | JBool : bool -> jv
  | JNum : nat -> jv
  | JStr : nat -> jv
  | JArr : list jv -> jv
  | JObj : list (nat * jv) -> jv.

Inductive slot : Type := SAction | SEvidence | SEvidenceMd5.

(* The container/scalar split of post-fix _is_empty (prm_pack.py        *)
(* :244-253: only dict/list/tuple/set/frozenset are length-checked;     *)
(* every non-container scalar reads as unusable).                       *)
Definition is_container (v : jv) : bool :=
  match v with
  | JArr _ | JObj _ => true
  | _ => false
  end.

(* c01_is_empty: the post-fix _is_empty.  A container is empty iff it   *)
(* has zero entries; EVERY non-container scalar is empty (unusable).    *)
Definition c01_is_empty (v : jv) : bool :=
  match v with
  | JArr l => isnilb l
  | JObj kvs => isnilb kvs
  | _ => true
  end.

(* c01_shape_ok: the type check that now runs BEFORE the emptiness      *)
(* check (prm_pack.py:256-304): action must be a JSON object,           *)
(* evidence/evidence_md5 must be JSON arrays.                           *)
Definition c01_shape_ok (s : slot) (v : jv) : bool :=
  match s, v with
  | SAction, JObj _ => true
  | SEvidence, JArr _ => true
  | SEvidenceMd5, JArr _ => true
  | _, _ => false
  end.

(* c01_gate: shape-check-first, then the v1.2 emptiness check; the      *)
(* required key is accepted iff the value is type-correct AND non-empty.*)
Definition c01_gate (s : slot) (v : jv) : bool :=
  c01_shape_ok s v && negb (c01_is_empty v).

Theorem c01_gate_exact :
  forall (s : slot) (v : jv),
    c01_gate s v = c01_shape_ok s v && negb (c01_is_empty v).
Proof. reflexivity. Defined.
(* GRADE: C - definitional closure (irreducible class: the gate IS this *)
(* conjunction by definition; stating it pins the exactness face of the *)
(* completeness claim: nothing but type-correct-and-non-empty passes).  *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_gate_exact.

(* The falsy-key-rejection face: any scalar value in a required slot    *)
(* rejects - the card C01 class (false/0/""/None and, post-fix, every   *)
(* other scalar: only a type-correct container may pass).               *)
Theorem c01_gate_scalar_false :
  forall (s : slot) (v : jv),
    is_container v = false -> c01_gate s v = false.
Proof.
  intros s v Hc. unfold c01_gate.
  destruct s as [| |]; destruct v as [| b | n | t | l | kvs];
    try reflexivity; try discriminate Hc.
Defined.
(* GRADE: T - full 3x6 slot/value case analysis over the value grammar; *)
(* every scalar case reduces the shape check to false and the gate with *)
(* it, every container case dies on the hypothesis (a container is      *)
(* never a scalar); the four falsy scalars of card C01 head this class. *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_gate_scalar_false.

(* The type-correct-passes face: right-shape AND non-empty opens the    *)
(* gate, mirroring the shape-first-then-empty order of the cure.        *)
Theorem c01_gate_typed_true :
  forall (s : slot) (v : jv),
    c01_shape_ok s v = true ->
    c01_is_empty v = false ->
    c01_gate s v = true.
Proof.
  intros s v Hs He. unfold c01_gate. rewrite Hs, He. reflexivity.
Defined.
(* GRADE: T - the two post-fix checks compose into the open gate in the *)
(* same order the cure put into _validate_spec_top.                     *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_gate_typed_true.

Theorem c01_shape_container :
  forall (s : slot) (v : jv),
    c01_shape_ok s v = true -> is_container v = true.
Proof.
  intros s v Hs. destruct s as [| |]; destruct v as [| b | n | t | l | kvs];
    try discriminate Hs; reflexivity.
Defined.
(* GRADE: C - discriminant table forward (slot/value case analysis      *)
(* extracting container-hood from the shape check).                     *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_shape_container.

(* Spec level: the live spec carries exactly three required top-level   *)
(* keys (REQUIRED_SPEC_TOP_KEYS order: action, evidence, evidence_md5). *)
Record spec3 : Type :=
  { sp_action : jv; sp_evidence : jv; sp_evidence_md5 : jv }.

Definition sp_val (sp : spec3) (s : slot) : jv :=
  match s with
  | SAction => sp_action sp
  | SEvidence => sp_evidence sp
  | SEvidenceMd5 => sp_evidence_md5 sp
  end.

Definition required_slots : list slot := [SAction; SEvidence; SEvidenceMd5].

Fixpoint gates_all (sp : spec3) (sl : list slot) : bool :=
  match sl with
  | [] => true
  | s :: t => c01_gate s (sp_val sp s) && gates_all sp t
  end.

Definition spec3_gated (sp : spec3) : bool := gates_all sp required_slots.

(* A falsy scalar in ANY required slot rejects the whole spec: the      *)
(* card C01 disease (pack generated at rc0 with zero evidence) is       *)
(* closed at spec level, per slot and per value shape.                  *)
Theorem c01_spec_falsy_rejected :
  forall (sp : spec3) (s : slot),
    is_container (sp_val sp s) = false -> spec3_gated sp = false.
Proof.
  intros sp s Hc. unfold spec3_gated, required_slots.
  destruct s as [| |].
  - cbn [gates_all sp_val] in *.
    rewrite (c01_gate_scalar_false SAction (sp_action sp) Hc).
    apply andb_false_l.
  - cbn [gates_all sp_val] in *.
    rewrite (c01_gate_scalar_false SEvidence (sp_evidence sp) Hc).
    rewrite andb_false_l. apply andb_false_r.
  - cbn [gates_all sp_val] in *.
    rewrite (c01_gate_scalar_false SEvidenceMd5 (sp_evidence_md5 sp) Hc).
    rewrite andb_false_r. apply andb_false_r.
Defined.
(* GRADE: T - structural derivation through the three-slot fold: the    *)
(* falsy scalar kills its own conjunct and the conjunction algebra      *)
(* propagates the rejection through the whole required-key fold.        *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_spec_falsy_rejected.

(* Completeness at spec level: a fully-gated spec has EVERY required    *)
(* key type-correct AND non-empty; the pair equality carries both       *)
(* faces in one Set-level statement.                                    *)
Theorem c01_spec_action_complete :
  forall sp : spec3,
    spec3_gated sp = true ->
    (is_container (sp_action sp), c01_is_empty (sp_action sp)) = (true, false).
Proof.
  intros sp H. unfold spec3_gated, required_slots in H.
  cbn [gates_all sp_val] in H.
  apply andb_true_iff in H. destruct H as [Hact _].
  apply andb_true_iff in Hact. destruct Hact as [Hshape Hempty].
  rewrite (c01_shape_container SAction _ Hshape).
  apply negb_true_iff in Hempty. rewrite Hempty. reflexivity.
Defined.
(* GRADE: T - conjunct extraction over the concrete three-slot fold     *)
(* plus the shape/emptiness inversion; the strict-key completeness face *)
(* for the action slot.                                                 *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_spec_action_complete.

Theorem c01_spec_evidence_complete :
  forall sp : spec3,
    spec3_gated sp = true ->
    (is_container (sp_evidence sp), c01_is_empty (sp_evidence sp)) =
    (true, false).
Proof.
  intros sp H. unfold spec3_gated, required_slots in H.
  cbn [gates_all sp_val] in H.
  apply andb_true_iff in H. destruct H as [_ Hrest].
  apply andb_true_iff in Hrest. destruct Hrest as [Hev _].
  apply andb_true_iff in Hev. destruct Hev as [Hshape Hempty].
  rewrite (c01_shape_container SEvidence _ Hshape).
  apply negb_true_iff in Hempty. rewrite Hempty. reflexivity.
Defined.
(* GRADE: T - same derivation shape for the evidence slot (the exact    *)
(* card v1-D1 slot: "evidence": false packed at rc0 pre-fix).           *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_spec_evidence_complete.

Theorem c01_spec_evidence_md5_complete :
  forall sp : spec3,
    spec3_gated sp = true ->
    (is_container (sp_evidence_md5 sp), c01_is_empty (sp_evidence_md5 sp)) =
    (true, false).
Proof.
  intros sp H. unfold spec3_gated, required_slots in H.
  cbn [gates_all sp_val] in H.
  apply andb_true_iff in H. destruct H as [_ Hrest].
  apply andb_true_iff in Hrest. destruct Hrest as [_ Hmd].
  apply andb_true_iff in Hmd. destruct Hmd as [Hgate _].
  apply andb_true_iff in Hgate. destruct Hgate as [Hshape Hempty].
  rewrite (c01_shape_container SEvidenceMd5 _ Hshape).
  apply negb_true_iff in Hempty. rewrite Hempty. reflexivity.
Defined.
(* GRADE: T - same derivation shape for the evidence_md5 slot (the      *)
(* required-pin slot of card C01).                                      *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_spec_evidence_md5_complete.

(* Frozen vectors (card v1/v2): the falsy grid - three slots x the four *)
(* falsy scalars false/0/""/None - all reject, and a fully typed spec   *)
(* passes.  vm_compute certificates.                                    *)
Definition falsy_grid : list (slot * jv) :=
  map (fun s => (s, JBool false)) required_slots ++
  map (fun s => (s, JNum 0)) required_slots ++
  map (fun s => (s, JStr 0)) required_slots ++
  map (fun s => (s, JNull)) required_slots.

Theorem c01_vec_falsy_grid :
  map (fun p => c01_gate (fst p) (snd p)) falsy_grid = repeat false 12.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (vm_compute anchor over the     *)
(* 12-entry falsy grid: every card C01 falsy vector rejects).           *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_vec_falsy_grid.

Definition v_typed_spec : spec3 :=
  {| sp_action := JObj [(1, JNum 1)];
     sp_evidence := JArr [JStr 1001; JStr 1002];
     sp_evidence_md5 := JArr [JStr 2001] |}.

Theorem c01_vec_typed_spec : spec3_gated v_typed_spec = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (the type-correct acceptance    *)
(* vector: object + two arrays; the same shape packed at rc0 pre-fix    *)
(* and post-fix alike - the cure adds rejections, never a false one).   *)
(* Expected: Closed under the global context. *)
Print Assumptions c01_vec_typed_spec.

(* ============ 2. C22: tail-newline safe append (prm_ledger) ========== *)

(* Bytes as nat (boundary 2): newline 10, CR 13, record markers 100 /   *)
(* 101 / 102 - model-local choices that cannot collide with 10 or 13.   *)
Definition bNL : nat := 10.
Definition bCR : nat := 13.

Record lrow : Type := { rid : nat; rverdict : nat }.

(* Field bytes ride the offset encoding 200 + 2*n (every value >= 200), *)
(* the model face of the live id/carrier sanitization: a row can never  *)
(* inject a control byte (10/13) or a marker (100/101/102).             *)
Definition canon (r : lrow) : list nat :=
  [100; 200 + 2 * rid r; 101; 200 + 2 * rverdict r; 102].

Lemma c22_field_off : forall n, Nat.eqb bNL (200 + 2 * n) = false.
Proof.
  intros n. unfold bNL.
  apply (proj2 (Nat.eqb_neq 10 (200 + 2 * n))). lia.
Defined.

(* Row decode: exactly one canonical record per line; ANY other byte    *)
(* sequence - in particular two fused records - decodes to None.        *)
Definition decode (l : list nat) : option lrow :=
  match l with
  | [b1; b2; b3; b4; b5] =>
      if Nat.eqb b1 100 && Nat.eqb b3 101 && Nat.eqb b5 102
      then Some {| rid := b2; rverdict := b4 |}
      else None
  | _ => None
  end.

(* The single-CR strip of the C22 edge (boundary 3): one trailing CR    *)
(* removed; anything else returned unchanged.                           *)
Definition trim_cr1 (l : list nat) : list nat :=
  match rev l with
  | [] => l
  | b :: rest => if Nat.eqb bCR b then rev rest else l
  end.

(* Line reader: split on newline bytes; a no-trailing-newline tail      *)
(* flushes as its own line; the empty file has zero lines.              *)
Fixpoint lines_go (fresh : bool) (cur : list nat) (l : list nat)
  : list (list nat) :=
  match l with
  | [] => if fresh then [] else [cur]
  | b :: rest =>
      if Nat.eqb bNL b
      then cur :: lines_go true [] rest
      else lines_go false (cur ++ [b]) rest
  end.

Definition lines_of (l : list nat) : list (list nat) := lines_go true [] l.

Fixpoint lastb_go (fb : option nat) (l : list nat) : option nat :=
  match l with
  | [] => fb
  | b :: rest => lastb_go (Some b) rest
  end.

Definition lastb (l : list nat) : option nat := lastb_go None l.

(* ends_nl rides the last byte through the single-pass fold. *)
Definition ends_nl (l : list nat) : bool :=
  match lastb l with
  | Some b => Nat.eqb bNL b
  | None => false
  end.

(* The C22 cure guard (prm_ledger.py:357-362): a separator newline is   *)
(* written iff the existing file's last byte is neither absent nor a    *)
(* newline - a bare CR tail fuses rows exactly like a missing newline.  *)
Definition sep_needed (f : list nat) : bool :=
  match lastb f with
  | None => false
  | Some b => negb (Nat.eqb bNL b)
  end.

(* The post-fix append (safe) and the pre-fix append (naive).           *)
Definition append_quiet (f : list nat) (r : lrow) : list nat :=
  f ++ (canon r ++ [bNL]).
Definition append_sep (f : list nat) (r : lrow) : list nat :=
  f ++ (bNL :: (canon r ++ [bNL])).
Definition safe_append (f : list nat) (r : lrow) : list nat :=
  if sep_needed f then append_sep f r else append_quiet f r.
Definition naive_append (f : list nat) (r : lrow) : list nat :=
  f ++ (canon r ++ [bNL]).

(* Per-line validity (boundary 3 + read_ledger :252-273): strip one     *)
(* trailing CR; a blank line is SKIP-ok; anything else must decode to   *)
(* exactly one record.                                                  *)
Definition line_ok (l : list nat) : bool :=
  match trim_cr1 l with
  | [] => true
  | l' =>
      match decode l' with
      | Some _ => true
      | None => false
      end
  end.

Fixpoint forallb_line (ls : list (list nat)) : bool :=
  match ls with
  | [] => true
  | l :: t => line_ok l && forallb_line t
  end.

(* read rc0 = the whole ledger parses; read rc9 = some line fails.      *)
Definition read_ok (f : list nat) : bool := forallb_line (lines_of f).

(* ---- supporting lemmas -------------------------------------------- *)

Lemma forallb_line_app :
  forall a b, forallb_line (a ++ b) = forallb_line a && forallb_line b.
Proof.
  induction a as [| l a' IH]; intros b.
  - reflexivity.
  - simpl. rewrite IH. rewrite andb_assoc. reflexivity.
Defined.
(* GRADE: C - list-homomorphism forward (the fold splits over append).  *)
(* Expected: Closed under the global context. *)
Print Assumptions forallb_line_app.

Fixpoint initl (ls : list (list nat)) : list (list nat) :=
  match ls with
  | [] => []
  | [_] => []
  | l :: t => l :: initl t
  end.

Fixpoint lastl (ls : list (list nat)) : list nat :=
  match ls with
  | [] => []
  | [l] => l
  | _ :: t => lastl t
  end.

Lemma forallb_line_lastl :
  forall ls, isnilb ls = false -> forallb_line ls = true ->
    line_ok (lastl ls) = true.
Proof.
  induction ls as [| l ls' IH]; intros Hn Hf.
  - simpl in Hn. discriminate Hn.
  - destruct ls' as [| l' ls''].
    + cbn [lastl forallb_line] in *. rewrite andb_true_r in Hf. exact Hf.
    + cbn [lastl]. cbn [forallb_line] in Hf.
      apply andb_true_iff in Hf. destruct Hf as [_ Hrest].
      apply IH.
      * reflexivity.
      * exact Hrest.
Defined.
(* GRADE: T - induction extracting the validity of the flushed last     *)
(* line from the whole-ledger fold (read_ok f = true localizes).        *)
(* Expected: Closed under the global context. *)
Print Assumptions forallb_line_lastl.

Lemma c22_snoc_nonnil :
  forall (A : Type) (l : list A) (x : A), isnilb (l ++ [x]) = false.
Proof. intros A l x. destruct l. reflexivity. simpl. reflexivity. Defined.
(* GRADE: C - definitional closure (a cons-tailed append is never nil). *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_snoc_nonnil.

Lemma c22_app_nonnil :
  forall (a b : list nat), isnilb a = false -> isnilb (a ++ b) = false.
Proof.
  intros a b Ha. destruct a as [| x a'].
  - simpl in Ha. discriminate Ha.
  - reflexivity.
Defined.
(* GRADE: C - two-branch forward (a nonempty head keeps the app         *)
(* nonempty).                                                           *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_app_nonnil.

Lemma c22_lastb_go_none :
  forall (l : list nat) (fb : option nat), lastb_go fb l = None -> l = [].
Proof.
  induction l as [| b t IH]; intros fb H.
  - reflexivity.
  - cbn [lastb_go] in H.
    assert (Ht : t = []) by (apply (IH (Some b)); exact H).
    rewrite Ht in H. cbv beta iota in H. discriminate H.
Defined.
(* GRADE: C - single-pattern fold forward (no last byte lands on nil).  *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastb_go_none.

Lemma c22_lastb_none_nil : forall f, lastb f = None -> f = [].
Proof.
  intros f H. unfold lastb in H. apply (c22_lastb_go_none f None). exact H.
Defined.
(* GRADE: C - two-branch guard forward over the last-byte fold.         *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastb_none_nil.

Lemma c22_ends_nl_from_lastb :
  forall (f : list nat) (b : nat),
    lastb f = Some b -> Nat.eqb bNL b = true -> ends_nl f = true.
Proof.
  intros f b El Eb. unfold ends_nl. rewrite El. exact Eb.
Defined.
(* GRADE: C - definitional forward of the last-byte characterization.   *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_ends_nl_from_lastb.

Lemma c22_sep_true_not_ends :
  forall f, sep_needed f = true -> ends_nl f = false.
Proof.
  intros f Hs.
  unfold ends_nl.
  unfold sep_needed in Hs.
  destruct (lastb f) as [b |] eqn:El.
  - try rewrite El in Hs.
    cbv beta iota in Hs |- *.
    apply negb_true_iff in Hs. exact Hs.
  - try rewrite El in Hs.
    cbv beta iota in Hs. discriminate Hs.
Defined.
(* GRADE: C - guard forward: a separator write implies the file does    *)
(* NOT end with a newline (the disease precondition).                   *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_sep_true_not_ends.

Lemma c22_canon_no_nl : forall r, memb bNL (canon r) = false.
Proof.
  intros [rid0 rverdict0].
  change (Nat.eqb bNL 100 || (Nat.eqb bNL (200 + 2 * rid0) ||
    (Nat.eqb bNL 101 || (Nat.eqb bNL (200 + 2 * rverdict0) ||
    (Nat.eqb bNL 102 || false)))) = false).
  rewrite (c22_field_off rid0), (c22_field_off rverdict0). reflexivity.
Defined.
(* GRADE: M - mechanical arithmetic over the offset encoding (the field *)
(* slots close by lia; the marker slots compute literally).            *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_canon_no_nl.

Lemma c22_canon_ends_false : forall r, ends_nl (canon r) = false.
Proof.
  intros r. destruct r. reflexivity.
Defined.
(* GRADE: C - computational forward (a canon never ends in a newline).  *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_canon_ends_false.

Lemma c22_canon_trim_id : forall r, trim_cr1 (canon r) = canon r.
Proof.
  intros r. destruct r. reflexivity.
Defined.
(* GRADE: C - computational forward (a canon does not end in CR).       *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_canon_trim_id.

Lemma c22_canon_line_ok : forall r, line_ok (canon r) = true.
Proof.
  intros r. unfold line_ok. rewrite c22_canon_trim_id.
  destruct r. reflexivity.
Defined.
(* GRADE: C - computational forward (a canon record is a valid line).   *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_canon_line_ok.

Lemma c22_trim_noop_canon_tail :
  forall (l : list nat) (r : lrow), trim_cr1 (l ++ canon r) = l ++ canon r.
Proof.
  intros l r. destruct r as [a v]. unfold trim_cr1.
  rewrite rev_app_distr. simpl. reflexivity.
Defined.
(* GRADE: C - computational forward (a canon-tailed line never ends in  *)
(* CR, so the CR strip never fires on the fused line).                  *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_trim_noop_canon_tail.

Lemma c22_lines_go_nonnil :
  forall x, isnilb x = false ->
    forall fr cur, isnilb (lines_go fr cur x) = false.
Proof.
  induction x as [| b x' IH]; intros Hx fr cur.
  - simpl in Hx. discriminate Hx.
  - cbn [lines_go]. destruct (Nat.eqb bNL b).
    + reflexivity.
    + destruct x' as [| b' x''].
      * reflexivity.
      * apply IH. reflexivity.
Defined.
(* GRADE: T - two-branch induction with accumulator hand-off: any       *)
(* nonempty byte tail produces a nonempty line list (the reader never   *)
(* loses the flushed line; an empty tail still flushes the current      *)
(* line).                                                               *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_nonnil.

Lemma c22_lastl_cons_nonnil :
  forall (l : list nat) (ls : list (list nat)),
    isnilb ls = false -> lastl (l :: ls) = lastl ls.
Proof.
  intros l ls Hn. destruct ls as [| l' ls'].
  - simpl in Hn. discriminate Hn.
  - reflexivity.
Defined.
(* GRADE: C - two-branch forward over the last-line fold.               *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastl_cons_nonnil.

Lemma c22_initl_cons_nonnil :
  forall (l : list nat) (ls : list (list nat)),
    isnilb ls = false -> initl (l :: ls) = l :: initl ls.
Proof.
  intros l ls Hn. destruct ls as [| l' ls'].
  - simpl in Hn. discriminate Hn.
  - reflexivity.
Defined.
(* GRADE: C - two-branch forward over the init fold.                    *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_initl_cons_nonnil.

Lemma c22_lastl_snoc :
  forall (ls : list (list nat)) (w : list nat), lastl (ls ++ [w]) = w.
Proof.
  intros ls w.
  induction ls as [| l ls' IH].
  - reflexivity.
  - cbn [app lastl]. destruct (ls' ++ [w]) as [| x xs] eqn:E.
    + assert (Hn : isnilb (ls' ++ [w]) = false) by apply c22_snoc_nonnil.
      rewrite E in Hn. simpl in Hn. discriminate Hn.
    + cbv beta iota. exact IH.
Defined.
(* GRADE: T - induction over the front list (last-of front-plus-snoc).  *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastl_snoc.

(* The no-trailing-newline tail of a file is never blank: the last line *)
(* carries at least the final byte (the ends_nl guard at work).         *)
Lemma c22_lastl_nonl_nonnil :
  forall f, isnilb f = false -> ends_nl f = false ->
    forall fr cur, isnilb (lastl (lines_go fr cur f)) = false.
Proof.
  intros f. induction f as [| b f' IH]; intros Hx Hnl fr cur.
  - simpl in Hx. discriminate Hx.
  - destruct f' as [| b' f''].
    + (* [b]: a blank last line would mean the file ends in a newline *)
      cbn [lines_go ends_nl lastb lastb_go] in *.
      destruct (Nat.eqb bNL b) eqn:Eb.
      * discriminate Hnl.
      * exact (c22_snoc_nonnil nat cur b).
    + (* b' :: f'' : recurse with the updated accumulator *)
      cbn [lines_go ends_nl lastb lastb_go] in *.
      destruct (Nat.eqb bNL b) eqn:Eb.
      * change (isnilb (lastl (cur :: lines_go true [] (b' :: f''))) = false).
        rewrite (c22_lastl_cons_nonnil cur (lines_go true [] (b' :: f''))
                   (c22_lines_go_nonnil (b' :: f'') eq_refl true [])).
        change (isnilb (lastl (lines_go true [] (b' :: f''))) = false).
        exact (IH eq_refl Hnl true []).
      * exact (IH eq_refl Hnl false (cur ++ [b])).
Defined.
(* GRADE: T - guard-threading induction with accumulator generalization *)
(* over the reader's two branches; the ends_nl hypothesis is what keeps *)
(* the flushed last line nonempty.                                      *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastl_nonl_nonnil.

Lemma c22_lastb_go_app :
  forall (a b : list nat) (fb : option nat),
    lastb_go fb (a ++ b) = lastb_go (lastb_go fb a) b.
Proof.
  induction a as [| c a' IH]; intros b fb.
  - reflexivity.
  - cbn [app lastb_go]. rewrite (IH b (Some c)). reflexivity.
Defined.
(* GRADE: T - accumulator-generalized induction over the append; the    *)
(* fold carries the freshest byte forward through the junction.         *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastb_go_app.

Lemma c22_lastb_go_nonnil :
  forall (l : list nat), isnilb l = false ->
    forall fb, lastb_go fb l = lastb_go None l.
Proof.
  intros l Hn. destruct l as [| c t].
  - simpl in Hn. discriminate Hn.
  - reflexivity.
Defined.
(* GRADE: C - the fallback byte is overwritten by any nonempty fold     *)
(* (definitional on the cons branch).                                  *)

Lemma c22_lastb_app_nonnil :
  forall (a b : list nat), isnilb b = false -> lastb (a ++ b) = lastb b.
Proof.
  intros a b Hb. unfold lastb.
  rewrite c22_lastb_go_app.
  apply (c22_lastb_go_nonnil b Hb).
Defined.
(* GRADE: T - the last byte of an append is the last byte of the        *)
(* nonempty tail (composes the fold app-law with the fallback law).     *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lastb_app_nonnil.

Lemma c22_ends_nl_app_canon :
  forall (f : list nat) (r : lrow), ends_nl (f ++ canon r) = false.
Proof.
  intros f r. unfold ends_nl.
  rewrite (c22_lastb_app_nonnil f (canon r) eq_refl).
  exact (c22_canon_ends_false r).
Defined.
(* GRADE: T - composes the append fold-law with the fallback law and    *)
(* the canon no-newline certificate; the fused-tail join never ends in  *)
(* a newline.                                                           *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_ends_nl_app_canon.

Lemma c22_app_tail_nonnil :
  forall (A : Type) (a b : list A), isnilb b = false -> isnilb (a ++ b) = false.
Proof.
  intros A a b Hb. destruct a as [| x a'].
  - exact Hb.
  - reflexivity.
Defined.
(* GRADE: C - the cons-tailed append is never nil (definitional).       *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_app_tail_nonnil.

(* The fusion-blocked heart: a decoded record cannot absorb any further *)
(* nonempty tail - a fused double record is unreadable.                 *)
Lemma c22_decode_extends_none :
  forall (w : list nat) (x : lrow) (t : list nat),
    decode w = Some x -> isnilb t = false -> decode (w ++ t) = None.
Proof.
  intros w x t Hd Ht.
  destruct w as [| b1 [| b2 [| b3 [| b4 [| b5 l6]]]]].
  - simpl in Hd. discriminate Hd.
  - simpl in Hd. discriminate Hd.
  - simpl in Hd. discriminate Hd.
  - simpl in Hd. discriminate Hd.
  - simpl in Hd. discriminate Hd.
  - destruct t as [| c t'].
    + simpl in Ht. discriminate Ht.
    + unfold decode. cbn [app].
      destruct (l6 ++ (c :: t')) as [| y ys] eqn:E6.
      * assert (Hn : isnilb (l6 ++ (c :: t')) = false)
          by (apply (c22_app_tail_nonnil nat l6 (c :: t')); reflexivity).
        rewrite E6 in Hn. simpl in Hn. discriminate Hn.
      * reflexivity.
Defined.
(* GRADE: T - six-way structural discriminant: any list that is not     *)
(* exactly a five-byte shape decodes to None, and a decoded shape plus  *)
(* ANY nonempty tail stops being a five-byte shape; the fused line of   *)
(* the C22 disease provably cannot parse.                               *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_decode_extends_none.

(* A newline-free chunk is consumed as exactly one line.                *)
Lemma c22_lines_go_single_chunk :
  forall t, memb bNL t = false -> isnilb t = false ->
    forall fr cur, lines_go fr cur t = [cur ++ t].
Proof.
  induction t as [| b t' IH]; intros Hm Hne fr cur.
  - simpl in Hne. discriminate Hne.
  - cbn [lines_go]. destruct (Nat.eqb bNL b) eqn:Eb.
    + cbn [memb] in Hm. rewrite Eb in Hm. cbn [orb] in Hm. discriminate Hm.
    + cbn [memb] in Hm. rewrite Eb in Hm. cbn [orb] in Hm.
      destruct t' as [| b' t''].
      * reflexivity.
      * rewrite (IH Hm eq_refl false (cur ++ [b])).
        rewrite <- app_assoc. reflexivity.
Defined.
(* GRADE: T - structural induction with the newline-freedom hypothesis  *)
(* threading through the fold; the base covers the flushed tail.        *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_single_chunk.

(* Appending past a newline-terminated region never merges lines.       *)
Lemma c22_lines_go_app_ends_nl :
  forall x y, ends_nl x = true ->
    forall fr cur,
      lines_go fr cur (x ++ y) =
      lines_go fr cur x ++ lines_go true [] y.
Proof.
  induction x as [| b x' IH]; intros y Hx fr cur.
  - simpl in Hx. discriminate Hx.
  - destruct x' as [| b' x''].
    + (* x = [b] *)
      change ((if Nat.eqb bNL b
               then cur :: lines_go true [] y
               else lines_go false (cur ++ [b]) y) =
              (if Nat.eqb bNL b
               then cur :: lines_go true [] []
               else lines_go false (cur ++ [b]) []) ++ lines_go true [] y).
      unfold ends_nl, lastb, lastb_go in Hx.
      destruct (Nat.eqb bNL b) eqn:Eb.
      * reflexivity.
      * discriminate Hx.
    + (* deeper: junction on the head byte *)
      change ((if Nat.eqb bNL b
               then cur :: lines_go true [] ((b' :: x'') ++ y)
               else lines_go false (cur ++ [b]) ((b' :: x'') ++ y)) =
              (if Nat.eqb bNL b
               then cur :: lines_go true [] (b' :: x'')
               else lines_go false (cur ++ [b]) (b' :: x'')) ++
              lines_go true [] y).
      change (ends_nl (b' :: x'') = true) in Hx.
      destruct (Nat.eqb bNL b) eqn:Eb.
      * rewrite (IH y Hx true []). reflexivity.
      * rewrite (IH y Hx false (cur ++ [b])). reflexivity.
Defined.
(* GRADE: T - list induction with accumulator generalization over the   *)
(* two-branch reader; the newline reset makes both sides split at the   *)
(* same junction (the trailing-newline byte-stability).                 *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_app_ends_nl.

(* One-step fold of the reader on a cons head (the unfold face used by  *)
(* the junction lemmas below).                                          *)
Lemma c22_lines_go_cons_fold :
  forall (fr : bool) (cur : list nat) (b : nat) (t : list nat),
    lines_go fr cur (b :: t) =
    (if Nat.eqb bNL b
     then cur :: lines_go true [] t
     else lines_go false (cur ++ [b]) t).
Proof.
  intros fr cur b t.
  change (lines_go fr cur (b :: t) =
          (if Nat.eqb bNL b
           then cur :: lines_go true [] t
           else lines_go false (cur ++ [b]) t)).
  reflexivity.
Defined.
(* GRADE: C - computational forward (the reader's definitional step).   *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_cons_fold.

(* Appending a newline-free chunk to a file NOT ending in a newline     *)
(* merges the chunk into the flushed last line - exactly the row        *)
(* fusion the C22 disease exploits (functional, Set-carried form).      *)
Lemma c22_lines_go_app_nonl :
  forall x t, isnilb x = false -> ends_nl x = false ->
    memb bNL t = false -> isnilb t = false ->
    forall fr cur,
      lines_go fr cur (x ++ t) =
      initl (lines_go fr cur x) ++ [lastl (lines_go fr cur x) ++ t].
Proof.
  induction x as [| b x' IH]; intros t Hx Hnl Hmt Hne fr cur.
  - simpl in Hx. discriminate Hx.
  - destruct x' as [| b' x''].
    + (* x = [b] *)
      cbn [app].
      rewrite (c22_lines_go_cons_fold fr cur b t).
      rewrite (c22_lines_go_cons_fold fr cur b []).
      unfold ends_nl, lastb, lastb_go in Hnl.
      destruct (Nat.eqb bNL b) eqn:Eb.
      * discriminate Hnl.
      * rewrite (c22_lines_go_single_chunk t Hmt Hne false (cur ++ [b])).
        reflexivity.
    + (* deeper: junction on the head byte *)
      change ((if Nat.eqb bNL b
               then cur :: lines_go true [] ((b' :: x'') ++ t)
               else lines_go false (cur ++ [b]) ((b' :: x'') ++ t)) =
              initl
                (if Nat.eqb bNL b
                 then cur :: lines_go true [] (b' :: x'')
                 else lines_go false (cur ++ [b]) (b' :: x'')) ++
              [lastl
                (if Nat.eqb bNL b
                 then cur :: lines_go true [] (b' :: x'')
                 else lines_go false (cur ++ [b]) (b' :: x'')) ++ t]).
      unfold ends_nl, lastb, lastb_go in Hnl.
      change (ends_nl (b' :: x'') = false) in Hnl.
      destruct (Nat.eqb bNL b) eqn:Eb.
      * rewrite (IH t eq_refl Hnl Hmt Hne true []).
        assert (HX : isnilb (lines_go true [] (b' :: x'')) = false)
          by (apply c22_lines_go_nonnil; reflexivity).
        rewrite (c22_lastl_cons_nonnil cur (lines_go true [] (b' :: x'')) HX).
        rewrite (c22_initl_cons_nonnil cur (lines_go true [] (b' :: x'')) HX).
        reflexivity.
      * rewrite (IH t eq_refl Hnl Hmt Hne false (cur ++ [b])).
        reflexivity.
Defined.
(* GRADE: T - list induction with accumulator generalization over the   *)
(* three-shape junction (empty tail, newline head, byte head); this is  *)
(* the model face of row fusion: the appended chunk provably lands      *)
(* inside the flushed last line.                                        *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_app_nonl.

(* Newline-terminated file + any tail: line lists concatenate.          *)
Lemma c22_lines_of_app_ends_nl :
  forall f t, ends_nl f = true ->
    lines_of (f ++ t) = lines_of f ++ lines_of t.
Proof.
  intros f t H. apply (c22_lines_go_app_ends_nl f t H true []).
Defined.
(* GRADE: C - interface forward of c22_lines_go_app_ends_nl at the      *)
(* reader's initial state.                                              *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_of_app_ends_nl.

(* Micro faces for the single-newline junction. *)
Lemma c22_ends_nl_single : forall b, ends_nl [b] = Nat.eqb bNL b.
Proof. intros b. reflexivity. Defined.
(* GRADE: C - computational forward (single-byte fold).                 *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_ends_nl_single.

Lemma c22_lines_go_empty : lines_go true [] [] = [].
Proof. reflexivity. Defined.
(* GRADE: C - computational certificate (empty fold, fresh start).      *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_empty.

Lemma c22_lines_go_single_nl_acc : forall fr cur, lines_go fr cur [bNL] = [cur].
Proof.
  intros fr cur.
  change ((if Nat.eqb bNL bNL
           then cur :: lines_go true [] []
           else lines_go false (cur ++ [bNL]) []) = [cur]).
  rewrite Nat.eqb_refl. reflexivity.
Defined.
(* GRADE: C - computational certificate (a lone newline flushes the     *)
(* current line).                                                      *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_single_nl_acc.

(* The ends_nl guard skips any number of leading bytes. *)
Lemma c22_ends_nl_cons_cons :
  forall (b b' : nat) (f'' : list nat),
    ends_nl (b :: b' :: f'') = ends_nl (b' :: f'').
Proof. intros b b' f''. reflexivity. Defined.
(* GRADE: C - computational forward (only the last byte matters).       *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_ends_nl_cons_cons.

(* Appending ONE newline to a nonempty file adds a blank line iff the   *)
(* file already ended with one; a no-trailing-newline tail just closes. *)
Lemma c22_lines_go_app_single_nl :
  forall f, isnilb f = false ->
    forall fr cur,
      lines_go fr cur (f ++ [bNL]) =
      lines_go fr cur f ++ (if ends_nl f then [[]] else []).
Proof.
  intros f Hf. destruct f as [| b f'].
  - simpl in Hf. discriminate Hf.
  - revert b Hf.
    induction f' as [| b' f'' IH]; intros b Hf fr cur.
    + (* f' = [] *)
      cbn [app].
      rewrite (c22_lines_go_cons_fold fr cur b [bNL]).
      rewrite (c22_lines_go_cons_fold fr cur b []).
      rewrite (c22_ends_nl_single b).
      destruct (Nat.eqb bNL b) eqn:Eb.
      * rewrite (c22_lines_go_single_nl_acc true []).
        rewrite (c22_lines_go_empty).
        cbn [app]. reflexivity.
      * rewrite (c22_lines_go_single_nl_acc false (cur ++ [b])).
        cbn [lines_go app]. reflexivity.
    + (* f' = b' :: f'' : the head b reduces one reader step; the tail    *)
      (* law is exactly the induction hypothesis at head b'. *)
      cbn [app].
      cbn [app] in IH.
      rewrite (c22_lines_go_cons_fold fr cur b (b' :: f'')).
      rewrite (c22_lines_go_cons_fold fr cur b (b' :: (f'' ++ [bNL]))).
      rewrite (c22_ends_nl_cons_cons b b' f'').
      destruct (Nat.eqb bNL b) eqn:Eb.
      * rewrite (IH b' eq_refl true []). rewrite app_comm_cons. reflexivity.
      * rewrite (IH b' eq_refl false (cur ++ [b])). reflexivity.
Defined.
(* GRADE: T - list induction with the head byte generalized (the IH is  *)
(* used at a different head than the induction head); carries the       *)
(* blank-line semantics of the reader (a doubled newline IS a line,    *)
(* it is SKIP-ok per the live reader, which the model mirrors).        *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_app_single_nl.

(* Appending a newline-PREFIXED tail: the junction newline closes the   *)
(* file's own last line, then the tail reads fresh (the separator       *)
(* write of the C22 cure).                                              *)
Lemma c22_lines_go_app_nl_prefix :
  forall f t fr cur,
    lines_go fr cur (f ++ (bNL :: t)) =
    lines_go fr cur (f ++ [bNL]) ++ lines_go true [] t.
Proof.
  induction f as [| b f' IH]; intros t fr cur.
  - cbn [app lines_go]. rewrite Nat.eqb_refl.
    cbn [lines_go app]. reflexivity.
  - cbn [app lines_go]. destruct (Nat.eqb bNL b) eqn:Eb.
    + rewrite (IH t true []). reflexivity.
    + rewrite (IH t false (cur ++ [b])). reflexivity.
Defined.
(* GRADE: T - list induction with accumulator generalization over the   *)
(* junction reset (the separator write of the C22 cure).                *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_lines_go_app_nl_prefix.

Lemma c22_canon_go_term :
  forall r fr cur, lines_go fr cur (canon r ++ [bNL]) = [cur ++ canon r].
Proof.
  intros r fr cur.
  unfold canon.
  rewrite (c22_lines_go_app_single_nl
             [100; 200 + 2 * rid r; 101; 200 + 2 * rverdict r; 102] eq_refl
             fr cur).
  rewrite (c22_lines_go_single_chunk
             [100; 200 + 2 * rid r; 101; 200 + 2 * rverdict r; 102]
             (c22_canon_no_nl r) eq_refl fr cur).
  reflexivity.
Defined.
(* GRADE: C - computational forward of the single-chunk law on canon.   *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_canon_go_term.

(* HEADLINE T-C22a: row inventory preservation.  Appending a record to  *)
(* ANY ledger leaves the line list as (old lines) + [the new record] -  *)
(* the byte-stable shapes AND the disease shape alike.                  *)
Theorem c22_rows_preserved :
  forall (f : list nat) (r : lrow),
    lines_of (safe_append f r) = lines_of f ++ [canon r].
Proof.
  intros f r. unfold lines_of, safe_append.
  destruct (sep_needed f) eqn:Es; cbv beta iota.
  - (* separator write: f is nonempty and not newline-terminated *)
    unfold append_sep.
    assert (Hx : isnilb f = false).
    { destruct f as [| b f']. simpl in Es. discriminate Es. reflexivity. }
    apply c22_sep_true_not_ends in Es.
    rewrite (c22_lines_go_app_nl_prefix f (canon r ++ [bNL]) true []).
    rewrite (c22_lines_go_app_single_nl f Hx true []).
    rewrite Es. cbv beta iota. rewrite app_nil_r.
    rewrite (c22_canon_go_term r true []). reflexivity.
  - (* quiet write: f empty or newline-terminated *)
    unfold append_quiet.
    destruct (lastb f) as [lb |] eqn:El.
    + (* nonempty tail byte; a quiet write implies it is a newline *)
      unfold sep_needed in Es. rewrite El in Es. cbv beta iota in Es.
      apply negb_false_iff in Es.
      assert (Ht : ends_nl f = true)
        by (apply (c22_ends_nl_from_lastb f lb El Es)).
      rewrite (c22_lines_go_app_ends_nl f (canon r ++ [bNL]) Ht true []).
      rewrite (c22_canon_go_term r true []). reflexivity.
    + (* absent last byte: the file was empty *)
      apply c22_lastb_none_nil in El. rewrite El.
      cbn [app lines_go].
      rewrite (c22_canon_go_term r true []). reflexivity.
Defined.
(* GRADE: T - the safe-append face: case derivation over the cure       *)
(* guard's two byte-stable shapes plus the separator shape, each closed *)
(* by the junction laws (single-nl / ends-nl / nl-prefix) proved above. *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_rows_preserved.

(* HEADLINE T-C22b: read rc0 after append.  A valid ledger stays valid  *)
(* under safe append - the acceptance face "append then --read rc0".    *)
Theorem c22_append_read_ok :
  forall (f : list nat) (r : lrow),
    read_ok f = true -> read_ok (safe_append f r) = true.
Proof.
  intros f r Hr. unfold read_ok.
  rewrite (c22_rows_preserved f r).
  rewrite forallb_line_app. unfold read_ok in Hr. rewrite Hr.
  cbn [forallb_line]. rewrite c22_canon_line_ok. reflexivity.
Defined.
(* GRADE: T - composes the row-inventory law with the fold homomorphism *)
(* and the canonical-line validity; the live acceptance face in model   *)
(* form.                                                                *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_append_read_ok.

Lemma c22_line_ok_none :
  forall l, isnilb l = false -> trim_cr1 l = l -> decode l = None ->
    line_ok l = false.
Proof.
  intros l Hnn Et Hd. unfold line_ok.
  destruct l as [| c t].
  - simpl in Hnn. discriminate Hnn.
  - rewrite Et. cbv beta iota. rewrite Hd. reflexivity.
Defined.
(* GRADE: C - two-branch forward tying line_ok to the decode verdict    *)
(* on a non-blank line.                                                 *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_line_ok_none.

Lemma c22_fused_unreadable :
  forall (w : list nat) (r : lrow),
    line_ok w = true -> isnilb w = false -> decode (w ++ canon r) = None.
Proof.
  intros w r Hok Hnn.
  assert (Hcn : isnilb (canon r) = false)
    by (destruct r as [rid0 rverdict0]; reflexivity).
  unfold line_ok in Hok. unfold trim_cr1 in Hok.
  destruct (rev w) as [| b0 rest0] eqn:Er.
  - (* w = [] contradicts the nonemptiness of the flushed last line *)
    cbv beta iota in Hok.
    assert (Hw0 : w = [])
      by (rewrite <- (rev_involutive w); rewrite Er; reflexivity).
    rewrite Hw0 in Hnn. simpl in Hnn. discriminate Hnn.
  - cbv beta iota in Hok.
    destruct (Nat.eqb b0 bCR) eqn:Eb.
    + (* w ends in a single CR (the registered C22 edge shape) *)
      rewrite (Nat.eqb_sym bCR b0) in Hok. rewrite Eb in Hok.
      cbv beta iota in Hok.
      assert (Hw : w = rev rest0 ++ [b0])
        by (rewrite <- (rev_involutive w); rewrite Er; reflexivity).
      rewrite Hw. rewrite <- app_assoc.
      destruct (decode (rev rest0)) as [x0 |] eqn:Ed.
      * exact (c22_decode_extends_none (rev rest0) x0 ([b0] ++ canon r)
                 Ed eq_refl).
      * destruct (rev rest0) as [| b1 rest1] eqn:E1.
        -- unfold canon. reflexivity.
        -- cbv beta iota in Hok. rewrite Ed in Hok. simpl in Hok.
           discriminate Hok.
    + (* w has no CR tail: the trim is the identity on w *)
      rewrite (Nat.eqb_sym bCR b0) in Hok. rewrite Eb in Hok.
      cbv beta iota in Hok.
      destruct w as [| c1 t1].
      * simpl in Hnn. discriminate Hnn.
      * cbv beta iota in Hok.
        destruct (decode (c1 :: t1)) as [x0 |] eqn:Ed.
        -- exact (c22_decode_extends_none (c1 :: t1) x0 (canon r) Ed Hcn).
        -- simpl in Hok. discriminate Hok.
Defined.
(* GRADE: T - the CR-trim case analysis over the reversed line plus the *)
(* extends-to-None discriminant: whatever the trailing-byte state of    *)
(* the valid last line, gluing a canon record onto it is unreadable.    *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_fused_unreadable.

(* HEADLINE T-C22c: the pre-fix append provably corrupts EVERY valid    *)
(* non-newline-terminated ledger: the fused line cannot parse, so read  *)
(* answers rc9 - the silent data destruction the cure removes.          *)
Theorem c22_naive_append_corrupts :
  forall (f : list nat) (r : lrow),
    sep_needed f = true ->
    read_ok f = true ->
    read_ok (naive_append f r) = false.
Proof.
  intros f r Hs Hr.
  assert (Hs0 : sep_needed f = true) by exact Hs.
  apply c22_sep_true_not_ends in Hs.
  unfold read_ok, naive_append, lines_of in *.
  assert (Hx : isnilb f = false).
  { destruct f as [| b f'].
    - simpl in Hs0. discriminate Hs0.
    - reflexivity. }
  rewrite app_assoc.
  assert (Hfc : isnilb (f ++ canon r) = false)
    by (apply c22_app_nonnil; exact Hx).
  rewrite (c22_lines_go_app_single_nl (f ++ canon r) Hfc true []).
  assert (Hends : ends_nl (f ++ canon r) = false).
  { exact (c22_ends_nl_app_canon f r). }
  rewrite Hends. cbv beta iota. rewrite app_nil_r.
  rewrite (c22_lines_go_app_nonl f (canon r) Hx Hs (c22_canon_no_nl r)
             eq_refl true []).
  rewrite forallb_line_app. cbn [forallb_line].
  assert (Hfuse : line_ok (lastl (lines_go true [] f) ++ canon r) = false).
  { apply (c22_line_ok_none (lastl (lines_go true [] f) ++ canon r)).
    - apply c22_app_nonnil. exact (c22_lastl_nonl_nonnil f Hx Hs true []).
    - apply c22_trim_noop_canon_tail.
    - apply (c22_fused_unreadable (lastl (lines_go true [] f)) r).
      + apply (forallb_line_lastl (lines_go true [] f)).
        * exact (c22_lines_go_nonnil f Hx true []).
        * exact Hr.
      + exact (c22_lastl_nonl_nonnil f Hx Hs true []). }
  destruct (lastl (lines_go true [] f) ++ canon r) as [| c1 t2] eqn:Ef.
  - assert (Hnn2 : isnilb (lastl (lines_go true [] f) ++ canon r) = false)
      by (apply c22_app_nonnil; exact (c22_lastl_nonl_nonnil f Hx Hs true [])).
    rewrite Ef in Hnn2. simpl in Hnn2. discriminate Hnn2.
  - rewrite Hfuse. cbn [andb]. rewrite andb_false_r. reflexivity.
Defined.
(* GRADE: T - the negative control as a theorem: guard shape + junction *)
(* laws + fusion law + the fused-unreadable face; every valid           *)
(* non-newline-terminated ledger provably reads rc9 under the pre-fix   *)
(* append.                                                              *)
(* Expected: Closed under the global context. *)
Print Assumptions c22_naive_append_corrupts.

(* ============ 3. C29: the manifest-used gate (verify_prm_install) ==== *)

Definition face : Type := nat.
Definition digest : Type := nat.
Definition manifest : Type := list (face * digest).

Fixpoint find_entry (m : manifest) (f : face) : option digest :=
  match m with
  | [] => None
  | (f', d) :: t => if Nat.eqb f' f then Some d else find_entry t f
  end.

Inductive mstat : Type := FAbsent | FMismatch | FMatch.

Definition stat_ok (s : mstat) : bool :=
  match s with
  | FMatch => true
  | _ => false
  end.

(* Per-face gate body (verify_prm_install.py :135-142): entry lookup,   *)
(* then the digest comparison; no entry means the face is reported      *)
(* absent - the gate bites on every face whenever a manifest is used.   *)
Definition face_stat (m : manifest) (dg : face -> digest) (f : face) : mstat :=
  match find_entry m f with
  | None => FAbsent
  | Some d => if Nat.eqb d (dg f) then FMatch else FMismatch
  end.

Fixpoint verify_all (m : manifest) (dg : face -> digest) (fs : list face)
  : bool :=
  match fs with
  | [] => true
  | f :: t => stat_ok (face_stat m dg f) && verify_all m dg t
  end.

Inductive verdict : Type := VERIFIED | DRIFT.

(* Post-fix verdict: the gate keys on manifest-used, so an empty used   *)
(* table still engages (every face absent) - DRIFT whenever a check     *)
(* fails.                                                               *)
Definition verdict_of (m : manifest) (dg : face -> digest) (fs : list face)
  : verdict :=
  if verify_all m dg fs then VERIFIED else DRIFT.

(* PRE-fix verdict (the C29 bug face): only a nonempty parsed table     *)
(* engaged the md5 loop; an empty/None table skipped every check and    *)
(* still answered VERIFIED.                                             *)
Definition verdict_prefix (tbl : option manifest) (dg : face -> digest)
  (fs : list face) : verdict :=
  match tbl with
  | Some m => if verify_all m dg fs then VERIFIED else DRIFT
  | None => VERIFIED
  end.

(* HEADLINE T-C29a: an empty used table rejects - "manifest_used empty  *)
(* rejects".                                                            *)
Theorem c29_empty_manifest_drift :
  forall (dg : face -> digest) (fs : list face),
    isnilb fs = false -> verdict_of [] dg fs = DRIFT.
Proof.
  intros dg fs Hne. destruct fs as [| f t].
  - simpl in Hne. discriminate Hne.
  - unfold verdict_of. simpl. reflexivity.
Defined.
(* GRADE: T - the guard branch over the face list with the andb         *)
(* short-circuit: the first face is reported absent, the fold fails,    *)
(* the verdict is DRIFT - the false green is closed.                    *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_empty_manifest_drift.

(* HEADLINE T-C29b: a non-empty used table whose entries all match the  *)
(* digest oracle verifies - "non-empty validates".                      *)
Theorem c29_valid_manifest_verified :
  forall (m : manifest) (dg : face -> digest) (fs : list face),
    isnilb m = false ->
    (forall f, memb f fs = true -> find_entry m f = Some (dg f)) ->
    verdict_of m dg fs = VERIFIED.
Proof.
  intros m dg fs Hm.
  induction fs as [| f t IH]; intros Hlook.
  - unfold verdict_of. simpl. reflexivity.
  - unfold verdict_of. cbn [verify_all]. unfold face_stat.
    assert (Hf : find_entry m f = Some (dg f))
      by (apply Hlook; cbn [memb]; rewrite Nat.eqb_refl; reflexivity).
    rewrite Hf. simpl. rewrite Nat.eqb_refl. simpl.
    assert (Hmt : forall f', memb f' t = true -> find_entry m f' = Some (dg f')).
    { intros f' Hmf'. apply Hlook. cbn [memb]. rewrite Hmf'.
      apply orb_true_r. }
    exact (IH Hmt).
Defined.
(* GRADE: T - induction over the face list threading the lookup         *)
(* premise; each face's md5 comparison lands on FMatch and the fold     *)
(* verifies - the positive face of the gate.                            *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_valid_manifest_verified.

(* The gate flip on identical inputs: the pre-fix gate answers the      *)
(* false VERIFIED exactly where the post-fix gate answers DRIFT - the   *)
(* C29 cure face as one Set-level pair equation.                        *)
Theorem c29_gate_flip :
  forall (dg : face -> digest) (fs : list face),
    isnilb fs = false ->
    (verdict_prefix None dg fs, verdict_of [] dg fs) = (VERIFIED, DRIFT).
Proof.
  intros dg fs Hne. destruct fs as [| f t].
  - simpl in Hne. discriminate Hne.
  - unfold verdict_prefix, verdict_of. simpl. reflexivity.
Defined.
(* GRADE: T - the guard branch composed with the pre-fix discriminant   *)
(* on the same inputs: bug and cure side by side.                       *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_gate_flip.

(* The pre-fix false-green face in isolation. *)
Theorem c29_prefix_false_green :
  forall (dg : face -> digest) (fs : list face),
    verdict_prefix None dg fs = VERIFIED.
Proof. intros dg fs. reflexivity. Defined.
(* GRADE: C - discriminant forward (the bug: no table, no checks, all   *)
(* green - reproduced in-model as the negative control).                *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_prefix_false_green.

(* Frozen vectors (acceptance recipes, four faces, digest oracle = 7).  *)
Definition dgn : face -> digest := fun _ => 7.
Definition fs4 : list face := [1; 2; 3; 4].
Definition mValid : manifest := [(1, 7); (2, 7); (3, 7); (4, 7)].
Definition mZero : manifest := [(1, 0); (2, 0); (3, 0); (4, 0)].

Theorem c29_vec_empty_manifest : verdict_of [] dgn fs4 = DRIFT.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (empty MANIFEST.txt acceptance  *)
(* vector: every face absent, DRIFT rc1).                               *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_vec_empty_manifest.

Theorem c29_vec_valid_manifest : verdict_of mValid dgn fs4 = VERIFIED.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (valid manifest stays VERIFIED  *)
(* rc0 - the regression guard of the C29 acceptance).                   *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_vec_valid_manifest.

Theorem c29_vec_zero_digests : verdict_of mZero dgn fs4 = DRIFT.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (all-zero digests, four         *)
(* mismatches, DRIFT rc1 - the uppercase-.JSON acceptance vector in     *)
(* table form; the path-form normalization is upstream of this gate).   *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_vec_zero_digests.

Theorem c29_vec_partial_table : verdict_of [(1, 7)] dgn fs4 = DRIFT.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (a non-empty table still bites  *)
(* per-face: faces 2-4 absent, DRIFT rc1).                              *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_vec_partial_table.

Theorem c29_vec_prefix_bug : verdict_prefix None dgn fs4 = VERIFIED.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (the pre-fix false green        *)
(* reproduced on the same four-face input the cure sends to DRIFT).     *)
(* Expected: Closed under the global context. *)
Print Assumptions c29_vec_prefix_bug.
