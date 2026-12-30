(* Split conservation, layer order, slim-equiv pin binding, registry/release,
   extraction A-rule cost model, R4 coverage, capture binding, and route-ticket
   authorization composed with route_gate.  Transparent Set functions. *)
From Stdlib Require Import Bool Nat List Arith Lia Extraction.
Import ListNotations.
Require Import joint_heavy_gate.

Fixpoint all_true (l : list bool) : bool :=
  match l with [] => true | x :: xs => x && all_true xs end.

Lemma all_true_in : forall l b, all_true l = true -> In b l -> b = true.
Proof.
  induction l as [|x xs IH]; simpl; intros b H Hin; [contradiction |].
  apply andb_true_iff in H. destruct H as [Hx Hxs].
  destruct Hin as [E | Hin].
  - destruct E. assumption.
  - eapply IH; eauto.
Qed.

Lemma all_true_false_in : forall l, In false l -> all_true l = false.
Proof.
  induction l as [|x xs IH]; simpl; intros H; [contradiction |].
  destruct H as [E | H].
  - subst x. reflexivity.
  - rewrite IH by exact H. destruct x; reflexivity.
Qed.

(* ---------- Strict layer assignment ----------
   Edge (u, v) means u REQUIRES v, so layer(v) < layer(u). *)
Definition layer_of (assign : list (nat * nat)) (v : nat) : nat :=
  match List.find (fun p => Nat.eqb (fst p) v) assign with
  | Some p => snd p
  | None => 0
  end.

Definition assigned_p (assign : list (nat * nat)) (v : nat) : bool :=
  match List.find (fun p => Nat.eqb (fst p) v) assign with
  | Some _ => true | None => false
  end.

Definition valid_layer_assignment (assign : list (nat * nat))
           (edges : list (nat * nat)) : bool :=
  (forallb (fun e => assigned_p assign (fst e) && assigned_p assign (snd e)) edges) &&
  (forallb (fun e => Nat.ltb (layer_of assign (snd e)) (layer_of assign (fst e))) edges).

Theorem valid_layer_assignment_sound : forall assign edges u v,
  valid_layer_assignment assign edges = true ->
  In (u, v) edges ->
  layer_of assign v < layer_of assign u.
Proof.
  intros a es u v H Hin. unfold valid_layer_assignment in H.
  apply andb_true_iff in H. destruct H as [_ Horder].
  rewrite forallb_forall in Horder.
  specialize (Horder (u, v) Hin). cbn in Horder.
  apply Nat.ltb_lt. exact Horder.
Qed.

Theorem valid_layer_assignment_complete_nodes : forall assign edges u v,
  valid_layer_assignment assign edges = true ->
  In (u, v) edges ->
  assigned_p assign u = true /\ assigned_p assign v = true.
Proof.
  intros a es u v H Hin. unfold valid_layer_assignment in H.
  apply andb_true_iff in H. destruct H as [Hall _].
  rewrite forallb_forall in Hall.
  specialize (Hall (u, v) Hin).
  apply andb_true_iff in Hall. destruct Hall as [Ha Hb].
  split; assumption.
Qed.

Example layer_inversion_u0_v1_rejected :
  valid_layer_assignment [(1,0); (2,1)] [(1,2)] = false.
Proof. reflexivity. Qed.

Example layer_u1_v0_accepted :
  valid_layer_assignment [(1,1); (2,0)] [(1,2)] = true.
Proof. reflexivity. Qed.

Example layer_unassigned_node_rejected :
  valid_layer_assignment [(1,1)] [(1,2)] = false.
Proof. reflexivity. Qed.

(* ---------- Multiset and full-vernacular-item conservation ---------- *)
Fixpoint mset_count (b : nat) (l : list nat) : nat :=
  match l with
  | [] => 0
  | x :: t => (if Nat.eqb x b then 1 else 0) + mset_count b t
  end.

Definition msets_equal (a b : list nat) : bool :=
  forallb (fun x => Nat.eqb (mset_count x a) (mset_count x b)) (a ++ b).

