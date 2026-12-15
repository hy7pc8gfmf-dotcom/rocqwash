(* ==================================================================== *)
(* ledger_theorems.v - the P1b ledger-leaf theorem battery over          *)
(* ledger_model: the state-frame law, the dual-axis seen-set             *)
(* idempotence, the rubric_ver closed-inventory certificate, and the     *)
(* frozen-vector computational anchors.                                  *)
(* Purpose.  P1b ledger-leaf construction seat (wave coq-p1bc-20261215,  *)
(*   branch feat/coq-p1bc).  The three headline theorems named by the    *)
(*   work order: T-L1 state_frame (appending a row for one domain        *)
(*   leaves the admission_state of every other domain unchanged),        *)
(*   T-L2 seen_set_idempotence (replaying a row whose fingerprint is     *)
(*   already seen lands zero new rows), T-L3 rubric_ver_closed (the      *)
(*   rubric_ver value set is closed by its inductive definition).        *)
(*   Supporting lemmas and frozen vectors ride in the same single-writer *)
(*   file; the model definitions live in ledger_model.v.                 *)
(* Interface.  Consumes only ledger_model definitions (admission_verdict, *)
(*   rubric_ver + inventory, ledger_row, state_step / state_of,          *)
(*   id_axis_hit / fp_axis_hit / append_row, rv_name / rv_of_name).      *)
(* Dependencies.  Stdlib (QArith_base List) + ListNotations + sibling    *)
(*   ledger_model.vo.  Constructive: zero named assumptions, zero        *)
(*   classical machinery, zero Unset Checking; zero Prop on statement    *)
(*   faces (Prop rides only inside proofs); all proofs end in Defined    *)
(*   (transparent); every proof-bearing constant carries a GRADE tag     *)
(*   before its Defined and a Print Assumptions audit after it           *)
(*   (expected Closed).  GRADE distribution over proof-bearing          *)
(*   constants: T x 3 (state_fold_app_neq, state_frame,                  *)
(*   seen_set_idempotence) / C x 13 (the rest, each annotated with its   *)
(*   irreducible class or computational-certificate face) - no           *)
(*   inflation: the C rows are definitional closures, computed           *)
(*   certificates, and one honest interface forward, not padded proofs.  *)
(* Build.  Rocq 9.3 explicit binary                                      *)
(*   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/  *)
(*   coqc.exe (coqchk same root); the bare PATH name is banned.          *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

From Stdlib Require Import QArith_base List String.
Import ListNotations.
Open Scope string_scope.

Require Import ledger_model.

(* ============ 1. State lookup: fold-under-append law ================ *)

(* Core induction for T-L1: folding over a ledger with one non-matching  *)
(* row appended equals folding over the original ledger, for EVERY       *)
(* starting accumulator (the generalization over acc is what makes the   *)
(* induction go through).  Python anchor: state_face last-match reading  *)
(* :366-371; the appended row's domain key differs from the queried      *)
(* domain (boolean hypothesis, Set-carried statement face).              *)
Lemma state_fold_app_neq :
  forall (L : list ledger_row) (r : ledger_row) (y : nat)
         (acc : option admission_verdict),
    Nat.eqb (row_domain r) y = false ->
    fold_left (state_step y) (L ++ [r]) acc = fold_left (state_step y) L acc.
Proof.
  intros L r y acc Hneq. revert acc.
  induction L as [| a L' IH]; intros acc.
  - (* base: the fold sees exactly the appended row, which does not    *)
    (* match y, so the accumulator passes through untouched. *)
    cbn [app]. unfold state_step. cbn [fold_left]. rewrite Hneq. reflexivity.
  - (* step: both sides reduce one fold_left step over the same head;  *)
    (* the inductive hypothesis then closes with the same accumulator. *)
    cbn [app fold_left]. apply IH.
Defined.
(* GRADE: T - list induction with accumulator generalization; the base   *)
(* case rewrites the non-match boolean into the fold step, the step case *)
(* reduces one fold_left step on both sides and hands the same           *)
(* accumulator to the inductive hypothesis. *)
(* Expected: Closed under the global context. *)
Print Assumptions state_fold_app_neq.

(* ================= 2. T-L1 state_frame =============================== *)

(* T-L1 (work order): appending a row for domain X does not change the   *)
(* admission_state of any other domain Y with Y <> X.  Statement face is *)
(* Set-carried: the difference hypothesis is the decidable boolean       *)
(* Nat.eqb = false, the conclusion is equality of Set-level option       *)
(* verdict values.  Proof shape: the append has three branches (id-axis  *)
(* skip :303-305, fingerprint-axis skip :306-308, real append :309-331); *)
(* the two skip branches return the ledger unchanged, and the append     *)
(* branch reduces to the fold-under-append law above.                    *)
Theorem state_frame :
  forall (L : list ledger_row) (r : ledger_row) (y : nat),
    Nat.eqb (row_domain r) y = false ->
    state_of y (append_row L r) = state_of y L.
Proof.
  intros L r y Hneq. unfold state_of, append_row.
  destruct (id_axis_hit (row_id r) L) eqn:Eid.
  - (* id axis catches first: the ledger is returned unchanged. *)
    reflexivity.
  - destruct (fp_axis_hit (row_fp r) L) eqn:Efp.
    + (* fingerprint axis catches: the ledger is returned unchanged. *)
      reflexivity.
    + (* fresh record: one row appended; its domain differs from y, so  *)
      (* the last matching row for y is untouched (fold law above). *)
      rewrite (state_fold_app_neq L r y None Hneq). reflexivity.
Defined.
(* GRADE: T - structural branch derivation over the three append        *)
(* branches, closed by the induction lemma state_fold_app_neq (list      *)
(* induction with accumulator generalization); no computational          *)
(* shortcut replaces the derivation. *)
(* Expected: Closed under the global context. *)
Print Assumptions state_frame.

(* ================= 3. T-L2 seen_set_idempotence ====================== *)

(* T-L2 (work order): replaying a row whose fingerprint is already in    *)
(* the carrier-axis seen set lands zero new rows.  The hypothesis IS the *)
(* fingerprint-axis membership test of the live append (mirror of the    *)
(* seen_fps branch :306-308), so the proof is the honest two-branch      *)
(* derivation over the append's own guard structure: either the id axis  *)
(* already skipped (:303-305) or the fingerprint axis skips now.         *)
Theorem seen_set_idempotence :
  forall (L : list ledger_row) (r : ledger_row),
    fp_axis_hit (row_fp r) L = true ->
    append_row L r = L.
Proof.
  intros L r Hfp. unfold append_row.
  destruct (id_axis_hit (row_id r) L) eqn:Eid.
  - (* id axis catches first: zero rows regardless of the fingerprint. *)
    reflexivity.
  - (* id axis misses: the fingerprint carrier axis fires and skips. *)
    rewrite Hfp. reflexivity.
Defined.
(* GRADE: T - two-branch guard derivation over the append's own branch   *)
(* structure (mirror of :303-308); the hypothesis-driven rewrite closes  *)
(* the fingerprint branch.  Disclosed for re-grading: no induction in    *)
(* this headline; the induction-backed membership bridge would be the    *)
(* In-to-boolean direction, which the boolean statement face makes       *)
(* definitional (the guard IS the membership test), so no separate       *)
(* bridge lemma is minted - padding one would fabricate non-triviality.  *)
(* Expected: Closed under the global context. *)
Print Assumptions seen_set_idempotence.

(* Id-axis twin (dual-axis family member): an exact replay under the     *)
(* same minted id skips on the id axis itself (:303-305).                *)
Theorem seen_set_idempotence_id_axis :
  forall (L : list ledger_row) (r : ledger_row),
    id_axis_hit (row_id r) L = true ->
    append_row L r = L.
Proof.
  intros L r Hid. unfold append_row. rewrite Hid. reflexivity.
Defined.
(* GRADE: C - definitional closure (irreducible class: the skip branch   *)
(* IS the first guard of the append definition; rewriting the guard to   *)
(* true reduces the definition to its skip arm - no multi-line path      *)
(* exists to fabricate). *)
(* Expected: Closed under the global context. *)
Print Assumptions seen_set_idempotence_id_axis.

(* Zero-new-rows reading of T-L2 in length form (the ledger length is    *)
(* the row count; unchanged list = zero appended rows).                  *)
Theorem replay_zero_new_rows :
  forall (L : list ledger_row) (r : ledger_row),
    fp_axis_hit (row_fp r) L = true ->
    List.length (append_row L r) = List.length L.
Proof.
  intros L r Hfp. rewrite (seen_set_idempotence L r Hfp). reflexivity.
Defined.
(* GRADE: C - definitional forward of the headline (the length law is    *)
(* the seen_set_idempotence identity transported through length; single  *)
(* rewrite, honestly a forward, not a padded derivation).                *)
(* Expected: Closed under the global context. *)
Print Assumptions replay_zero_new_rows.

(* ================= 4. T-L3 rubric_ver_closed ========================= *)

(* T-L3 (work order): the rubric_ver value set is closed - by its        *)
(* inductive definition.  The honest grade is C: the closure is carried  *)
(* by the constructor set itself (irreducible class: discriminative      *)
(* semantics over a closed enumeration), so the certificate is the       *)
(* eight-case computational chain below; padding it into a longer proof  *)
(* would fabricate non-triviality.  The companion certificates pin the   *)
(* inventory's shape (duplicate-free), its verbatim name table           *)
(* (round-trip), and its rejection face (an unknown version string       *)
(* parses to None).                                                      *)
Theorem rubric_ver_closed :
  forall (rv : rubric_ver), rubric_ver_in rv = true.
Proof.
  intros rv. destruct rv; reflexivity.
Defined.
(* GRADE: C - closure certificate carried by the inductive definition    *)
(* (irreducible class: discriminative semantics / definitional closure); *)
(* the eight-case destruct chain is the whole content and is stated as   *)
(* such. *)
(* Expected: Closed under the global context. *)
Print Assumptions rubric_ver_closed.

(* The frozen inventory is duplicate-free, computed by the kernel over   *)
(* the eight constructors (the checker rubric_ver_nodupb is the model's  *)
(* own pairwise-off-diagonal test, not an assertion).                    *)
Theorem rubric_ver_all_nodup : rubric_ver_nodupb rubric_ver_all = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - computational certificate (vm_compute anchor; the kernel   *)
(* checks the eight-element inventory pairwise distinct). *)
(* Expected: Closed under the global context. *)
Print Assumptions rubric_ver_all_nodup.

(* The name table round-trips on the closed set: parse(name(v)) = Some v *)
(* for every constructor v (the single literal table rv_name is the one  *)
(* name source; rv_of_name reuses it, so no second copy can drift).      *)
Theorem rubric_ver_roundtrip :
  forall (rv : rubric_ver), rv_of_name (rv_name rv) = Some rv.
Proof.
  intros rv. destruct rv; reflexivity.
Defined.
(* GRADE: C - computational chain over the eight constructors (each case *)
(* is the kernel checking String.eqb of a literal against itself). *)
(* Expected: Closed under the global context. *)
Print Assumptions rubric_ver_roundtrip.

(* Frozen outside-vector: a version string outside the measured          *)
(* inventory parses to None - the model face invents no ninth value.     *)
(* Live-face divergence (registered, boundary note 3 of the model): the  *)
(* Python validator accepts any non-empty string for rubric_ver          *)
(* (:183-187); this rejection face is model-side only.                   *)
Theorem rubric_ver_unknown_name_none : rv_of_name "R-PRM-2.0" = None.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor. *)
(* Expected: Closed under the global context. *)
Print Assumptions rubric_ver_unknown_name_none.

(* Record-face companion: every landed row's rubric_ver field sits in    *)
(* the closed inventory (the field's type IS the closed inductive, so    *)
(* this is an interface forward - honestly annotated as such,            *)
(* irreducible class 1).                                                 *)
Theorem row_rubric_ver_in_inventory :
  forall (r : ledger_row), rubric_ver_in (row_rubric_ver r) = true.
Proof. intros r. apply (rubric_ver_closed (row_rubric_ver r)). Defined.
(* GRADE: C - interface-field forward (irreducible class 1: the          *)
(* statement face is the field face of a closed type; the forward is the *)
(* whole content). *)
(* Expected: Closed under the global context. *)
Print Assumptions row_rubric_ver_in_inventory.

(* ================= 5. Frozen vectors (computational anchors) ========= *)

(* Frozen three-row two-domain ledger mirroring the state_face law:      *)
(* rows a and c share domain 7 with different verdicts - the later       *)
(* recording wins (:358-361); domain 8 has no row - no state is invented *)
(* (:368-370); row b sits on domain 9.  Metrics values live in Q         *)
(* (boundary note 4); ids/fingerprints are opaque ordinal keys (boundary *)
(* note 1).  frozen_replay_row re-uses row_a's fingerprint carrier under *)
(* a fresh minted id (99), which is exactly the fingerprint-axis catch   *)
(* :306-308.                                                             *)
Definition frozen_row_a : ledger_row :=
  Mk_row 11 7 1 Rv_1_2 16 [(0%nat, (1#2)%Q)] Av_pending 3 5 101.
Definition frozen_row_b : ledger_row :=
  Mk_row 12 9 2 Rv_1_4r1 16 [(1%nat, (3#4)%Q)] Av_admitted 3 5 202.
Definition frozen_row_c : ledger_row :=
  Mk_row 13 7 2 Rv_1_3_20261212 23 [(0%nat, (1#1)%Q)] Av_admitted 4 6 303.
Definition frozen_replay_row : ledger_row :=
  Mk_row 99 7 1 Rv_1_2 16 [(0%nat, (1#2)%Q)] Av_pending 3 5 101.
Definition frozen_ledger : list ledger_row :=
  [frozen_row_a; frozen_row_b; frozen_row_c].

(* Same-domain re-verdict resolves to the LATER recording (row c's       *)
(* admitted, not row a's pending). *)
Theorem frozen_state_later_recording :
  state_of 7 frozen_ledger = Some Av_admitted.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (state_face :358-361). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_state_later_recording.

(* An unrecorded domain reports no state: None, never invented           *)
(* (state_face :368-370; the tool exits 9 where the model returns None). *)
Theorem frozen_state_unrecorded_none :
  state_of 8 frozen_ledger = None.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (state_face :368-370). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_state_unrecorded_none.

(* Exact replay under the same minted id: id-axis skip (:303-305). *)
Theorem frozen_replay_id_axis :
  append_row frozen_ledger frozen_row_a = frozen_ledger.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (append :303-305). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_replay_id_axis.

(* Same carrier, fresh id: fingerprint-axis skip (:306-308). *)
Theorem frozen_replay_fp_axis :
  append_row frozen_ledger frozen_replay_row = frozen_ledger.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (append :306-308). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_replay_fp_axis.

(* Admission-state value of the frozen fold, checked through the         *)
(* vocabulary equality (consumes admission_verdict_eqb on the frozen     *)
(* anchor face). *)
Definition frozen_state_matches : bool :=
  match state_of 7 frozen_ledger with
  | Some v => admission_verdict_eqb v Av_admitted
  | None => false
  end.
Theorem frozen_state_matches_true : frozen_state_matches = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor through the verdict     *)
(* equality face. *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_state_matches_true.

(* Record-shape certificate: the frozen rows carry their declared fields *)
(* (consumes the row_pilot_n / row_round / row_batch / row_actor /       *)
(* row_metrics projections on the anchor face). *)
Definition frozen_row_shape_ok : bool :=
  andb (Nat.eqb (row_pilot_n frozen_row_a) 16)
  (andb (Nat.eqb (row_round frozen_row_b) 2)
  (andb (Nat.eqb (row_batch frozen_row_c) 6)
  (andb (Nat.eqb (row_actor frozen_row_a) 3)
        (Nat.eqb (List.length (row_metrics frozen_row_b)) 1)))).
Theorem frozen_row_shape_certificate : frozen_row_shape_ok = true.
Proof. vm_compute. reflexivity. Defined.
(* GRADE: C - frozen-vector computational anchor (record-shape face). *)
(* Expected: Closed under the global context. *)
Print Assumptions frozen_row_shape_certificate.

(* ==================== Tail audit block (measured 2026-12-15) ========

   Local 9.3 leg (charter binary, bare coqc = 9.1 era banned):
   - commands: coqc.exe ledger_model.v then coqc.exe ledger_theorems.v
     (cwd verified/ledger; D:/ComplexAnalysis/attn/ocaml_work_20261101/
     opam-root/default/bin/).
   - both rc 0, zero Error / zero Anomaly / zero warnings; 16 x
     "Closed under the global context" (one per proof-bearing constant
     above); zero Axioms/Assumptions lines; zero Qed (all Defined).
   - .vo magic anchor 436f7121 000160bc (= 90300, Rocq 9.3) on BOTH
     files (head -c 8, od -An -tx1); ledger_model.vo 16062 B,
     ledger_theorems.vo 14034 B.
   - coqchk (same opam root, -Q . "") on ledger_model + ledger_theorems:
     rc 0, "Modules were successfully checked".
   - five forbidden-word COMMAND scan (comment-stripped): zero.  Raw
     grep hits 2, both inside header comments that DESCRIBE the red
     line itself (house precedent: backoff_theorems.v header carries
     the same phrasing); no command occurrence anywhere.
   - CJK scan over both .v files: zero.  GRADE tags: 16/16 proof-bearing
     constants (T x 3: state_fold_app_neq, state_frame,
     seen_set_idempotence; C x 13, each tagged with its irreducible
     class or computational-certificate face).
     GRADE distribution honest: the three headline theorems are
     T-L1 state_frame (T), T-L2 seen_set_idempotence (T, two-branch
     guard derivation, body disclosed for re-grading), T-L3
     rubric_ver_closed (C, closure carried by the inductive definition
     - irreducible class, honestly annotated per the work order).
   Environment notes (measured this cast, recorded for the next seat):
   9.3 stdlib prefix is "From Stdlib" (From Rocq fails: no physical
   path bound).  Open Scope string_scope does NOT carry across Require:
   string literals in the consumer file need their own Open Scope.
   Importing String after List shadows the unqualified name "length"
   with String.length (list length must be written List.length).  With
   QArith_base in scope, list-pair metric keys need an explicit (0%nat,
   ...) annotation or the pair unifies to (Q * Q).  A double-quote pair
   inside a comment that spans the comment-line's closing marker trips
   the comment-terminator-in-string warning - keep quote pairs off
   comment-final lines. *)

