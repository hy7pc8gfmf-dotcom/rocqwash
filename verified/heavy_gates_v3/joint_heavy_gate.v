(* Unified joint heavy disposition, repair discipline, dispatch preflight,
   cache conservation and evidence-tier gates. Transparent Set functions. *)
From Stdlib Require Import Bool Nat List Arith Lia Extraction.
Import ListNotations.

Inductive provenance : Set := PcClean | PcQueued | PcEstimated | PcMissing.

Definition time_flag (tp : provenance) (elapsed_over : bool) : bool :=
  match tp with PcClean => elapsed_over | _ => false end.

Theorem queued_or_estimated_never_time_flags : forall tp e,
  tp <> PcClean -> time_flag tp e = false.
Proof. intros [] e H; simpl; try reflexivity; exfalso; apply H; reflexivity. Qed.

(* Heavy observation / joint route record. KB thresholds are measured by the
   collector into scale_cand/scale_conf; time_flag consumes provenance here,
   NOT inside a caller-prepared boolean. *)
Record route_in : Set := mkRouteIn {
  boundary_ok : bool;
  n0_ok : bool;
  mono_minutes_over10 : bool;
  tp : provenance;
  size_cand : bool;
  size_conf : bool;
  depth_c : bool;
  relay_gen3 : bool;
  output_overrun : bool;
  zombie_c : bool;
  session_res_c : bool;
  wall_gen : nat;
  timeout_ge240 : bool;
  stderr_zero : bool;
  driver_proof_const : bool;
  tail_print_block : bool;
  leaf_fresh_green : bool;
  owner_content_auth : bool;
  source_stale : bool;
  single_thm : bool;
  zero_req_edges : bool;
  single_expr_compute : bool;
  no_map_inner_recompute : bool;
  algo_dominant : bool;
  algo_switch_feasible : bool;
  five_dim_red : bool;
  map_recompute : bool;
  let_spec_no_vm : bool;
  let_cb_branch_ok : bool;
  stmt_heads_preserved : bool;
  spec_basis_checked : bool;
  deviation_note_en : bool;
  open_math_gap : bool;
  recipe_complete : bool;
  cutpoint_ok : bool;
  split_spec_forwarded_ok : bool
}.

Definition count7 (a b c d e f g : bool) : nat :=
  (if a then 1 else 0) + (if b then 1 else 0) + (if c then 1 else 0)
  + (if d then 1 else 0) + (if e then 1 else 0) + (if f then 1 else 0)
  + (if g then 1 else 0).

(* Seven compile/resource criteria fold; statement-shape wall is NOT folded
   into Leafify eligibility -- it has its own detour branch upstream. *)
Definition heavy_confirm_internal (o : route_in) : bool :=
  size_conf o ||
  Nat.leb 2 (count7 (size_cand o)
                     (time_flag (tp o) (mono_minutes_over10 o))
                     (depth_c o) (relay_gen3 o) (output_overrun o)
                     (zombie_c o) (session_res_c o)).

Definition no_cutpoint_hold (o : route_in) : bool :=
  single_thm o && zero_req_edges o && single_expr_compute o && no_map_inner_recompute o.

Definition let_share_safe (o : route_in) : bool :=
  let_spec_no_vm o && let_cb_branch_ok o && stmt_heads_preserved o.

Inductive disposition : Set :=
  | R_RefuseUsage | R_RefuseN0
  | R_ExtractFilterA | R_PrintBlockPrune | R_ExplosionInvestigate
  | R_GreenFreeze | R_DetRecompileOnly
  | R_DetourLayerZ | R_OwnerLayerRecipe
  | R_AlgoSwitch | R_NoCutpointNoSplit
  | R_LetShareBridge | R_LetShareBridgeGuardFix
  | R_DualFaceLocal | R_LeafifySplit | R_SplitSpecIncomplete
  | R_OwnerRecipeRequired | R_NormalGate.

