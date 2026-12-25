(* ==================================================================
   leaf_structure: split-audit structure theorems, composing module
   (seat impl8-leaf, lane A, RW-UPG8 wave).

   Mission.        The thin-shell three-way classification
                   shell_class (canon 4.1), the canonical-name
                   presence audit (4.2), the verbatim multiset
                   conservation over declaration blocks (4.3), the
                   intra-layer sibling no-edge check over a Kahn
                   layer assignment and the advisory-only size band
                   (4.4), and the composed split_audit_verdict face
                   over an eleven-bit record plus boundary (the
                   bridge target).  Pure Set-carried functions.
   Dependencies.   Rocq 9.3 standard library only: Bool List Arith
                   Lia; sibling base module leaf_registry (boundary
                   type and boundary_is_set).  No external package.
   References.     Suite vectors 1-6 and 8 of the
                   t_heavy_split_audit family; consumers: the
                   leaf_audit differential bridge and the
                   split-audit judgement core for the heavy_gate
                   layer.
   Constructivity. Born-clean: zero axiom faces, zero admits, zero
                   aborts; all 27 theorems report Print Assumptions
                   = Closed under the global context; the kernel
                   rechecker reports an empty assumption set.
   Build.          Rocq 9.3 only; the local leg uses the explicit
                   opam-root coqc.exe binary, the bare PATH name is
                   banned on every leg; CI rides the coq-verify lane.
   ================================================================== *)

From Stdlib Require Import Bool List Arith Lia.
Require Import leaf_registry.
Import ListNotations.

(* ------------------------------------------------------------------
   4.1 thin-shell three-way classification.

   entities(leaf): the count of declared entities inside the leaf
   (Definition / Fixpoint / Theorem / Lemma / Corollary / Example,
   comments and blank segments excluded), measured by the collector.
   has_export: at least one Require Export line survives comment
   stripping.  target_has_entity: at least one Require Export target
   inside the closure carries a nonempty entity set (the closure
   condition is what defeats a ring of empty shells forwarding to
   each other).
   ------------------------------------------------------------------ *)

Inductive shell_class : Set :=
  | ContentLeaf
  | ExportChainLegal
  | ThinShellRed.

Definition shell_class_of (entities : nat)
           (has_export target_has_entity : bool) : shell_class :=
  if Nat.eqb entities 0 then
    (if has_export then
       (if target_has_entity then ExportChainLegal else ThinShellRed)
     else ThinShellRed)
  else ContentLeaf.

Theorem content_leaf_not_thin_shell :
  forall entities has_export target_has_entity,
    entities > 0 ->
    shell_class_of entities has_export target_has_entity <> ThinShellRed.
Proof.
  intros entities has_export target_has_entity Hpos.
  unfold shell_class_of.
  destruct (Nat.eqb entities 0) eqn:E.
  - apply Nat.eqb_eq in E. lia.
  - destruct has_export; destruct target_has_entity; discriminate.
Qed.

Theorem pure_require_forward_is_shell :
  forall entities has_export target_has_entity,
    entities = 0 -> has_export = false ->
    shell_class_of entities has_export target_has_entity = ThinShellRed.
Proof.
  intros entities has_export target_has_entity He Hx.
  unfold shell_class_of. rewrite He, Hx. reflexivity.
Qed.

(* The empty-shell ring: every Require Export target in the closure is
   itself an empty forwarder (or absent), so the closure carries no
   entity at all and the leaf is a thin shell regardless of how many
   Export lines it stacks. *)
Theorem export_chain_to_empty_is_shell :
  forall entities has_export target_has_entity,
    entities = 0 -> target_has_entity = false ->
    shell_class_of entities has_export target_has_entity = ThinShellRed.
Proof.
  intros entities has_export target_has_entity He Ht.
  unfold shell_class_of. rewrite He, Ht.
  destruct has_export; reflexivity.
Qed.