Lemma mset_count_pos_in : forall x l, 0 < mset_count x l -> In x l.
Proof.
  induction l as [|y t IH]; intros Hpos.
  - simpl in Hpos. lia.
  - simpl in Hpos. destruct (Nat.eqb y x) eqn:Eyx.
    + apply Nat.eqb_eq in Eyx. left. exact Eyx.
    + simpl in Hpos. right. apply IH. lia.
Qed.

Lemma count_lt_breaks_msets_equal : forall x a b,
  mset_count x b < mset_count x a -> msets_equal a b = false.
Proof.
  intros x a b Hlt. unfold msets_equal.
  destruct (forallb _ _) eqn:Eall; [| reflexivity].
  exfalso.
  assert (Hin : In x (a ++ b)).
  { apply in_or_app. left. apply (mset_count_pos_in x a). lia. }
  rewrite forallb_forall in Eall.
  specialize (Eall x Hin). apply Nat.eqb_eq in Eall. lia.
Qed.

Theorem msets_equal_refl : forall l, msets_equal l l = true.
Proof.
  intros l. unfold msets_equal.
  rewrite forallb_forall. intros x Hin. apply Nat.eqb_refl.
Qed.

Definition split_conserved_v2
  (decl_o decl_l ctx_o ctx_l : list nat) (sections_balanced : bool) : bool :=
  all_true [ msets_equal decl_o decl_l; msets_equal ctx_o ctx_l; sections_balanced ].

Theorem context_count_deficit_breaks_conservation : forall ctx_o ctx_l c d sb,
  mset_count c ctx_l < mset_count c ctx_o ->
  split_conserved_v2 d d ctx_o ctx_l sb = false.
Proof.
  intros ctx_o ctx_l c d sb Hlt. unfold split_conserved_v2.
  apply all_true_false_in. simpl.
  right. left. apply (count_lt_breaks_msets_equal c ctx_o ctx_l Hlt).
Qed.

Theorem decl_count_deficit_breaks_conservation : forall decl_o decl_l c ctx sb,
  mset_count c decl_l < mset_count c decl_o ->
  split_conserved_v2 decl_o decl_l ctx ctx sb = false.
Proof.
  intros decl_o decl_l c ctx sb Hlt. unfold split_conserved_v2.
  apply all_true_false_in. simpl. left.
  apply (count_lt_breaks_msets_equal c decl_o decl_l Hlt).
Qed.

Example old_decl_only_check_misses_context_drop :
  msets_equal [10] [10] = true /\
  split_conserved_v2 [10] [10] [99;98] [] true = false.
Proof. split; reflexivity. Qed.

(* ---------- slim-equiv pin & bridge hash binding ---------- *)
Record slim_in : Set := mkSlimIn {
  pin_sha_expected : bool;
  pin_sha_match : bool;
  bridge_count : nat;
  unhashed_bridges : nat;
  bridge_hash_mismatch : nat;
  stmt_heads_eq : bool;
  bridges_pa_closed : bool;
  mode_forwarded : bool
}.

Definition slim_conditions (s : slim_in) : list bool :=
  [ pin_sha_expected s; pin_sha_match s;
    Nat.eqb (unhashed_bridges s) 0; Nat.eqb (bridge_hash_mismatch s) 0;
    Nat.ltb 0 (bridge_count s); stmt_heads_eq s;
    bridges_pa_closed s; mode_forwarded s ].

Definition slim_equiv_v2_ok (s : slim_in) : bool := all_true (slim_conditions s).

Theorem slim_v2_pin_sha_missing_refuses : forall s,
  pin_sha_expected s = false -> slim_equiv_v2_ok s = false.
Proof.
  intros s H. unfold slim_equiv_v2_ok. apply all_true_false_in.
  unfold slim_conditions. simpl. left. rewrite H. reflexivity.
Qed.

Theorem slim_v2_pin_sha_mismatch_refuses : forall s,
  pin_sha_match s = false -> slim_equiv_v2_ok s = false.
Proof.
  intros s H. unfold slim_equiv_v2_ok. apply all_true_false_in.
  unfold slim_conditions. simpl. right. left. rewrite H. reflexivity.