Definition route_gate (o : route_in) : disposition :=
  if negb (boundary_ok o) then R_RefuseUsage
  else if negb (n0_ok o) then R_RefuseN0
  else if timeout_ge240 o then
    if driver_proof_const o then R_ExtractFilterA
    else if tail_print_block o then R_PrintBlockPrune
    else if stderr_zero o then R_ExplosionInvestigate
    else R_ExplosionInvestigate
  else if leaf_fresh_green o && negb (owner_content_auth o) then R_GreenFreeze
  else if source_stale o && negb (owner_content_auth o) then R_DetRecompileOnly
  else if Nat.leb 2 (wall_gen o) then
    if spec_basis_checked o && deviation_note_en o
    then R_DetourLayerZ else R_OwnerLayerRecipe
  else if algo_dominant o && algo_switch_feasible o then R_AlgoSwitch
  else if no_cutpoint_hold o then R_NoCutpointNoSplit
  else if map_recompute o then
    if let_share_safe o then R_LetShareBridge else R_LetShareBridgeGuardFix
  else if five_dim_red o then R_DualFaceLocal
  else if heavy_confirm_internal o then
    if negb (cutpoint_ok o) then R_NoCutpointNoSplit
    else if open_math_gap o && negb (recipe_complete o) then R_OwnerRecipeRequired
    else if negb (split_spec_forwarded_ok o) then R_SplitSpecIncomplete
    else R_LeafifySplit
  else if open_math_gap o && negb (recipe_complete o) then R_OwnerRecipeRequired
  else R_NormalGate.

Theorem time_gate_embedded_in_heavy_confirm : forall o,
  tp o <> PcClean -> time_flag (tp o) (mono_minutes_over10 o) = false.
Proof. intros o H. apply queued_or_estimated_never_time_flags. exact H. Qed.

Theorem wall_ge2_never_leafify : forall o,
  boundary_ok o = true -> n0_ok o = true ->
  timeout_ge240 o = false ->
  (leaf_fresh_green o && negb (owner_content_auth o)) = false ->
  (source_stale o && negb (owner_content_auth o)) = false ->
  Nat.leb 2 (wall_gen o) = true ->
  (route_gate o = R_DetourLayerZ \/ route_gate o = R_OwnerLayerRecipe) /\
  route_gate o <> R_LeafifySplit.
Proof.
  intros o Hb Hn Ht Hg Hs Hw. unfold route_gate.
  rewrite Hb, Hn, Ht, Hg, Hs, Hw. cbn [negb].
  destruct (spec_basis_checked o && deviation_note_en o); simpl.
  - split; [left; reflexivity | discriminate].
  - split; [right; reflexivity | discriminate].
Qed.

Theorem no_cutpoint_never_leafify_or_letshare : forall o,
  boundary_ok o = true -> n0_ok o = true ->
  timeout_ge240 o = false ->
  (leaf_fresh_green o && negb (owner_content_auth o)) = false ->
  (source_stale o && negb (owner_content_auth o)) = false ->
  Nat.leb 2 (wall_gen o) = false ->
  (algo_dominant o && algo_switch_feasible o) = false ->
  no_cutpoint_hold o = true ->
  route_gate o = R_NoCutpointNoSplit /\
  route_gate o <> R_LeafifySplit /\ route_gate o <> R_LetShareBridge.
Proof.
  intros o Hb Hn Ht Hg Hs Hw Ha Hnc. unfold route_gate.
  rewrite Hb, Hn, Ht, Hg, Hs, Hw, Ha, Hnc. cbn [negb].
  split; [reflexivity | split; discriminate].
Qed.

Theorem let_spec_vm_forbids_letshare : forall o,
  boundary_ok o = true -> n0_ok o = true ->
  timeout_ge240 o = false ->
  (leaf_fresh_green o && negb (owner_content_auth o)) = false ->
  (source_stale o && negb (owner_content_auth o)) = false ->
  Nat.leb 2 (wall_gen o) = false ->
  (algo_dominant o && algo_switch_feasible o) = false ->
  no_cutpoint_hold o = false -> map_recompute o = true ->
  let_spec_no_vm o = false ->
  route_gate o = R_LetShareBridgeGuardFix /\ route_gate o <> R_LetShareBridge.
Proof.
  intros o Hb Hn Ht Hg Hs Hw Ha Hnc Hm Hv. unfold route_gate.
  rewrite Hb, Hn, Ht, Hg, Hs, Hw, Ha, Hnc, Hm. cbn [negb].
  unfold let_share_safe. rewrite Hv. cbn [andb].
  split; [reflexivity | discriminate].
Qed.

(* Constructive refutation of provenance-invariance once the time gate is
   correctly folded inside the decision function: two observations differing
   ONLY in tp must receive different dispositions when time is the second
   criterion (here size_cand=true + mono_minutes_over10=true). *)
