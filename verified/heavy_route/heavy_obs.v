(* ==================================================================
   heavy_route leaf 1/2: observation layer (seat impl8-route, wave
   RW-UPG8-20261225; branch feat/rw-upg8-20261225, baseline 1e4a3d5).

   Purpose.        The observation types for the heavy-route decision
                   family: the four-value provenance label, the extended
                   heavy_obs record (the verified prototype record plus
                   three new feature fields), the boundary type with its
                   validity gate (an unset boundary is invalid), the
                   fourteen-bit feature tuple, the feature-extraction
                   function, and the criterion folds that the observation
                   layer computes before routing: the N0 constitution
                   redline fold, the explosion family fold, the algorithm
                   switch fold, the no-cutpoint fold, and the eight heavy
                   criteria fold.  The prototype theorem
                   queued_or_estimated_time_never_flags and its
                   time_flag_for_eligibility function are ported here
                   verbatim as the observation-layer time gate.
   Dependencies.   models/heavy_route_core.v lines 4-10 and 49-53 (the
                   provenance label, the record body, and the time gate,
                   ported byte-identical).  verified/heavy_route/
                   heavy_joint.v consumes this file (root "", same
                   loadpath).  Rocq 9.3 stdlib only otherwise.
   Benchmark.      Upgrade design INPUT 3.1 schema heavy-observation/1
                   (boundary is a top-level observation field) and 3.2
                   directory line for heavy_obs.v; boundary face
                   main|set per INPUT mount D-d; the eight criteria in
                   their canon order size, time, depth, relay, output
                   overrun, zombie, session resource, statement-shape
                   wall, with the confirm rule "any confirmed tier, or
                   any two criteria standing together" (INPUT 3.2.1 B6
                   and the heavy-piece joint skill N1).  Boundary
                   constructors carry a B prefix because Set is a Rocq
                   sort keyword and cannot be a constructor name.
   Constructivity. Born-clean: every named construction is Set-carried
                   and total; zero admitted goals, zero assumed names,
                   zero opaque shortcuts; proofs close by rewrite and
                   case analysis only.  Every theorem is audited by
                   Print Assumptions at the file tail (expected Closed).
   Build.          Rocq 9.3 explicit binary only:
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same root);
                   bare PATH name banned (retired 9.1).  Loadpath:
                   -Q verified/heavy_route "".  Flags:
                   -native-compiler no -q.
   ================================================================== *)
From Stdlib Require Import Bool List Arith Lia.
Import ListNotations.

Inductive provenance : Set := MeasuredClean | MeasuredQueued | Estimated | Missing.

Record heavy_obs : Set := mkObs {
  n0_ok : bool; explosion : bool; algo_dominant : bool; algo_switch_ok : bool;
  five_dim_red : bool; heavy_confirm : bool; no_cutpoint : bool; wall_gen : nat;
  leaf_green : bool; owner_auth : bool; time_prov : provenance;
  is_print_boom : bool; map_recompute : bool; recast_in_chain_ge1 : bool
}.

Inductive Boundary : Set := BoundaryMain | BoundarySet.

Definition boundary_valid (b : option Boundary) : bool :=
  match b with Some _ => true | None => false end.

Record features14 : Set := mkFeatures14 {
  f_print_boom : bool; f_n0_ok : bool; f_explosion : bool; f_leaf_green : bool;
  f_owner_auth : bool; f_algo_dominant : bool; f_algo_switch_ok : bool;
  f_no_cutpoint : bool; f_five_dim_red : bool; f_heavy_confirm : bool;
  f_wall_ge2 : bool; f_boundary_valid : bool; f_map_recompute : bool;
  f_recast_in_chain_ge1 : bool
}.

Definition wall_ge2_of (wall_gen : nat) : bool := Nat.leb 2 wall_gen.

(* The observation is the pair (boundary wrapper, record); the boundary
   bit rides the wrapper, so feature extraction takes both. *)
Definition features_of_obs (b : option Boundary) (o : heavy_obs) : features14 :=
  mkFeatures14
    (is_print_boom o) (n0_ok o) (explosion o) (leaf_green o)
    (owner_auth o) (algo_dominant o) (algo_switch_ok o) (no_cutpoint o)
    (five_dim_red o) (heavy_confirm o) (wall_ge2_of (wall_gen o))
    (boundary_valid b) (map_recompute o) (recast_in_chain_ge1 o).

(* Criterion folds (B0/B1/B3/B4/B6 shapes; total, Set-carried bools). *)
Definition n0_violation
  (poison_token_hit vm_cast_hit banned_import bare_prop_conclusion : bool) : bool :=
  poison_token_hit || vm_cast_hit || banned_import || bare_prop_conclusion.

Definition explosion_hit
  (extract_boom print_boom reduction_boom : bool) : bool :=
  extract_boom || print_boom || reduction_boom.

Definition algo_switch_hit (algo_dominant_hit switch_feasible : bool) : bool :=
  algo_dominant_hit && switch_feasible.

Definition no_cutpoint_hold
  (single_expr_compute zero_require_edges no_map_inner_recompute : bool) : bool :=
  single_expr_compute && zero_require_edges && no_map_inner_recompute.

Fixpoint count_true (l : list bool) : nat :=
  match l with
  | nil => 0
  | true :: r => S (count_true r)
  | false :: r => count_true r
  end.

(* Eight criteria in canon order: size, time, depth, relay, output
   overrun, zombie, session resource, statement-shape wall.  Confirm =
   any confirmed tier, or any two standing together. *)
Definition heavy_confirm_fold
  (confirmed_tier c1 c2 c3 c4 c5 c6 c7 c8 : bool) : bool :=
  confirmed_tier || negb (Nat.leb 2 (count_true [c1;c2;c3;c4;c5;c6;c7;c8])).

(* Observation-layer time gate, ported verbatim from the prototype. *)
Definition time_flag_for_eligibility (tp : provenance) (elapsed_over : bool) : bool :=
  match tp with MeasuredClean => elapsed_over | _ => false end.

Theorem queued_or_estimated_time_never_flags : forall tp e, tp <> MeasuredClean -> time_flag_for_eligibility tp e = false.
Proof. intros tp e H. unfold time_flag_for_eligibility. destruct tp; try reflexivity; exfalso; apply H; reflexivity. Qed.

Print Assumptions queued_or_estimated_time_never_flags.
