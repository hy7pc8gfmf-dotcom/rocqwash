(* ==================================================================
   leaf_registry: split-audit registry theorems, base module
   (seat impl8-leaf, lane A, RW-UPG8 wave).

   Mission.        Retirement dual-ledger sync (canon 4.5: retired
                   registry cleanliness, frozen-pending
                   reverse-dependency ban, live/vo order.txt
                   agreement), the _CoqProject bare basename rule,
                   the boundary type with the bare-Prop verdict
                   matrix, and the ready_for_set_inflow pre-gate
                   (4.6).  Pure Set-carried functions; zero IO, zero
                   wall clock.
   Dependencies.   Rocq 9.3 standard library only: Bool List Arith
                   Lia.  No external package.
   References.     Suite vectors 7 and 9 of the t_heavy_split_audit
                   family; consumers: leaf_structure.v, the
                   leaf_audit differential bridge, the split-audit
                   judgement core for the heavy_gate layer.
   Constructivity. Born-clean: zero axiom faces, zero admits, zero
                   aborts; all 24 theorems report Print Assumptions
                   = Closed under the global context; the kernel
                   rechecker reports an empty assumption set.
   Build.          Rocq 9.3 only; the local leg uses the explicit
                   opam-root coqc.exe binary, the bare PATH name is
                   banned on every leg; CI rides the coq-verify lane.
   ================================================================== *)

From Stdlib Require Import Bool List Arith Lia.
Import ListNotations.

(* ------------------------------------------------------------------
   Boundary type (D-d rule matrix: main is the grandfathered stock
   boundary, set is the strict zero-Prop boundary; a missing boundary
   is refused at the CLI usage gate before any model call).
   ------------------------------------------------------------------ *)

Inductive boundary : Set := BMain | BSet.

Definition boundary_is_set (b : boundary) : bool :=
  match b with
  | BSet => true
  | BMain => false
  end.

(* D-d row: a bare Prop statement leaks.  On the set boundary the leak
   is a hard red FACE_NOT_SET row; on the main boundary it is an
   advisory row only (stock exemption; a migrate_to_set marker would
   promote it, which the collector encodes by feeding the set
   boundary instead). *)

Inductive stmt_verdict : Set := StmtAdvisory | StmtHardRed.

Definition prop_stmt_verdict (b : boundary) (prop_stmt_leak : bool) : stmt_verdict :=
  if prop_stmt_leak then
    (if boundary_is_set b then StmtHardRed else StmtAdvisory)
  else StmtAdvisory.

Theorem prop_leak_set_is_hard_red :
  forall b, b = BSet -> prop_stmt_verdict b true = StmtHardRed.
Proof.
  intros b Hb. subst b. reflexivity.
Qed.

Theorem prop_leak_main_is_advisory :
  forall b, b = BMain -> prop_stmt_verdict b true = StmtAdvisory.
Proof.
  intros b Hb. subst b. reflexivity.
Qed.

Theorem clean_stmt_advisory_both_boundaries :
  forall b, prop_stmt_verdict b false = StmtAdvisory.
Proof.
  intros b. reflexivity.
Qed.

(* ------------------------------------------------------------------
   4.5 retirement dual-ledger sync.  The registry texts are modeled
   as finite nat-id lists (the collector assigns each registered
   entry its basename id; order.txt rows and _CoqProject rows share
   the id space after basename normalization per the bare-name
   rule below).
   ------------------------------------------------------------------ *)

Inductive retire_status : Set :=
  | StatusActive
  | StatusFrozenPendingRetire
  | StatusRetired.

(* Retired registry cleanliness: the original file is gone from both
   the order.txt ledger and the inner _CoqProject ledger. *)
Definition registry_clean
           (r : retire_status) (count_in_order count_in_proj : nat) : bool :=
  match r with
  | StatusRetired => Nat.eqb count_in_order 0 && Nat.eqb count_in_proj 0
  | _ => true
  end.

(* INPUT 4.5 theorem, adapted to the count-taking form: once the
   status is retired, cleanliness holds exactly when both counts are
   zero; any nonzero residue is the RETIREMENT-REGISTRY-RESIDUE hard
   red (the furnace-48755887662 class of death). *)
Theorem retired_zero_entries_iff_clean :
  forall r count_in_order count_in_proj,
    r = StatusRetired ->
    ((count_in_order = 0 /\ count_in_proj = 0) <->
     registry_clean r count_in_order count_in_proj = true).