Definition sample_base : route_in :=
  mkRouteIn true true true PcClean true false false false false false false
    0 false false false false false false false
    true false true false
    false false false false
    true true true
    true true false true true true.

Example sample_clean_routes_leafify : route_gate sample_base = R_LeafifySplit.
Proof. reflexivity. Qed.

Definition with_tp (p : provenance) (o : route_in) : route_in :=
  mkRouteIn (boundary_ok o) (n0_ok o) (mono_minutes_over10 o) p
    (size_cand o) (size_conf o) (depth_c o) (relay_gen3 o) (output_overrun o)
    (zombie_c o) (session_res_c o) (wall_gen o) (timeout_ge240 o)
    (stderr_zero o) (driver_proof_const o) (tail_print_block o)
    (leaf_fresh_green o) (owner_content_auth o) (source_stale o)
    (single_thm o) (zero_req_edges o) (single_expr_compute o)
    (no_map_inner_recompute o) (algo_dominant o) (algo_switch_feasible o)
    (five_dim_red o) (map_recompute o) (let_spec_no_vm o) (let_cb_branch_ok o)
    (stmt_heads_preserved o) (spec_basis_checked o) (deviation_note_en o)
    (open_math_gap o) (recipe_complete o) (cutpoint_ok o) (split_spec_forwarded_ok o).

Definition sample_queued : route_in := with_tp PcQueued sample_base.

Example sample_queued_routes_normal : route_gate sample_queued = R_NormalGate.
Proof. reflexivity. Qed.

Theorem provenance_changes_joint_decision :
  route_gate sample_base <> route_gate sample_queued.
Proof. rewrite sample_clean_routes_leafify, sample_queued_routes_normal. discriminate. Qed.

(* Execution-level preconditions for A-rule filter, Print prune and let-share. *)
Definition a_rule_exec_ok (program_preserved exclusions_logged driver_hash_bound : bool) : bool :=
  program_preserved && exclusions_logged && driver_hash_bound.

Definition print_prune_exec_ok (consumers_clearance decl_mset_preserved print_outside_proof : bool) : bool :=
  consumers_clearance && decl_mset_preserved && print_outside_proof.

Theorem a_rule_exec_requires_program_preserved : forall e d,
  a_rule_exec_ok false e d = false.
Proof. reflexivity. Qed.

Theorem print_prune_without_consumer_clearance_never_exec : forall d p,
  print_prune_exec_ok false d p = false.
Proof. reflexivity. Qed.

Theorem print_prune_with_decl_change_never_exec : forall c p,
  print_prune_exec_ok c false p = false.
Proof. intros [] p; reflexivity. Qed.

(* Red-leaf repair gate with liveness, green-freeze, valve and round cap. *)
Inductive rl_act : Set :=
  | RL_ReadOnlyGreen | RL_DetRecompileStale | RL_NotDeadStillCompiling
  | RL_StalledDoubleCheck | RL_DetourLayerZ | RL_OwnerRecipeRequired
  | RL_ReportThreeRequired | RL_EscalateOwner | RL_ReSplitLoad
  | RL_OwnerRecipeCast | RL_PaceCapOneRound.

(* Named small helpers so the iff statement is exact and clean. *)
Definition fcap_ok (fail_streak : nat) : bool := negb (Nat.leb 2 fail_streak).
Definition rcap_ok (round_no : nat) (same_tactic new_evidence : bool) : bool :=
  if Nat.leb 3 round_no then if same_tactic then new_evidence else true else true.

Definition retry_token_ok
  (three_ok : bool) (fail_streak round_no : nat) (same_tactic new_evidence : bool) : bool :=
  three_ok && fcap_ok fail_streak && rcap_ok round_no same_tactic new_evidence.

Theorem retry_token_sound : forall t f r st ne,
  retry_token_ok t f r st ne = true ->
  t = true /\ fcap_ok f = true /\ rcap_ok r st ne = true.
Proof.
  intros t f r st ne H. unfold retry_token_ok in H.
  apply andb_true_iff in H. destruct H as [H12 H3].
  apply andb_true_iff in H12. destruct H12 as [H1 H2].
  repeat split; assumption.
Qed.

Theorem two_consecutive_failures_never_pace_retry : forall t r st ne,
  retry_token_ok t 2 r st ne = false.