Qed.

Theorem slim_v2_unhashed_bridge_refuses : forall s,
  unhashed_bridges s <> 0 -> slim_equiv_v2_ok s = false.
Proof.
  intros s H. unfold slim_equiv_v2_ok. apply all_true_false_in.
  unfold slim_conditions. simpl. right. right. left.
  destruct (unhashed_bridges s) eqn:E; [exfalso; apply H; reflexivity | reflexivity].
Qed.

Theorem slim_v2_green_pin_sha_expected : forall s,
  slim_equiv_v2_ok s = true -> pin_sha_expected s = true.
Proof.
  intros s H. apply (all_true_in _ _ H). unfold slim_conditions. simpl. tauto.
Qed.

Theorem slim_v2_green_stmt_heads_preserved : forall s,
  slim_equiv_v2_ok s = true -> stmt_heads_eq s = true.
Proof.
  intros s H. apply (all_true_in _ _ H). unfold slim_conditions. simpl. tauto.
Qed.

(* ---------- Registry migration and Set release verdict ---------- *)
Inductive retire_st : Set := StActive | StFrozen | StRetired.

Record reg_in : Set := mkRegIn {
  status : retire_st;
  orig_in_order : bool;
  orig_in_proj : bool;
  new_all_in_order : bool;
  new_all_in_proj : bool;
  all_bare : bool;
  order_live_vo_eq : bool;
  proj_pair_consistent : bool;
  orig_archived_outside_tree : bool;
  registry_reds_empty : bool;
  hard_reds_empty : bool;
  receipts_present : bool;
  receipts_green : bool;
  consumers_present : bool;
  consumers_valid : bool;
  value_gate_ok : bool;
  receipts_disk_verified : bool;
  consumer_deps_on_leaves_only : bool;
  inflow_requested : bool
}.

Definition orig_out_of_active_build (r : reg_in) : bool :=
  all_true [negb (orig_in_order r); negb (orig_in_proj r)].

Definition status_registry_conditions (r : reg_in) : list bool :=
  match status r with
  | StActive => [false]
  | StFrozen => [orig_out_of_active_build r; new_all_in_order r; new_all_in_proj r]
  | StRetired => [orig_out_of_active_build r; new_all_in_order r; new_all_in_proj r; orig_archived_outside_tree r]
  end.

Definition registry_migration_ok (r : reg_in) : bool :=
  all_true ([all_bare r; order_live_vo_eq r; proj_pair_consistent r;
              registry_reds_empty r] ++ status_registry_conditions r).

Definition split_audit_ok (r : reg_in) : bool := hard_reds_empty r.

Definition inflow_conditions (r : reg_in) : list bool :=
  [ receipts_present r; receipts_green r;
    consumers_present r; consumers_valid r;
    registry_migration_ok r; value_gate_ok r;
    receipts_disk_verified r; consumer_deps_on_leaves_only r ].

Definition ready_for_set_inflow (r : reg_in) : bool :=
  split_audit_ok r && all_true (inflow_conditions r).

Inductive rel_verdict : Set := RelRed | RelAuditPassOnly | RelSetInflowAuthorized.

Definition release_verdict (r : reg_in) : rel_verdict :=
  if negb (split_audit_ok r) then RelRed
  else if negb (ready_for_set_inflow r) then
    (if inflow_requested r then RelRed else RelAuditPassOnly)
  else RelSetInflowAuthorized.

Definition rel_exit_code (v : rel_verdict) : nat :=
  match v with RelRed => 1 | _ => 0 end.

Theorem active_status_never_registry_migrated : forall r,
  status r = StActive -> registry_migration_ok r = false.
Proof.
  intros r H. unfold registry_migration_ok. apply all_true_false_in.
  unfold status_registry_conditions. rewrite H.
  apply in_or_app. right. simpl. left. reflexivity.
Qed.

Theorem frozen_orig_in_order_breaks_inflow : forall r,
  status r = StFrozen -> orig_in_order r = true ->
  ready_for_set_inflow r = false.