Proof.
  intros r count_in_order count_in_proj Hr.
  subst r. simpl.
  split.
  - intros [Hzo Hzp]. apply andb_true_intro. split.
    + apply Nat.eqb_eq. exact Hzo.
    + apply Nat.eqb_eq. exact Hzp.
  - intros Hclean. apply andb_true_iff in Hclean. destruct Hclean as [Ho Hp].
    apply Nat.eqb_eq in Ho. apply Nat.eqb_eq in Hp. split.
    + exact Ho.
    + exact Hp.
Qed.

Theorem retired_residue_is_dirty :
  forall count_in_order count_in_proj,
    registry_clean StatusRetired count_in_order count_in_proj = false ->
    count_in_order <> 0 \/ count_in_proj <> 0.
Proof.
  intros count_in_order count_in_proj Hdirty.
  simpl in Hdirty.
  apply andb_false_iff in Hdirty. destruct Hdirty as [H | H].
  - left. apply Nat.eqb_neq in H. exact H.
  - right. apply Nat.eqb_neq in H. exact H.
Qed.

(* ------------------------------------------------------------------
   Frozen-pending-relock rules: while the original monolith waits for
   retirement, the new leaf family must not reference it back, and
   every new leaf name must already sit in the live order.txt, the vo
   order.txt, and the inner _CoqProject.
   ------------------------------------------------------------------ *)

Fixpoint name_listed (n : nat) (ledger : list nat) : bool :=
  match ledger with
  | [] => false
  | m :: t => Nat.eqb m n || name_listed n t
  end.

Definition frozen_pending_ok
           (orig_referenced_by_new : bool)
           (leaves order_live order_vo proj_inner : list nat) : bool :=
  negb orig_referenced_by_new
      && forallb (fun n => name_listed n order_live) leaves
      && forallb (fun n => name_listed n order_vo) leaves
      && forallb (fun n => name_listed n proj_inner) leaves.

Theorem frozen_reverse_dep_forbidden :
  forall leaves order_live order_vo proj_inner,
    frozen_pending_ok true leaves order_live order_vo proj_inner = false.
Proof.
  intros. reflexivity.
Qed.

Theorem frozen_ok_requires_live_listing :
  forall revdep leaves order_live order_vo proj_inner,
    frozen_pending_ok revdep leaves order_live order_vo proj_inner = true ->
    forallb (fun n => name_listed n order_live) leaves = true.
Proof.
  intros revdep leaves order_live order_vo proj_inner Hok.
  unfold frozen_pending_ok in Hok.
  (* ((negb rd && A) && B) && C: peel C, then B, then the negb guard. *)
  apply andb_true_iff in Hok. destruct Hok as [Hok _].
  apply andb_true_iff in Hok. destruct Hok as [Hok _].
  apply andb_true_iff in Hok. destruct Hok as [_ Hok].
  exact Hok.
Qed.

Theorem frozen_ok_requires_vo_listing :
  forall revdep leaves order_live order_vo proj_inner,
    frozen_pending_ok revdep leaves order_live order_vo proj_inner = true ->
    forallb (fun n => name_listed n order_vo) leaves = true.
Proof.
  intros revdep leaves order_live order_vo proj_inner Hok.
  unfold frozen_pending_ok in Hok.
  (* peel C, then B is the right conjunct of what remains. *)
  apply andb_true_iff in Hok. destruct Hok as [Hok _].
  apply andb_true_iff in Hok. destruct Hok as [_ Hok].
  exact Hok.
Qed.

Theorem frozen_ok_requires_proj_listing :
  forall revdep leaves order_live order_vo proj_inner,
    frozen_pending_ok revdep leaves order_live order_vo proj_inner = true ->
    forallb (fun n => name_listed n proj_inner) leaves = true.
Proof.
  intros revdep leaves order_live order_vo proj_inner Hok.
  unfold frozen_pending_ok in Hok.
  (* C is the rightmost conjunct: one peel. *)
  apply andb_true_iff in Hok. destruct Hok as [_ Hok].
  exact Hok.
Qed.

(* ------------------------------------------------------------------
   4.5 bare basename rule for _CoqProject and order.txt entries.  A
   token is modeled as its character-code list; path separators are
   solidus (47) and reverse solidus (92).  Flag rows (the -Q dir
   pairs) are exempt: the collector marks them as flag rows and the
   detector ignores them.
   ------------------------------------------------------------------ *)

Fixpoint has_path_sep (chars : list nat) : bool :=
  match chars with
  | [] => false
  | c :: t => Nat.eqb c 47 || Nat.eqb c 92 || has_path_sep t
  end.