Proof. intros t r st ne. destruct t; reflexivity. Qed.

Theorem round3_same_tactic_no_new_ev_never_retry : forall t f,
  retry_token_ok t f 3 true false = false.
Proof.
  intros t f. assert (Hrc : rcap_ok 3 true false = false) by reflexivity.
  unfold retry_token_ok. rewrite Hrc. destruct (t && fcap_ok f); reflexivity.
Qed.

Theorem retry_token_never_without_three_ok : forall f r st ne,
  retry_token_ok false f r st ne = false.
Proof. intros f r st ne. reflexivity. Qed.

Record rl_in : Set := mkRLIn {
  rl_leaf_green : bool;
  rl_owner_auth : bool;
  rl_stale : bool;
  rl_cpu_progress : bool;
  rl_log_fresh : bool;
  rl_stderr_error : bool;
  rl_wall_gen : nat;
  rl_recipe : bool;
  rl_three_ok : bool;
  rl_fail_streak : nat;
  rl_round : nat;
  rl_same_tac : bool;
  rl_new_ev : bool;
  rl_load_concentrated : bool;
  rl_triage_exhausted : bool
}.

Definition red_leaf_gate (r : rl_in) : rl_act :=
  if rl_leaf_green r && negb (rl_owner_auth r) then RL_ReadOnlyGreen
  else if rl_stale r then RL_DetRecompileStale
  else if rl_stderr_error r then
    (if Nat.leb 2 (rl_wall_gen r) then (if rl_recipe r then RL_DetourLayerZ else RL_OwnerRecipeRequired)
     else if rl_load_concentrated r then RL_ReSplitLoad
     else if negb (rl_three_ok r) then RL_ReportThreeRequired
     else if negb (retry_token_ok true (rl_fail_streak r) (rl_round r) (rl_same_tac r) (rl_new_ev r)) then RL_EscalateOwner
     else if rl_triage_exhausted r then (if rl_recipe r then RL_OwnerRecipeCast else RL_OwnerRecipeRequired)
     else RL_PaceCapOneRound)
  else if rl_cpu_progress r then RL_NotDeadStillCompiling
  else if rl_log_fresh r then RL_StalledDoubleCheck
  else RL_StalledDoubleCheck.

Theorem green_leaf_without_owner_auth_never_repaired : forall r,
  rl_leaf_green r = true -> rl_owner_auth r = false ->
  red_leaf_gate r = RL_ReadOnlyGreen.
Proof. intros r Hg Ha. unfold red_leaf_gate. rewrite Hg, Ha. reflexivity. Qed.

Theorem stale_leaf_never_dispatched_to_agent : forall r,
  (rl_leaf_green r && negb (rl_owner_auth r)) = false ->
  rl_stale r = true ->
  red_leaf_gate r = RL_DetRecompileStale.
Proof. intros r Hg Hs. unfold red_leaf_gate. rewrite Hg, Hs. reflexivity. Qed.

Theorem silent_but_cpu_progressing_never_declared_dead : forall r,
  (rl_leaf_green r && negb (rl_owner_auth r)) = false ->
  rl_stale r = false -> rl_stderr_error r = false ->
  rl_cpu_progress r = true ->
  red_leaf_gate r = RL_NotDeadStillCompiling.
Proof. intros r Hg Hs He Hc. unfold red_leaf_gate. rewrite Hg, Hs, He, Hc. reflexivity. Qed.

(* Step-0 four-part preflight bound to measured disk hashes. *)
Definition step0_gate
  (skill_loaded skills_md5_match cards_read cards_count_ge2 public_doc_md5_match
   typed_fields_nonempty decl_line_present : bool) : bool :=
  skill_loaded && skills_md5_match && cards_read && cards_count_ge2
  && public_doc_md5_match && typed_fields_nonempty && decl_line_present.

Theorem step0_true_iff_all_seven : forall a b c d e f g,
  step0_gate a b c d e f g = true <->
  a = true /\ b = true /\ c = true /\ d = true /\ e = true /\ f = true /\ g = true.
Proof.
  intros a b c d e f g. unfold step0_gate.
  destruct a, b, c, d, e, f, g; simpl; split; intro H;
    try discriminate H;
    try (repeat split; reflexivity);
    (repeat match goal with h : _ /\ _ |- _ => destruct h end; repeat split; assumption).