Proof.
  intros r Hst Ho.
  assert (Horig : orig_out_of_active_build r = false).
  { unfold orig_out_of_active_build. apply all_true_false_in. simpl.
    left. rewrite Ho. reflexivity. }
  assert (Hrm : registry_migration_ok r = false).
  { unfold registry_migration_ok. apply all_true_false_in.
    apply in_or_app. right. unfold status_registry_conditions. rewrite Hst.
    simpl. left. exact Horig. }
  assert (Hin : all_true (inflow_conditions r) = false).
  { apply all_true_false_in. unfold inflow_conditions. simpl.
    right. right. right. right. left. exact Hrm. }
  unfold ready_for_set_inflow. rewrite Hin. destruct (split_audit_ok r); reflexivity.
Qed.

Theorem inflow_requested_but_not_ready_is_red_exit1 : forall r,
  inflow_requested r = true -> ready_for_set_inflow r = false ->
  release_verdict r = RelRed /\ rel_exit_code (release_verdict r) = 1.
Proof.
  intros r Hq Hn. unfold release_verdict.
  destruct (split_audit_ok r) eqn:Ha.
  - rewrite Hn. cbn [negb]. rewrite Hq. split; reflexivity.
  - split; reflexivity.
Qed.

Theorem audit_pass_only_is_never_set_inflow_authorization : forall r,
  release_verdict r = RelAuditPassOnly -> ready_for_set_inflow r = false.
Proof.
  intros r H. unfold release_verdict in H.
  destruct (split_audit_ok r); [| discriminate H].
  destruct (ready_for_set_inflow r) eqn:Hn; [| reflexivity].
  simpl in H. discriminate H.
Qed.

Theorem set_inflow_authorized_requires_value_gate : forall r,
  release_verdict r = RelSetInflowAuthorized -> value_gate_ok r = true.
Proof.
  intros r H. unfold release_verdict in H.
  destruct (split_audit_ok r); simpl in H; [| discriminate H].
  destruct (ready_for_set_inflow r) eqn:Hr; simpl in H;
    [| destruct (inflow_requested r); discriminate H].
  unfold ready_for_set_inflow in Hr.
  apply andb_true_iff in Hr. destruct Hr as [_ HAll].
  apply (all_true_in _ _ HAll). unfold inflow_conditions. simpl. tauto.
Qed.

Theorem set_inflow_authorized_requires_registry_migration : forall r,
  release_verdict r = RelSetInflowAuthorized -> registry_migration_ok r = true.
Proof.
  intros r H. unfold release_verdict in H.
  destruct (split_audit_ok r); simpl in H; [| discriminate H].
  destruct (ready_for_set_inflow r) eqn:Hr; simpl in H;
    [| destruct (inflow_requested r); discriminate H].
  unfold ready_for_set_inflow in Hr.
  apply andb_true_iff in Hr. destruct Hr as [_ HAll].
  apply (all_true_in _ _ HAll). unfold inflow_conditions. simpl. tauto.
Qed.

(* ---------- Extraction traversal cost and A-rule necessity ---------- *)
Record const_info : Set := mkConstInfo {
  is_proof_const : bool;
  body_transparent : bool;
  stmt_nodes : nat;
  body_nodes : nat
}.

Definition listed_const_cost (c : const_info) : nat :=
  stmt_nodes c + (if body_transparent c then body_nodes c else 0).

Fixpoint extract_list_cost (l : list const_info) : nat :=
  match l with [] => 0 | c :: r => listed_const_cost c + extract_list_cost r end.

Definition filter_program_consts (l : list const_info) : list const_info :=
  List.filter (fun c => negb (is_proof_const c)) l.

Theorem qed_alone_keeps_full_statement_cost : forall s b,
  listed_const_cost (mkConstInfo true false s b) = s.
Proof. intros s b. unfold listed_const_cost. cbn. lia. Qed.

Theorem qed_saves_body_only_not_statement : forall s b,
  listed_const_cost (mkConstInfo true true s b) =
  listed_const_cost (mkConstInfo true false s b) + b.
Proof. intros s b. unfold listed_const_cost. cbn. lia. Qed.