Record proj_entry : Set := mkEntry
  { entry_chars : list nat
  ; entry_is_flag_param : bool }.

Definition entry_nonbare (e : proj_entry) : bool :=
  negb e.(entry_is_flag_param) && has_path_sep e.(entry_chars).

Theorem separator_entry_is_nonbare :
  forall e, has_path_sep e.(entry_chars) = true ->
            entry_is_flag_param e = false ->
            entry_nonbare e = true.
Proof.
  intros [chars isflag] Hsep Hflag. unfold entry_nonbare. rewrite Hflag, Hsep. reflexivity.
Qed.

Theorem flag_param_entry_never_nonbare :
  forall e, entry_is_flag_param e = true -> entry_nonbare e = false.
Proof.
  intros [chars isflag] Hflag. unfold entry_nonbare. rewrite Hflag. reflexivity.
Qed.

Theorem clean_bare_entry_not_nonbare :
  forall e, has_path_sep e.(entry_chars) = false -> entry_nonbare e = false.
Proof.
  intros [chars isflag] Hsep. unfold entry_nonbare. rewrite Hsep. apply andb_false_r.
Qed.

(* ------------------------------------------------------------------
   Live/vo order.txt agreement (the dual-tree sync discipline).
   ------------------------------------------------------------------ *)

Fixpoint list_nat_eqb (a b : list nat) : bool :=
  match a, b with
  | [], [] => true
  | x :: ta, y :: tb => Nat.eqb x y && list_nat_eqb ta tb
  | _, _ => false
  end.

Definition dual_tree_consistent (order_live order_vo : list nat) : bool :=
  list_nat_eqb order_live order_vo.

Lemma list_nat_eqb_eq :
  forall a b, list_nat_eqb a b = true -> a = b.
Proof.
  induction a as [| x ta IHa]; intros b Heq; destruct b as [| y tb].
  - reflexivity.
  - discriminate Heq.
  - discriminate Heq.
  - simpl in Heq. apply andb_true_iff in Heq. destruct Heq as [Hxy Ht].
    apply Nat.eqb_eq in Hxy. apply IHa in Ht. subst. reflexivity.
Qed.

Lemma list_nat_eqb_neq :
  forall a b, a <> b -> list_nat_eqb a b = false.
Proof.
  induction a as [| x ta IHa]; intros b Hne; destruct b as [| y tb].
  - congruence.
  - reflexivity.
  - reflexivity.
  - simpl. destruct (Nat.eqb x y) eqn:Exy.
    + apply Nat.eqb_eq in Exy. subst y.
      destruct (list_nat_eqb ta tb) eqn:Et.
      * apply list_nat_eqb_eq in Et. congruence.
      * reflexivity.
    + reflexivity.
Qed.

Lemma list_nat_eqb_refl : forall a, list_nat_eqb a a = true.
Proof.
  induction a as [| x ta IH].
  - reflexivity.
  - simpl. rewrite Nat.eqb_refl, IH. reflexivity.
Qed.

Theorem dual_trees_agree :
  forall order_live order_vo,
    order_live = order_vo -> dual_tree_consistent order_live order_vo = true.
Proof.
  intros a b Hab. subst b. apply list_nat_eqb_refl.
Qed.

Theorem dual_trees_diverge :
  forall order_live order_vo,
    order_live <> order_vo ->
    dual_tree_consistent order_live order_vo = false.
Proof.
  intros a b Hne. apply list_nat_eqb_neq. exact Hne.
Qed.

(* ------------------------------------------------------------------
   4.6 ready_for_set_inflow: the split product earns Set inflow
   eligibility only when all four hard conjuncts hold at once
   (split audit itself hard-red free; every new leaf carries its
   four-piece gate receipt; the original monolith is frozen pending
   retirement with both registry trees migrated; the consumer census
   declaration is on file).
   ------------------------------------------------------------------ *)

Record leaf_gate_receipt : Set := mkReceipt
  { receipt_rc0 : bool
  ; receipt_pa_closed : bool
  ; receipt_magic_ok : bool
  ; receipt_vo_fresher : bool }.

Definition receipt_green (r : leaf_gate_receipt) : bool :=
  r.(receipt_rc0) && r.(receipt_pa_closed)
      && r.(receipt_magic_ok) && r.(receipt_vo_fresher).

Definition receipts_all_green (rs : list leaf_gate_receipt) : bool :=
  forallb receipt_green rs.