Qed.

Theorem self_declared_read_without_disk_hash_match_refused : forall loaded b2 b3 b4 b5 b6,
  step0_gate loaded false b2 b3 b4 b5 b6 = false.
Proof. intros. unfold step0_gate. destruct loaded; reflexivity. Qed.

(* Amend cache: ask list items are SHA-256-derived nat tags of exact ask bytes.
   persona hash is a parameter of the wrapper but never enters the key. *)
Fixpoint prefix_eqb (old new : list nat) : bool :=
  match old, new with
  | [], _ => true
  | _, [] => false
  | x :: xs, y :: ys => Nat.eqb x y && prefix_eqb xs ys
  end.

Definition amend_cache_key (asks : list nat) (persona_tag : nat) : list nat := asks.

Definition cache_prefix_intact (old_asks new_asks : list nat) : bool :=
  prefix_eqb old_asks new_asks.

Theorem persona_change_preserves_cache_key : forall asks p1 p2,
  amend_cache_key asks p1 = amend_cache_key asks p2.
Proof. reflexivity. Qed.

Theorem append_only_preserves_prefix : forall old extra,
  cache_prefix_intact old (old ++ extra) = true.
Proof.
  intros old extra. induction old as [|x xs IH]; simpl; auto.
  rewrite Nat.eqb_refl. exact IH.
Qed.

Example middle_insert_breaks_cache : cache_prefix_intact [1;2;3] [1;9;2;3] = false.
Proof. reflexivity. Qed.

(* E-EXT-PI22 and numeric-exponent typed slots + finite-search honesty boundary. *)
Inductive exponent_kind : Set := DeltaExponent | TotalExponent.

Definition effective_exponent (k : exponent_kind) (v : nat) : nat :=
  match k with DeltaExponent => 2 + v | TotalExponent => v end.

Example string_six_ambiguity_eliminated :
  effective_exponent DeltaExponent 6 = 8 /\ effective_exponent TotalExponent 6 = 6.
Proof. split; reflexivity. Qed.

Definition budget_gate (fuel n0 : nat) (dom_input_verified : bool) : bool :=
  dom_input_verified && (n0 <=? fuel).

Theorem budget_gate_green_implies_within_fuel : forall f n d,
  budget_gate f n d = true -> Nat.le n f.
Proof.
  intros f n d H. unfold budget_gate in H. apply andb_true_iff in H.
  destruct H as [_ Hle]. apply Nat.leb_le. exact Hle.
Qed.

Inductive evidence_tier : Set :=
  | EvKernelTheorem | EvCoqInstance | EvPythonFiniteBite | EvExternalNonEffective.

Definition universal_claim_ok (ev : evidence_tier) (pa_closed kernel_checked stmt_exact : bool) : bool :=
  match ev with
  | EvKernelTheorem => pa_closed && kernel_checked && stmt_exact
  | _ => false
  end.

Theorem finite_bite_never_universal_proof : forall p k s,
  universal_claim_ok EvPythonFiniteBite p k s = false.
Proof. reflexivity. Qed.

Theorem non_effective_external_threshold_never_uniform_bound : forall p k s,
  universal_claim_ok EvExternalNonEffective p k s = false.
Proof. reflexivity. Qed.

Theorem kernel_claim_requires_exact_stmt : forall p k,
  universal_claim_ok EvKernelTheorem p k false = false.
Proof. intros. destruct p, k; reflexivity. Qed.

Print Assumptions queued_or_estimated_never_time_flags.
Print Assumptions wall_ge2_never_leafify.
Print Assumptions no_cutpoint_never_leafify_or_letshare.
Print Assumptions let_spec_vm_forbids_letshare.
Print Assumptions provenance_changes_joint_decision.
Print Assumptions retry_token_sound.
Print Assumptions green_leaf_without_owner_auth_never_repaired.
Print Assumptions step0_true_iff_all_seven.
Print Assumptions append_only_preserves_prefix.
Print Assumptions budget_gate_green_implies_within_fuel.

Extraction Language OCaml.
Extraction "joint_heavy_gate.ml"
  route_gate red_leaf_gate retry_token_ok
  step0_gate cache_prefix_intact amend_cache_key
  a_rule_exec_ok print_prune_exec_ok effective_exponent budget_gate universal_claim_ok.