Theorem a_rule_removes_single_proof_const_all_cost : forall s b,
  extract_list_cost (filter_program_consts [mkConstInfo true false s b]) = 0.
Proof. intros. reflexivity. Qed.

Theorem program_consts_kept_by_a_rule : forall l c,
  is_proof_const c = false -> In c l -> In c (filter_program_consts l).
Proof.
  intros l c Hp Hin. unfold filter_program_consts.
  apply List.filter_In. split; [exact Hin | rewrite Hp; reflexivity].
Qed.

Theorem proof_consts_excluded_by_a_rule : forall l c,
  In c (filter_program_consts l) -> is_proof_const c = false.
Proof.
  intros l c Hin. unfold filter_program_consts in Hin.
  apply List.filter_In in Hin. destruct Hin as [_ Hf].
  apply negb_true_iff. exact Hf.
Qed.

(* ---------- R4 module-to-extracted-stem bijection coverage ---------- *)
Fixpoint mem_nat (x : nat) (l : list nat) : bool :=
  match l with [] => false | y :: r => Nat.eqb x y || mem_nat x r end.

Lemma mem_nat_true_iff : forall x l, mem_nat x l = true <-> In x l.
Proof.
  intros x l. induction l as [|y r IH]; simpl; split.
  - intro H. discriminate H.
  - intro H. contradiction H.
  - intro H. apply orb_true_iff in H. destruct H as [E | E].
    + apply Nat.eqb_eq in E. subst. left. reflexivity.
    + right. apply IH. exact E.
  - intro H. apply orb_true_iff. destruct H as [E | E].
    + subst. left. apply Nat.eqb_refl.
    + right. apply IH. exact E.
Qed.

Definition module_coverage_ok (v_ids ext_ids : list nat) : bool :=
  (forallb (fun m => mem_nat m ext_ids) v_ids) &&
  (forallb (fun m => mem_nat m v_ids) ext_ids).

Theorem module_coverage_sound : forall v e,
  module_coverage_ok v e = true ->
  (forall m, In m v -> In m e) /\ (forall m, In m e -> In m v).
Proof.
  intros v e H. unfold module_coverage_ok in H.
  apply andb_true_iff in H. destruct H as [H1 H2].
  rewrite forallb_forall in H1, H2. split.
  - intros m Hm. apply mem_nat_true_iff. specialize (H1 m Hm). exact H1.
  - intros m Hm. apply mem_nat_true_iff. specialize (H2 m Hm). exact H2.
Qed.

Theorem uncovered_model_module_refuses_r4 : forall v e m,
  In m v -> mem_nat m e = false -> module_coverage_ok v e = false.
Proof.
  intros v e m Hin Hm. unfold module_coverage_ok.
  destruct (forallb (fun x => mem_nat x e) v) eqn:Ef; [| reflexivity].
  exfalso. rewrite forallb_forall in Ef.
  specialize (Ef m Hin). rewrite Hm in Ef. discriminate Ef.
Qed.

(* ---------- Bridge capture binding (N-3 stale snapshot fix) ---------- *)
Record bridge_in : Set := mkBridgeIn {
  b_model_sha_match : bool;
  b_capture_sha_match : bool;
  b_capture_supplied : bool;
  b_vectors_expected : nat;
  b_vectors_matched : nat
}.

Definition bridge_conditions (b : bridge_in) : list bool :=
  [ b_model_sha_match b; b_capture_sha_match b; b_capture_supplied b;
    Nat.ltb 0 (b_vectors_expected b);
    Nat.eqb (b_vectors_expected b) (b_vectors_matched b) ].

Definition bridge_capture_ok (b : bridge_in) : bool := all_true (bridge_conditions b).

Theorem stale_capture_never_bridge_green : forall b,
  b_capture_sha_match b = false -> bridge_capture_ok b = false.
Proof.
  intros b H. unfold bridge_capture_ok. apply all_true_false_in.
  unfold bridge_conditions. simpl. right. left. rewrite H. reflexivity.
Qed.

Theorem missing_capture_arg_never_bridge_green : forall b,
  b_capture_supplied b = false -> bridge_capture_ok b = false.