Definition ready_for_set_inflow
           (split_clean gates_green orig_registered consumers_declared : bool) : bool :=
  split_clean && gates_green && orig_registered && consumers_declared.

Theorem ready_implies_split_clean :
  forall sc gg orr cd,
    ready_for_set_inflow sc gg orr cd = true -> sc = true.
Proof.
  intros sc gg orr cd H. unfold ready_for_set_inflow in H.
  apply andb_true_iff in H. destruct H as [H _].
  apply andb_true_iff in H. destruct H as [H _].
  apply andb_true_iff in H. destruct H as [H _].
  exact H.
Qed.

Theorem ready_implies_gates_green :
  forall sc gg orr cd,
    ready_for_set_inflow sc gg orr cd = true -> gg = true.
Proof.
  intros sc gg orr cd H. unfold ready_for_set_inflow in H.
  apply andb_true_iff in H. destruct H as [H _].
  apply andb_true_iff in H. destruct H as [H _].
  apply andb_true_iff in H. destruct H as [_ H].
  exact H.
Qed.

Theorem ready_implies_orig_registered :
  forall sc gg orr cd,
    ready_for_set_inflow sc gg orr cd = true -> orr = true.
Proof.
  intros sc gg orr cd H. unfold ready_for_set_inflow in H.
  apply andb_true_iff in H. destruct H as [H _].
  apply andb_true_iff in H. destruct H as [_ H].
  exact H.
Qed.

Theorem ready_implies_consumers_declared :
  forall sc gg orr cd,
    ready_for_set_inflow sc gg orr cd = true -> cd = true.
Proof.
  intros sc gg orr cd H. unfold ready_for_set_inflow in H.
  apply andb_true_iff in H. destruct H as [_ H].
  exact H.
Qed.

Theorem any_failure_blocks_inflow :
  forall sc gg orr cd,
    sc = false \/ gg = false \/ orr = false \/ cd = false ->
    ready_for_set_inflow sc gg orr cd = false.
Proof.
  intros sc gg orr cd Hfail. unfold ready_for_set_inflow.
  destruct Hfail as [H | [H | [H | H]]].
  - rewrite H. reflexivity.
  - rewrite H. repeat rewrite andb_false_r. reflexivity.
  - rewrite H. repeat rewrite andb_false_r. reflexivity.
  - rewrite H. repeat rewrite andb_false_r. reflexivity.
Qed.

Theorem all_four_grant_inflow :
  forall sc gg orr cd,
    sc = true -> gg = true -> orr = true -> cd = true ->
    ready_for_set_inflow sc gg orr cd = true.
Proof.
  intros sc gg orr cd H1 H2 H3 H4. subst. reflexivity.
Qed.

(* A single leaf whose four-piece receipt is not green blocks the
   whole inflow grant (the receipts conjunct is a forallb over the
   family). *)
Theorem missing_receipt_blocks_inflow :
  forall sc orr cd rs r,
    receipt_green r = false ->
    ready_for_set_inflow sc (receipts_all_green (r :: rs)) orr cd = false.
Proof.
  intros sc orr cd rs r Hrball.
  unfold ready_for_set_inflow. simpl.
  rewrite Hrball. repeat rewrite andb_false_r. reflexivity.
Qed.
Print Assumptions prop_leak_set_is_hard_red.
Print Assumptions prop_leak_main_is_advisory.
Print Assumptions clean_stmt_advisory_both_boundaries.
Print Assumptions retired_zero_entries_iff_clean.
Print Assumptions retired_residue_is_dirty.
Print Assumptions frozen_reverse_dep_forbidden.
Print Assumptions frozen_ok_requires_live_listing.
Print Assumptions frozen_ok_requires_vo_listing.
Print Assumptions frozen_ok_requires_proj_listing.
Print Assumptions separator_entry_is_nonbare.
Print Assumptions flag_param_entry_never_nonbare.
Print Assumptions clean_bare_entry_not_nonbare.
Print Assumptions list_nat_eqb_eq.
Print Assumptions list_nat_eqb_neq.
Print Assumptions list_nat_eqb_refl.
Print Assumptions dual_trees_agree.
Print Assumptions dual_trees_diverge.
Print Assumptions ready_implies_split_clean.
Print Assumptions ready_implies_gates_green.
Print Assumptions ready_implies_orig_registered.
Print Assumptions ready_implies_consumers_declared.
Print Assumptions any_failure_blocks_inflow.
Print Assumptions all_four_grant_inflow.
Print Assumptions missing_receipt_blocks_inflow.