Theorem legal_export_chain_verdict :
  forall entities has_export target_has_entity,
    entities = 0 -> has_export = true -> target_has_entity = true ->
    shell_class_of entities has_export target_has_entity = ExportChainLegal.
Proof.
  intros entities has_export target_has_entity He Hx Ht.
  unfold shell_class_of. rewrite He, Hx, Ht. reflexivity.
Qed.

(* ------------------------------------------------------------------
   4.2 canonical-name presence audit.  all_present: every canonical
   name sits as a declared entity in exactly one assigned leaf (a
   name mentioned only inside a comment is not present; the
   collector's presence test is byte-based).  deferred_empty: no
   declaration carries a postpone marker (the G1 poison-word family:
   postpone markers, placeholder stubs, unchecked proof stubs).
   ------------------------------------------------------------------ *)

Inductive canonical_audit : Set := CanonicalPass | CanonicalHardRed.

Definition canonical_audit_of (all_present deferred_empty : bool) : canonical_audit :=
  if all_present then
    (if deferred_empty then CanonicalPass else CanonicalHardRed)
  else CanonicalHardRed.

Theorem missing_canonical_is_hard_red :
  forall all_present deferred_empty,
    all_present = false ->
    canonical_audit_of all_present deferred_empty = CanonicalHardRed.
Proof.
  intros all_present deferred_empty H. unfold canonical_audit_of.
  rewrite H. reflexivity.
Qed.

Theorem deferred_nonempty_is_hard_red :
  forall all_present deferred_empty,
    deferred_empty = false ->
    canonical_audit_of all_present deferred_empty = CanonicalHardRed.
Proof.
  intros all_present deferred_empty H. unfold canonical_audit_of.
  rewrite H. destruct all_present; reflexivity.
Qed.

Theorem canonical_all_present_deferred_empty_is_pass :
  forall all_present deferred_empty,
    all_present = true -> deferred_empty = true ->
    canonical_audit_of all_present deferred_empty = CanonicalPass.
Proof.
  intros all_present deferred_empty Hp Hd. unfold canonical_audit_of.
  rewrite Hp, Hd. reflexivity.
Qed.

(* ------------------------------------------------------------------
   4.3 verbatim multiset conservation over declaration blocks.

   The collector splits the original file (after stripping the file
   header comments and every Require line) into declaration blocks
   and canonically ids each distinct block; each new leaf is split
   the same way.  Conservation is multiset equality of the two id
   lists: zero loss, zero tampering, zero unregistered additions,
   while leaf-local reordering and fresh five-field English headers
   stay legal.
   ------------------------------------------------------------------ *)

Fixpoint mset_count (b : nat) (blocks : list nat) : nat :=
  match blocks with
  | [] => 0
  | x :: t => (if Nat.eqb x b then 1 else 0) + mset_count b t
  end.

(* Multiset equality on the union support: every block id in either
   side must carry the same occurrence count on both sides.  This is
   a sound and complete decision for count-equality over the union of
   the two supports, which is exactly verbatim multiset conservation
   (zero loss, zero tampering, zero unregistered additions) while
   leaf-local reordering stays legal. *)
Definition msets_equal (a b : list nat) : bool :=
  forallb (fun x => Nat.eqb (mset_count x a) (mset_count x b)) (a ++ b).

Definition verbatim_violation (orig joined : list nat) : bool :=
  negb (msets_equal orig joined).

Lemma mset_count_pos_in : forall x l, 0 < mset_count x l -> In x l.
Proof.
  induction l as [| y t IH]; intros Hpos.
  - simpl in Hpos. lia.
  - simpl in Hpos. destruct (Nat.eqb y x) eqn:Exy.
    + apply Nat.eqb_eq in Exy. left. exact Exy.
    + simpl in Hpos. right. apply IH. lia.
Qed.

Theorem verbatim_equal_not_violation :
  forall orig joined,
    msets_equal orig joined = true -> verbatim_violation orig joined = false.
Proof.
  intros orig joined Heq. unfold verbatim_violation. rewrite Heq. reflexivity.
Qed.

(* Any block whose joined count exceeds its original count breaks
   conservation: this covers a duplicated declaration block smuggled
   into one leaf (suite vector 5) as well as any invented block. *)
Theorem extra_block_is_violation :
  forall orig joined b,
    mset_count b orig < mset_count b joined ->
    verbatim_violation orig joined = true.
Proof.
  intros orig joined b Hlt. unfold verbatim_violation, msets_equal.
  destruct (forallb (fun x => Nat.eqb (mset_count x orig) (mset_count x joined))
                    (orig ++ joined)) eqn:Eall.
  - exfalso.
    assert (Hin : In b joined).
    { assert (Hpos : 0 < mset_count b joined) by lia.
      apply (mset_count_pos_in b joined Hpos). }
    rewrite forallb_forall in Eall.
    specialize (Eall b (in_or_app orig joined b (or_intror Hin))).
    apply Nat.eqb_eq in Eall. lia.
  - reflexivity.
Qed.

(* Symmetric direction: a block present originally but missing from
   the join breaks conservation (zero-loss half). *)
Theorem missing_block_is_violation :
  forall orig joined b,
    mset_count b joined < mset_count b orig ->
    verbatim_violation orig joined = true.
Proof.
  intros orig joined b Hlt. unfold verbatim_violation, msets_equal.
  destruct (forallb (fun x => Nat.eqb (mset_count x orig) (mset_count x joined))
                    (orig ++ joined)) eqn:Eall.
  - exfalso.
    assert (Hin : In b orig).
    { assert (Hpos : 0 < mset_count b orig) by lia.
      apply (mset_count_pos_in b orig Hpos). }
    rewrite forallb_forall in Eall.
    specialize (Eall b (in_or_app orig joined b (or_introl Hin))).
    apply Nat.eqb_eq in Eall. lia.
  - reflexivity.
Qed.

(* A byte-identical join passes verbatim conservation. *)
Theorem identical_join_passes_verbatim :
  forall blocks, verbatim_violation blocks blocks = false.
Proof.
  intros blocks. unfold verbatim_violation, msets_equal.
  apply negb_false_iff.
  rewrite forallb_forall. intros y Hin.
  apply in_app_iff in Hin. destruct Hin as [Hin | Hin].
  - apply Nat.eqb_refl.
  - apply Nat.eqb_refl.
Qed.

(* ------------------------------------------------------------------
   4.4 intra-layer sibling no-edge over a Kahn layer assignment.

   assign maps each leaf id to its Kahn depth (absent leaves sit in
   base layer 0; external upstream lives outside the family).  A
   same-layer directed edge contradicts the layering by definition
   (same-layer parallel clusters are edge-free), and a cycle has no
   valid Kahn assignment at all, so the collector leaves a cycle's
   nodes in one layer and the same detector fires on its edges.
   ------------------------------------------------------------------ *)

Fixpoint layer_of (assign : list (nat * nat)) (v : nat) : nat :=
  match assign with
  | [] => 0
  | (u, d) :: t => if Nat.eqb u v then d else layer_of t v
  end.

Fixpoint same_layer_edge (assign : list (nat * nat))
           (edges : list (nat * nat)) : bool :=
  match edges with
  | [] => false
  | (u, v) :: t =>
      Nat.eqb (layer_of assign u) (layer_of assign v)
          || same_layer_edge assign t
  end.

Theorem same_layer_edge_present_is_red :
  forall assign edges u v,
    In (u, v) edges ->
    layer_of assign u = layer_of assign v ->
    same_layer_edge assign edges = true.
Proof.
  intros assign edges u v.
  induction edges as [| e t IH]; intros Hin Hlay.
  - contradiction.
  - destruct e as [a c]. simpl.
    destruct (Nat.eqb (layer_of assign a) (layer_of assign c)) eqn:Eab.
    + reflexivity.
    + simpl in Hin. destruct Hin as [Heq | Hin2].
      * injection Heq as Ha Hc. subst.
        rewrite Hlay in Eab. rewrite Nat.eqb_refl in Eab. discriminate Eab.
      * apply IH. exact Hin2. exact Hlay.
Qed.

(* Layer-inversion detector: an edge must point to a strictly deeper
   layer; any edge whose endpoints are flat or backwards (including
   every same-layer sibling pair) is inverted. *)
Fixpoint edge_layer_inverted (assign : list (nat * nat))
           (edges : list (nat * nat)) : bool :=
  match edges with
  | [] => false
  | (u, v) :: t =>
      negb (Nat.ltb (layer_of assign u) (layer_of assign v))
          || edge_layer_inverted assign t
  end.

Theorem well_layered_edges_not_inverted :
  forall assign edges,
    (forall u v, In (u, v) edges -> layer_of assign u < layer_of assign v) ->
    edge_layer_inverted assign edges = false.
Proof.
  intros assign edges.
  induction edges as [| e t IH]; intros Hwell.
  - reflexivity.
  - destruct e as [a c]. simpl.
    assert (Hac : layer_of assign a < layer_of assign c).
    { apply Hwell. left. reflexivity. }
    rewrite (proj2 (Nat.ltb_lt _ _) Hac). simpl.
    apply IH. intros u v Hin. apply Hwell. right. exact Hin.
Qed.

(* ------------------------------------------------------------------
   4.4 size reference band: four to eight pieces per split sits in
   band; anything else yields an advisory row only and never a hard
   red (the advisory-never-blocks decree is proven against the composed
   verdict below as clean_never_red and oversize_bit_is_inert).  Oversize
   but indecomposable row runs (the giant single-Definition table
   class) ride the same advisory.
   ------------------------------------------------------------------ *)

Inductive band_verdict : Set := BandIn | BandAdvisory.

Definition size_band_verdict (pieces : nat) : band_verdict :=
  if Nat.leb 4 pieces && Nat.leb pieces 8 then BandIn else BandAdvisory.

Theorem size_band_advisory_only_outside :
  forall pieces, pieces < 4 \/ 8 < pieces ->
    size_band_verdict pieces = BandAdvisory.
Proof.
  intros pieces Hband. unfold size_band_verdict.
  destruct Hband as [Hlo | Hhi].
  - assert (Hn : Nat.leb 4 pieces = false) by (apply Nat.leb_gt; lia).
    rewrite Hn. reflexivity.
  - assert (Hn : Nat.leb pieces 8 = false) by (apply Nat.leb_gt; lia).
    rewrite Hn, andb_false_r. reflexivity.
Qed.

Theorem size_band_in_inside :
  forall pieces, 4 <= pieces -> pieces <= 8 ->
    size_band_verdict pieces = BandIn.
Proof.
  intros pieces Hlo Hhi. unfold size_band_verdict.
  assert (H1 : Nat.leb 4 pieces = true) by (apply Nat.leb_le; lia).
  assert (H2 : Nat.leb pieces 8 = true) by (apply Nat.leb_le; lia).
  rewrite H1, H2. reflexivity.
Qed.

(* ------------------------------------------------------------------
   Composed split-audit verdict face: the differential bridge target.

   Ten hard bits, one advisory bit, two boundaries.  The hard chain
   is priority ordered (thin shell first, the set-boundary Prop leak
   last); the advisory count folds the oversize-band flag and the
   main-boundary Prop-statement exemption notice.  The Python
   judgement core in leaf_audit/diff_bridge.py mirrors this chain
   term by term; oversize_bit_is_inert and clean_never_red are the
   bridge-level certificates that the advisory lane can never create
   a hard red.
   ------------------------------------------------------------------ *)

Record split_input : Set := mkSplit
  { thin_shell : bool
  ; missing_canonical : bool
  ; deferred_nonempty : bool
  ; verbatim_broken : bool
  ; same_layer_edge_hit : bool
  ; registry_residue : bool
  ; live_vo_mismatch : bool
  ; nonbare_entry_hit : bool
  ; frozen_reverse_dep : bool
  ; oversize_band : bool
  ; prop_stmt_leak : bool }.

Inductive split_red_code : Set :=
  | RCThinShell
  | RCMissingCanonical
  | RCDeferredProof
  | RCVerbatimBroken
  | RCSameLayerEdge
  | RCRegistryResidue
  | RCLiveVoMismatch
  | RCNonbareEntry
  | RCFrozenReverseDep
  | RCPropLeakSet.

Inductive split_verdict : Set :=
  | SplitHardRed (c : split_red_code)
  | SplitPass (advisories : nat).

Definition split_input_all_clean (i : split_input) : bool :=
  negb i.(thin_shell) && negb i.(missing_canonical)
      && negb i.(deferred_nonempty) && negb i.(verbatim_broken)
      && negb i.(same_layer_edge_hit) && negb i.(registry_residue)
      && negb i.(live_vo_mismatch) && negb i.(nonbare_entry_hit)
      && negb i.(frozen_reverse_dep).

Definition advisory_count (b : boundary) (i : split_input) : nat :=
  (if i.(oversize_band) then 1 else 0)
      + (if negb (boundary_is_set b) && i.(prop_stmt_leak) then 1 else 0).

Definition split_audit_verdict (b : boundary) (i : split_input) : split_verdict :=
  if i.(thin_shell) then SplitHardRed RCThinShell
  else if i.(missing_canonical) then SplitHardRed RCMissingCanonical
  else if i.(deferred_nonempty) then SplitHardRed RCDeferredProof
  else if i.(verbatim_broken) then SplitHardRed RCVerbatimBroken
  else if i.(same_layer_edge_hit) then SplitHardRed RCSameLayerEdge
  else if i.(registry_residue) then SplitHardRed RCRegistryResidue
  else if i.(live_vo_mismatch) then SplitHardRed RCLiveVoMismatch
  else if i.(nonbare_entry_hit) then SplitHardRed RCNonbareEntry
  else if i.(frozen_reverse_dep) then SplitHardRed RCFrozenReverseDep
  else if boundary_is_set b && i.(prop_stmt_leak) then
    SplitHardRed RCPropLeakSet
  else SplitPass (advisory_count b i).

Definition split_verdict_code (v : split_verdict) : nat :=
  match v with
  | SplitHardRed _ => 1
  | SplitPass _ => 0
  end.

Lemma clean_components_false :
  forall i, split_input_all_clean i = true ->
    i.(thin_shell) = false /\ i.(missing_canonical) = false
    /\ i.(deferred_nonempty) = false /\ i.(verbatim_broken) = false
    /\ i.(same_layer_edge_hit) = false /\ i.(registry_residue) = false
    /\ i.(live_vo_mismatch) = false /\ i.(nonbare_entry_hit) = false
    /\ i.(frozen_reverse_dep) = false.
Proof.
  intros i H. unfold split_input_all_clean in H.
  apply andb_true_iff in H. destruct H as [H H9].
  apply andb_true_iff in H. destruct H as [H H8].
  apply andb_true_iff in H. destruct H as [H H7].
  apply andb_true_iff in H. destruct H as [H H6].
  apply andb_true_iff in H. destruct H as [H H5].
  apply andb_true_iff in H. destruct H as [H H4].
  apply andb_true_iff in H. destruct H as [H H3].
  apply andb_true_iff in H. destruct H as [H1 H2].
  repeat match goal with
         | hx : negb _ = true |- _ => apply negb_true_iff in hx
         end.
  repeat split; assumption.
Qed.

(* The boundary-aware clean predicate: the nine hard bits false AND
   no set-boundary Prop leak (a bare Prop statement is a tenth hard
   condition on the set boundary, and only an advisory row on the
   main boundary). *)
Definition split_input_clean_for (b : boundary) (i : split_input) : bool :=
  split_input_all_clean i
      && negb (boundary_is_set b && i.(prop_stmt_leak)).

Theorem clean_split_passes :
  forall b i, split_input_clean_for b i = true ->
    split_audit_verdict b i = SplitPass (advisory_count b i).
Proof.
  intros b i H. unfold split_input_clean_for in H.
  apply andb_true_iff in H. destruct H as [Hclean Hnoleak].
  apply negb_true_iff in Hnoleak.
  apply andb_false_iff in Hnoleak.
  destruct Hnoleak as [Hbs | Hp].
  - (* boundary is main: the set-gate falls through regardless of the
       Prop statement bit *)
    unfold split_audit_verdict.
    apply clean_components_false in Hclean.
    destruct Hclean as [H1 [H2 [H3 [H4 [H5 [H6 [H7 [H8 H9]]]]]]]].
    rewrite H1, H2, H3, H4, H5, H6, H7, H8, H9, Hbs. reflexivity.
  - (* Prop statement bit false: the gate falls through on either
       boundary *)
    unfold split_audit_verdict.
    apply clean_components_false in Hclean.
    destruct Hclean as [H1 [H2 [H3 [H4 [H5 [H6 [H7 [H8 H9]]]]]]]].
    rewrite H1, H2, H3, H4, H5, H6, H7, H8, H9, Hp, andb_false_r. reflexivity.
Qed.

(* Advisory-never-blocks, leaf-local form: with every hard
   condition false, the verdict code is zero no matter the boundary
   or the advisory bits. *)
Theorem clean_never_red :
  forall b i, split_input_clean_for b i = true ->
    split_verdict_code (split_audit_verdict b i) = 0.
Proof.
  intros b i H. rewrite (clean_split_passes b i H). reflexivity.
Qed.

(* The oversize advisory bit can never create or relocate a hard red:
   the verdict code is invariant under flipping it (complemented by
   the differential bridge's own inertness sweep across the whole
   enumerated space). *)
Definition with_oversize (v : bool) (i : split_input) : split_input :=
  mkSplit i.(thin_shell) i.(missing_canonical) i.(deferred_nonempty)
          i.(verbatim_broken) i.(same_layer_edge_hit) i.(registry_residue)
          i.(live_vo_mismatch) i.(nonbare_entry_hit) i.(frozen_reverse_dep)
          v i.(prop_stmt_leak).

Theorem oversize_bit_is_inert :
  forall b i,
    split_verdict_code (split_audit_verdict b (with_oversize true i)) =
    split_verdict_code (split_audit_verdict b (with_oversize false i)).
Proof.
  intros b [t1 t2 t3 t4 t5 t6 t7 t8 t9 t10 t11]. unfold with_oversize. simpl.
  destruct b; destruct t1; destruct t2; destruct t3; destruct t4;
    destruct t5; destruct t6; destruct t7; destruct t8; destruct t9;
    destruct t10; destruct t11; reflexivity.
Qed.

Theorem thin_shell_exact_red :
  forall b i, i.(thin_shell) = true ->
    split_audit_verdict b i = SplitHardRed RCThinShell.
Proof.
  intros b i H. unfold split_audit_verdict. rewrite H. reflexivity.
Qed.

Theorem missing_canonical_exact_red :
  forall b i, split_input_all_clean i = true ->
    i.(missing_canonical) = true ->
    split_audit_verdict b i = SplitHardRed RCMissingCanonical.
Proof.
  intros b i H Hm. unfold split_audit_verdict.
  apply clean_components_false in H.
  destruct H as [H1 [H2 [H3 [H4 [H5 [H6 [H7 [H8 H9]]]]]]]].
  rewrite H1, Hm. reflexivity.
Qed.

Theorem prop_leak_set_exact_red :
  forall i, split_input_all_clean i = true ->
    i.(prop_stmt_leak) = true ->
    split_audit_verdict BSet i = SplitHardRed RCPropLeakSet.
Proof.
  intros i H Hp. unfold split_audit_verdict.
  apply clean_components_false in H.
  destruct H as [H1 [H2 [H3 [H4 [H5 [H6 [H7 [H8 H9]]]]]]]].
  rewrite H1, H2, H3, H4, H5, H6, H7, H8, H9, Hp. reflexivity.
Qed.

(* On the main boundary, nine clean bits suffice for a pass verdict
   even with a Prop statement leak: the leak is advisory only. *)
Lemma main_boundary_all_clean_is_clean_for :
  forall i, split_input_all_clean i = true ->
    split_input_clean_for BMain i = true.
Proof.
  intros i H. unfold split_input_clean_for.
  rewrite H. reflexivity.
Qed.

Theorem oversize_alone_advisory_one :
  forall b i, split_input_clean_for b i = true ->
    i.(oversize_band) = true -> i.(prop_stmt_leak) = false ->
    split_audit_verdict b i = SplitPass 1.
Proof.
  intros b i H Ho Hp. rewrite (clean_split_passes b i H).
  unfold advisory_count. rewrite Ho, Hp, andb_false_r. reflexivity.
Qed.

Theorem prop_leak_main_advisory_only :
  forall i, split_input_all_clean i = true ->
    i.(prop_stmt_leak) = true -> i.(oversize_band) = false ->
    split_audit_verdict BMain i = SplitPass 1.
Proof.
  intros i H Hp Ho.
  assert (Hcf : split_input_clean_for BMain i = true)
    by (apply main_boundary_all_clean_is_clean_for; exact H).
  rewrite (clean_split_passes BMain i Hcf).
  unfold advisory_count. rewrite Hp, Ho. reflexivity.
Qed.

Theorem both_advisories_counted :
  forall i, split_input_all_clean i = true ->
    i.(oversize_band) = true -> i.(prop_stmt_leak) = true ->
    split_audit_verdict BMain i = SplitPass 2.
Proof.
  intros i H Ho Hp.
  assert (Hcf : split_input_clean_for BMain i = true)
    by (apply main_boundary_all_clean_is_clean_for; exact H).
  rewrite (clean_split_passes BMain i Hcf).
  unfold advisory_count. rewrite Ho, Hp. reflexivity.
Qed.
Print Assumptions content_leaf_not_thin_shell.
Print Assumptions pure_require_forward_is_shell.
Print Assumptions export_chain_to_empty_is_shell.
Print Assumptions legal_export_chain_verdict.
Print Assumptions missing_canonical_is_hard_red.
Print Assumptions deferred_nonempty_is_hard_red.
Print Assumptions canonical_all_present_deferred_empty_is_pass.
Print Assumptions mset_count_pos_in.
Print Assumptions verbatim_equal_not_violation.
Print Assumptions extra_block_is_violation.
Print Assumptions missing_block_is_violation.
Print Assumptions identical_join_passes_verbatim.
Print Assumptions same_layer_edge_present_is_red.
Print Assumptions well_layered_edges_not_inverted.
Print Assumptions size_band_advisory_only_outside.
Print Assumptions size_band_in_inside.
Print Assumptions clean_components_false.
Print Assumptions clean_split_passes.
Print Assumptions clean_never_red.
Print Assumptions oversize_bit_is_inert.
Print Assumptions thin_shell_exact_red.
Print Assumptions missing_canonical_exact_red.
Print Assumptions prop_leak_set_exact_red.
Print Assumptions main_boundary_all_clean_is_clean_for.
Print Assumptions oversize_alone_advisory_one.
Print Assumptions prop_leak_main_advisory_only.
Print Assumptions both_advisories_counted.