Proof.
  intros b H. unfold bridge_capture_ok. apply all_true_false_in.
  unfold bridge_conditions. simpl. right. right. left. rewrite H. reflexivity.
Qed.

Theorem zero_vector_bridge_never_green : forall b,
  b_vectors_expected b = 0 -> bridge_capture_ok b = false.
Proof.
  intros b H. unfold bridge_capture_ok. apply all_true_false_in.
  unfold bridge_conditions. simpl. right. right. right. left.
  rewrite H. reflexivity.
Qed.

(* ---------- Route ticket composed with route_gate (self-mint fix) ---------- *)
Inductive gate_class : Set := GC_Leafify | GC_ExtractFilterA | GC_PrintPrune | GC_LetShare | GC_DualFace | GC_VerifyFour.

Definition allows_gate_class (d : disposition) (g : gate_class) : bool :=
  match g with
  | GC_VerifyFour =>
      match d with R_RefuseUsage | R_RefuseN0 => false | _ => true end
  | GC_Leafify => match d with R_LeafifySplit => true | _ => false end
  | GC_ExtractFilterA => match d with R_ExtractFilterA => true | _ => false end
  | GC_PrintPrune => match d with R_PrintBlockPrune => true | _ => false end
  | GC_LetShare => match d with R_LetShareBridge => true | _ => false end
  | GC_DualFace => match d with R_DualFaceLocal => true | _ => false end
  end.

Lemma allows_leafify_class_implies_leafify_disp : forall d,
  allows_gate_class d GC_Leafify = true -> d = R_LeafifySplit.
Proof. intros d H. destruct d; simpl in H; try discriminate H; reflexivity. Qed.

Definition disposition_tag (d : disposition) : nat :=
  match d with
  | R_RefuseUsage => 0 | R_RefuseN0 => 1
  | R_ExtractFilterA => 2 | R_PrintBlockPrune => 3 | R_ExplosionInvestigate => 4
  | R_GreenFreeze => 5 | R_DetRecompileOnly => 6
  | R_DetourLayerZ => 7 | R_OwnerLayerRecipe => 8
  | R_AlgoSwitch => 9 | R_NoCutpointNoSplit => 10
  | R_LetShareBridge => 11 | R_LetShareBridgeGuardFix => 12
  | R_DualFaceLocal => 13 | R_LeafifySplit => 14 | R_SplitSpecIncomplete => 15
  | R_OwnerRecipeRequired => 16 | R_NormalGate => 17
  end.

Lemma disposition_tag_inj : forall a b, disposition_tag a = disposition_tag b -> a = b.
Proof.
  intros a b H. destruct a, b; simpl in H; try discriminate H; reflexivity.
Qed.

Definition disposition_eqb (a b : disposition) : bool :=
  Nat.eqb (disposition_tag a) (disposition_tag b).

Lemma disposition_eqb_true_iff : forall a b, disposition_eqb a b = true <-> a = b.
Proof.
  intros a b. unfold disposition_eqb. split.
  - intro H. apply Nat.eqb_eq in H. apply (disposition_tag_inj a b H).
  - intro H. subst b. apply Nat.eqb_refl.
Qed.

Record ticket_in : Set := mkTicketIn {
  claimed : disposition;
  obs_json_sha_match : bool;
  target_bytes_sha_match : bool;
  model_md5_match : bool;
  explicit_obs_sha_field_consistent : bool
}.

Definition ticket_conditions (o : route_in) (t : ticket_in) (g : gate_class) : list bool :=
  [ model_md5_match t; obs_json_sha_match t; target_bytes_sha_match t;
    explicit_obs_sha_field_consistent t;
    disposition_eqb (route_gate o) (claimed t);
    allows_gate_class (claimed t) g ].

Definition ticket_allows_gate (o : route_in) (t : ticket_in) (g : gate_class) : bool :=
  all_true (ticket_conditions o t g).

Theorem ticket_model_md5_wrong_never_allows : forall o t g,
  model_md5_match t = false -> ticket_allows_gate o t g = false.
Proof.
  intros o t g H. unfold ticket_allows_gate. apply all_true_false_in.
  unfold ticket_conditions. simpl. left. rewrite H. reflexivity.
Qed.

Theorem ticket_explicit_obs_sha_inconsistent_never_allows : forall o t g,
  explicit_obs_sha_field_consistent t = false -> ticket_allows_gate o t g = false.
Proof.
  intros o t g H. unfold ticket_allows_gate. apply all_true_false_in.
  unfold ticket_conditions. simpl.
  right. right. right. left. rewrite H. reflexivity.
Qed.

Theorem ticket_self_mint_disagreeing_route_never_allows : forall o t g,
  claimed t <> route_gate o -> ticket_allows_gate o t g = false.
Proof.
  intros o t g Hneq. unfold ticket_allows_gate. apply all_true_false_in.
  unfold ticket_conditions. simpl.
  right. right. right. right. left.
  destruct (disposition_eqb (route_gate o) (claimed t)) eqn:Ed; [| reflexivity].
  apply disposition_eqb_true_iff in Ed. exfalso. apply Hneq. symmetry. exact Ed.
Qed.

Theorem ticket_allows_leafify_sound : forall o t,
  ticket_allows_gate o t GC_Leafify = true -> route_gate o = R_LeafifySplit.
Proof.
  intros o t H. unfold ticket_allows_gate in H.
  assert (Hd : disposition_eqb (route_gate o) (claimed t) = true).
  { apply (all_true_in _ _ H). unfold ticket_conditions. simpl. tauto. }
  assert (Hg : allows_gate_class (claimed t) GC_Leafify = true).
  { apply (all_true_in _ _ H). unfold ticket_conditions. simpl. tauto. }
  apply disposition_eqb_true_iff in Hd.
  apply allows_leafify_class_implies_leafify_disp in Hg.
  rewrite Hg in Hd. exact Hd.
Qed.

Theorem leafify_ticket_end_to_end_example : forall o t,
  claimed t = R_LeafifySplit -> route_gate o = R_NormalGate ->
  ticket_allows_gate o t GC_Leafify = false.
Proof.
  intros o t Hc Hr. apply ticket_self_mint_disagreeing_route_never_allows.
  rewrite Hc, Hr. discriminate.
Qed.

Print Assumptions valid_layer_assignment_sound.
Print Assumptions context_count_deficit_breaks_conservation.
Print Assumptions slim_v2_unhashed_bridge_refuses.
Print Assumptions slim_v2_green_stmt_heads_preserved.
Print Assumptions frozen_orig_in_order_breaks_inflow.
Print Assumptions inflow_requested_but_not_ready_is_red_exit1.
Theorem inflow_green_requires_disk_receipts_and_leaf_deps : forall r,
  ready_for_set_inflow r = true ->
  receipts_disk_verified r = true /\ consumer_deps_on_leaves_only r = true.
Proof.
  intros r H. unfold ready_for_set_inflow in H.
  apply andb_true_iff in H. destruct H as [_ HAll]. split.
  - apply (all_true_in _ _ HAll). unfold inflow_conditions. simpl. tauto.
  - apply (all_true_in _ _ HAll). unfold inflow_conditions. simpl. tauto.
Qed.

Print Assumptions set_inflow_authorized_requires_value_gate.
Print Assumptions inflow_green_requires_disk_receipts_and_leaf_deps.
Print Assumptions qed_saves_body_only_not_statement.
Print Assumptions program_consts_kept_by_a_rule.
Print Assumptions module_coverage_sound.
Print Assumptions uncovered_model_module_refuses_r4.
Print Assumptions zero_vector_bridge_never_green.
Print Assumptions ticket_self_mint_disagreeing_route_never_allows.
Print Assumptions ticket_allows_leafify_sound.

Extraction Language OCaml.
Extraction "split_release_gate.ml"
  valid_layer_assignment split_conserved_v2 slim_equiv_v2_ok
  registry_migration_ok ready_for_set_inflow release_verdict rel_exit_code
  filter_program_consts extract_list_cost module_coverage_ok bridge_capture_ok
  allows_gate_class disposition_tag ticket_allows_gate.

