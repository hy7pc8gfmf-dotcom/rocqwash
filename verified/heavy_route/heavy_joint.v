(* ==================================================================
   heavy_route leaf 2/2: joint decision tree and the full-enumeration
   bridge rows (seat impl8-route, wave RW-UPG8-20261225; branch
   feat/rw-upg8-20261225, baseline 1e4a3d5).

   Purpose.        The joint route decision layer: the legacy short-
                   circuit tree and its six route theorems, the 4096-bit
                   enumerator and its size pin, all ported byte-identical
                   from the verified prototype; then the extended tree
                   joint_route_v2 faithful to the finalize B0-B7 order
                   (three new constructors: R_RefuseUsage behind the
                   top_gate boundary wrap, R_AgentRecast behind the
                   three-way green-freeze split, R_LetShareBridge after
                   the dual-face branch), the new theorems T-R1, T-R3,
                   T-R7b, T-R9, T-R10, the provenance-invariance lemma,
                   the factorization theorem
                   route_features_determine_decision, the 14-bit/65536-row
                   enumeration pins, and the bridge row emission: 64
                   chunked Compute prints of id|bits|prov|token lines
                   (one chunk per 1024 rows; a single 3 MB print was
                   measured to hang the pretty printer, a 46 KB chunk
                   print is measured safe).
   Dependencies.   verified/heavy_route/heavy_obs.v (same loadpath root
                   ""), models/heavy_route_core.v lines 12-25 and 27-47
                   and 55-78 ported byte-identical (the record and the
                   time gate live in heavy_obs.v per the wave ledger).
                   Rocq 9.3 stdlib only otherwise.
   Benchmark.      Upgrade design INPUT 3.2.1 rows T-R1, T-R3, T-R7,
                   T-R7b, T-R9, T-R10 and the Part 2 unified short-
                   circuit order B0-B7; the bridge protocol INPUT 3.2.3
                   (2^14 feature vectors x 4 provenance states = 65536
                   rows); rulings R1, R2, R3 of design/upgrade-ledger8.json
                   (the v2 tree consumes the fourteen feature bits only;
                   provenance rides the bridge as a fourth column with an
                   invariance lemma; the let-share branch sits before the
                   heavy branch and the wall guarantee on the v2 tree is
                   carried by the companion theorem with the added
                   map_recompute = false premise; the close-verdict model
                   dispatches to this family).  Decision-token face:
                   R_Leafify -> LeafifySplit, R_PrintPrune ->
                   PrintBlockPrune, R_GreenFreeze -> GreenFreezeReadOnly,
                   R_NoCutNoSplit -> NoCutpointNoSplit, R_AlgoSwitch ->
                   AlgorithmSwitch, all other tokens equal the
                   constructor name minus the R_ prefix.
   Constructivity. Born-clean: every named construction is Set-carried
                   and total; proofs close by rewrite, case analysis,
                   and reflexivity on Set-level equations only; the
                   Prop conjunctions appear solely as proof bridges over
                   Set equations.  Every theorem is audited by Print
                   Assumptions at the file tail (expected Closed).
   Build.          Rocq 9.3 explicit binary only:
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same root);
                   bare PATH name banned (retired 9.1).  Loadpath:
                   -Q verified/heavy_route "".  Flags:
                   -native-compiler no -q.
   ================================================================== *)
From Stdlib Require Import Ascii String Bool List Arith Lia.
Import ListNotations.
Require Import heavy_obs.

(* ---------------- legacy block, byte-identical port ---------------- *)

Inductive route_dec : Set :=
| R_RefuseN0 | R_ExtractFilterA | R_AlgoSwitch | R_DualFaceLocal
| R_PrintPrune | R_Leafify | R_DetourLayer | R_NoCutNoSplit | R_GreenFreeze | R_NormalGate
| R_RefuseUsage | R_AgentRecast | R_LetShareBridge.

Definition joint_route (is_print_boom : bool) (o : heavy_obs) : route_dec :=
  if negb (n0_ok o) then R_RefuseN0
  else if explosion o then (if is_print_boom then R_PrintPrune else R_ExtractFilterA)
  else if leaf_green o && negb (owner_auth o) then R_GreenFreeze
  else if algo_dominant o && algo_switch_ok o then R_AlgoSwitch
  else if no_cutpoint o then R_NoCutNoSplit
  else if five_dim_red o then R_DualFaceLocal
  else if heavy_confirm o then
    if Nat.leb 2 (wall_gen o) then R_DetourLayer else R_Leafify
  else R_NormalGate.

Theorem n0_refuse_first : forall p o, n0_ok o = false -> joint_route p o = R_RefuseN0.
Proof. intros p o H. unfold joint_route. rewrite H. reflexivity. Qed.

Theorem explosion_never_leafify : forall p o,
  n0_ok o = true -> explosion o = true -> joint_route p o <> R_Leafify.
Proof. intros p o Hn He. unfold joint_route. rewrite Hn, He. destruct p; discriminate. Qed.

Theorem algo_switch_precedes_split : forall p o,
  n0_ok o = true -> explosion o = false -> algo_dominant o = true -> algo_switch_ok o = true ->
  leaf_green o = false -> joint_route p o <> R_Leafify.
Proof. intros p o Hn He Had Has Hlg. unfold joint_route. rewrite Hn, He. cbn [andb negb]. rewrite Had, Has, Hlg. discriminate. Qed.

Theorem no_cutpoint_veto : forall p o,
  n0_ok o = true -> explosion o = false -> algo_dominant o = false ->
  leaf_green o = false -> no_cutpoint o = true ->
  joint_route p o = R_NoCutNoSplit /\ joint_route p o <> R_Leafify.
Proof.
  intros p o Hn He Had Hlg Hnc. unfold joint_route.
  rewrite Hn, He. cbn [andb negb]. rewrite Hlg, Had, Hnc. cbn [andb negb].
  split; [reflexivity | discriminate].
Qed.

Theorem wall_ge2_detours_before_split : forall p o,
  n0_ok o = true -> explosion o = false -> algo_dominant o = false ->
  leaf_green o = false -> no_cutpoint o = false -> five_dim_red o = false ->
  heavy_confirm o = true -> Nat.leb 2 (wall_gen o) = true ->
  joint_route p o = R_DetourLayer /\ joint_route p o <> R_Leafify.
Proof.
  intros p o Hn He Had Hlg Hnc Hred Hc Hw. unfold joint_route.
  rewrite Hn, He. cbn [andb negb]. rewrite Hlg. cbn [andb negb].
  rewrite Had, Hnc, Hred, Hc, Hw. split; [reflexivity | discriminate].
Qed.

Theorem green_frozen_blocks_agent_recast : forall p o,
  n0_ok o = true -> explosion o = false -> leaf_green o = true -> owner_auth o = false ->
  joint_route p o = R_GreenFreeze /\ joint_route p o <> R_Leafify.
Proof. intros p o Hn He Hlg Hoa. unfold joint_route. rewrite Hn, He, Hlg, Hoa. cbn [andb negb]. split; [reflexivity | discriminate]. Qed.

Fixpoint all_bits_of_length (n : nat) : list (list bool) :=
  match n with
  | O => [[]]
  | S m => map (cons true) (all_bits_of_length m) ++ map (cons false) (all_bits_of_length m)
  end.

Theorem all_bits12_size : length (all_bits_of_length 12) = 4096.
Proof. vm_compute. reflexivity. Qed.

(* ---------------- extended tree (B0-B7 faithful) ----------------

   Constructor names are module-global in Rocq, so the extended decision
   type is the legacy route_dec itself carrying three new constructors
   (R_RefuseUsage, R_AgentRecast, R_LetShareBridge); the legacy tree
   keeps returning exactly the legacy ten, byte-identical. *)

(* B1 n0/explosion split by the record bit; B2 three-way green freeze
   with the recast guard after GreenFreeze; B3 algo; B4 no-cutpoint;
   B5 five_dim -> DualFaceLocal then map_recompute -> LetShareBridge;
   B6 heavy wall split; B7 normal.  B0 (boundary) rides top_gate. *)
Definition joint_route_v2 (o : heavy_obs) : route_dec :=
  if negb (n0_ok o) then R_RefuseN0
  else if explosion o then (if is_print_boom o then R_PrintPrune else R_ExtractFilterA)
  else if leaf_green o && negb (owner_auth o) then R_GreenFreeze
  else if leaf_green o && owner_auth o && negb (recast_in_chain_ge1 o) then R_AgentRecast
  else if algo_dominant o && algo_switch_ok o then R_AlgoSwitch
  else if no_cutpoint o then R_NoCutNoSplit
  else if five_dim_red o then R_DualFaceLocal
  else if map_recompute o then R_LetShareBridge
  else if heavy_confirm o then
    if Nat.leb 2 (wall_gen o) then R_DetourLayer else R_Leafify
  else R_NormalGate.

(* B0 boundary wrap: an unset boundary refuses usage before routing. *)
Definition top_gate (b : option Boundary) (o : heavy_obs) : route_dec :=
  if boundary_valid b then joint_route_v2 o else R_RefuseUsage.

(* T-R1 *)
Theorem boundary_unset_never_routes : forall (b : option Boundary) (o : heavy_obs),
  boundary_valid b = false -> top_gate b o = R_RefuseUsage.
Proof. intros b o H. unfold top_gate. rewrite H. reflexivity. Qed.

(* T-R3 *)
Theorem print_block_explosion_never_leafify : forall o,
  n0_ok o = true -> explosion o = true -> is_print_boom o = true ->
  joint_route_v2 o = R_PrintPrune /\ joint_route_v2 o <> R_Leafify.
Proof.
  intros o Hn He Hp. unfold joint_route_v2. rewrite Hn, He, Hp.
  split; [reflexivity | discriminate].
Qed.

(* T-R9 *)
Theorem same_run_recast_once : forall o,
  recast_in_chain_ge1 o = true -> leaf_green o = true ->
  joint_route_v2 o <> R_AgentRecast.
Proof.
  intros o Hr Hlg. unfold joint_route_v2. rewrite Hr, Hlg.
  destruct (negb (n0_ok o)); [cbn; discriminate|].
  destruct (explosion o); [destruct (is_print_boom o); cbn; discriminate|].
  destruct (owner_auth o); cbn;
    destruct (algo_dominant o); destruct (algo_switch_ok o); cbn;
    destruct (no_cutpoint o); destruct (five_dim_red o); destruct (map_recompute o);
    destruct (heavy_confirm o); destruct (wall_gen o) as [|[|w]]; cbn; discriminate.
Qed.

(* T-R7b: the wall guarantee on the v2 tree; the added map_recompute
   premise keeps the B5 let-share branch from capturing the wall case. *)
Theorem wall_ge2_detours_before_split_v2 : forall o,
  n0_ok o = true -> explosion o = false -> algo_dominant o = false ->
  leaf_green o = false -> no_cutpoint o = false -> five_dim_red o = false ->
  map_recompute o = false -> heavy_confirm o = true -> Nat.leb 2 (wall_gen o) = true ->
  joint_route_v2 o = R_DetourLayer /\ joint_route_v2 o <> R_Leafify.
Proof.
  intros o Hn He Had Hlg Hnc Hred Hmap Hc Hw. unfold joint_route_v2.
  rewrite Hn, He. cbn [andb negb]. rewrite Hlg. cbn [andb negb].
  rewrite Had, Hnc, Hred, Hmap, Hc, Hw. split; [reflexivity | discriminate].
Qed.

(* T-R10 (ruling R3): the close-verdict hard gate dominates any caller
   override. *)
Inductive verdict3 : Set := Admitted3 | Pending3 | NotAdmitted3.

Definition close_verdict (hard_gate_green caller_override : bool) : verdict3 :=
  if hard_gate_green then (if caller_override then Admitted3 else Pending3)
  else NotAdmitted3.

Theorem caller_override_never_bypasses_hard_gate : forall h c,
  h = false -> close_verdict h c = NotAdmitted3.
Proof. intros h c H. unfold close_verdict. rewrite H. reflexivity. Qed.

(* Factorization (equal fourteen-bit features force the same decision;
   the boundary bit rides the wrapper, so the statement is on the gated
   decision face top_gate that consumes all fourteen bits). *)
Theorem route_features_determine_decision :
  forall (b1 b2 : option Boundary) (o1 o2 : heavy_obs),
    features_of_obs b1 o1 = features_of_obs b2 o2 ->
    top_gate b1 o1 = top_gate b2 o2.
Proof.
  intros b1 b2 o1 o2 H. unfold top_gate.
  destruct o1 as [n01 e01 ad01 as01 fd01 hc01 nc01 wg01 lg01 oa01 tp01 pb01 mr01 rc01],
    o2 as [n02 e02 ad02 as02 fd02 hc02 nc02 wg02 lg02 oa02 tp02 pb02 mr02 rc02],
    b1 as [[|]|], b2 as [[|]|];
  cbn in H;
  destruct wg01 as [|[|w1]], wg02 as [|[|w2]];
  cbn in H;
  injection H; intros; subst;
  try discriminate;
  cbn;
  try discriminate;
  reflexivity.
Qed.

(* Companion on the ungated tree: equal features under any fixed
   boundary force the same v2 route. *)
Theorem joint_route_v2_features_determined : forall o1 o2 : heavy_obs,
  (forall b, features_of_obs b o1 = features_of_obs b o2) ->
  joint_route_v2 o1 = joint_route_v2 o2.
Proof.
  intros o1 o2 H.
  assert (Ht : top_gate (Some BoundaryMain) o1 = top_gate (Some BoundaryMain) o2)
    by (apply (route_features_determine_decision (Some BoundaryMain)
                 (Some BoundaryMain) o1 o2); apply H).
  cbn [top_gate boundary_valid] in Ht. exact Ht.
Qed.

(* Provenance invariance (ruling R1): the tree never consumes time_prov. *)
Definition with_time_prov (o : heavy_obs) (tp : provenance) : heavy_obs :=
  {| o with time_prov := tp |}.

Lemma joint_route_v2_prov_invariant : forall (tp : provenance) (o : heavy_obs),
  joint_route_v2 (with_time_prov o tp) = joint_route_v2 o.
Proof. intros tp o. unfold with_time_prov. destruct o, tp; reflexivity. Qed.

(* ---------------- enumeration pins ---------------- *)

Definition all_provs : list provenance := [MeasuredClean; MeasuredQueued; Estimated; Missing].

Theorem all_bits14_size : length (all_bits_of_length 14) = 16384.
Proof. vm_compute. reflexivity. Qed.

(* Decimal ids come from an LSB-first digit counter (increment is
   amortized constant; Nat.div / Nat.modulo are quadratic on unary nat
   and were measured to dominate the prototype's runtime). *)
Fixpoint incr_digits (ds : list nat) : list nat :=
  match ds with
  | nil => 1 :: nil
  | 9 :: r => 0 :: incr_digits r
  | d :: r => S d :: r
  end.

(* The digit counter runs over the flat (bits, provenance) row list, so
   each of the 65536 rows carries its own sequential id. *)
Definition all_pairs (n : nat) : list (list bool * provenance) :=
  flat_map (fun bs => map (fun tp => (bs, tp)) all_provs)
           (all_bits_of_length n).

Fixpoint with_digits (ds : list nat) (l : list (list bool * provenance))
  : list (list nat * list bool * provenance) :=
  match l with
  | nil => nil
  | (bs, tp) :: r => (ds, bs, tp) :: with_digits (incr_digits ds) r
  end.

Definition all_route_rows (n : nat) : list (list nat * list bool * provenance) :=
  with_digits (0 :: nil) (all_pairs n).

Theorem route_rows_size : length (all_route_rows 14) = 65536.
Proof. vm_compute. reflexivity. Qed.

(* ---------------- bridge row emission ---------------- *)

Section Emission.
Open Scope string_scope.

Fixpoint rev_digits_str (ds : list nat) : string :=
  match ds with
  | nil => ""
  | d :: r => String.String (ascii_of_nat (48 + d)) (rev_digits_str r)
  end.

Definition id_str (ds : list nat) : string := rev_digits_str (rev ds).

Fixpoint bits_str (bs : list bool) : string :=
  match bs with
  | nil => ""
  | b :: r => (if b then "1" else "0") ++ bits_str r
  end.

Definition prov_str (tp : provenance) : string :=
  match tp with
  | MeasuredClean => "MeasuredClean"
  | MeasuredQueued => "MeasuredQueued"
  | Estimated => "Estimated"
  | Missing => "Missing"
  end.

(* Decision-token face pinned with the bridge (see the header). *)
Definition tok_of_route (r : route_dec) : string :=
  match r with
  | R_RefuseUsage => "RefuseUsage"
  | R_RefuseN0 => "RefuseN0"
  | R_ExtractFilterA => "ExtractFilterA"
  | R_PrintPrune => "PrintBlockPrune"
  | R_GreenFreeze => "GreenFreezeReadOnly"
  | R_AgentRecast => "AgentRecast"
  | R_AlgoSwitch => "AlgorithmSwitch"
  | R_NoCutNoSplit => "NoCutpointNoSplit"
  | R_DualFaceLocal => "DualFaceLocal"
  | R_LetShareBridge => "LetShareBridge"
  | R_DetourLayer => "DetourLayer"
  | R_Leafify => "LeafifySplit"
  | R_NormalGate => "NormalGate"
  end.

Definition f14_of_bits (bs : list bool) : features14 :=
  match bs with
  | b0 :: b1 :: b2 :: b3 :: b4 :: b5 :: b6 :: b7 :: b8 :: b9
      :: b10 :: b11 :: b12 :: b13 :: _ =>
      mkFeatures14 b0 b1 b2 b3 b4 b5 b6 b7 b8 b9 b10 b11 b12 b13
  | _ => mkFeatures14 false false false false false false false false
           false false false false false false
  end.

Definition boundary_of_bit (v : bool) : option Boundary :=
  if v then Some BoundaryMain else None.

Definition obs_of_bits (bs : list bool) (tp : provenance) : heavy_obs :=
  let f := f14_of_bits bs in
  mkObs (f_n0_ok f) (f_explosion f) (f_algo_dominant f) (f_algo_switch_ok f)
    (f_five_dim_red f) (f_heavy_confirm f) (f_no_cutpoint f)
    (if f_wall_ge2 f then 2 else 0)
    (f_leaf_green f) (f_owner_auth f) tp
    (f_print_boom f) (f_map_recompute f) (f_recast_in_chain_ge1 f).

Definition row_decision (ds : list nat) (bs : list bool) (tp : provenance)
  : route_dec :=
  top_gate (boundary_of_bit (f_boundary_valid (f14_of_bits bs)))
           (obs_of_bits bs tp).

Definition row_line (r : list nat * list bool * provenance) : string :=
  let (p, tp) := r in
  let (ds, bs) := p in
  id_str ds ++ "|" ++ bits_str bs ++ "|" ++ prov_str tp ++ "|"
    ++ tok_of_route (row_decision ds bs tp) ++ "\n".

Fixpoint merge_pairs (l : list string) : list string :=
  match l with
  | nil => nil
  | s :: nil => s :: nil
  | s1 :: s2 :: r => String.append s1 s2 :: merge_pairs r
  end.

Fixpoint cat_fuel (f : nat) (l : list string) : string :=
  match f with
  | O => ""
  | S f' =>
      match l with
      | nil => ""
      | s :: nil => s
      | _ => cat_fuel f' (merge_pairs l)
      end
  end.

Definition cat_all (l : list string) : string := cat_fuel 20 l.

(* One chunk = 1024 rows, ~46 KB printed per line; a single 3 MB print
   was measured to hang the pretty printer. *)
Definition chunk_emit (k : nat) : string :=
  cat_all (map row_line (firstn 1024 (skipn (1024 * k) (all_route_rows 14)))).

Eval vm_compute in (chunk_emit 0).
Eval vm_compute in (chunk_emit 1).
Eval vm_compute in (chunk_emit 2).
Eval vm_compute in (chunk_emit 3).
Eval vm_compute in (chunk_emit 4).
Eval vm_compute in (chunk_emit 5).
Eval vm_compute in (chunk_emit 6).
Eval vm_compute in (chunk_emit 7).
Eval vm_compute in (chunk_emit 8).
Eval vm_compute in (chunk_emit 9).
Eval vm_compute in (chunk_emit 10).
Eval vm_compute in (chunk_emit 11).
Eval vm_compute in (chunk_emit 12).
Eval vm_compute in (chunk_emit 13).
Eval vm_compute in (chunk_emit 14).
Eval vm_compute in (chunk_emit 15).
Eval vm_compute in (chunk_emit 16).
Eval vm_compute in (chunk_emit 17).
Eval vm_compute in (chunk_emit 18).
Eval vm_compute in (chunk_emit 19).
Eval vm_compute in (chunk_emit 20).
Eval vm_compute in (chunk_emit 21).
Eval vm_compute in (chunk_emit 22).
Eval vm_compute in (chunk_emit 23).
Eval vm_compute in (chunk_emit 24).
Eval vm_compute in (chunk_emit 25).
Eval vm_compute in (chunk_emit 26).
Eval vm_compute in (chunk_emit 27).
Eval vm_compute in (chunk_emit 28).
Eval vm_compute in (chunk_emit 29).
Eval vm_compute in (chunk_emit 30).
Eval vm_compute in (chunk_emit 31).
Eval vm_compute in (chunk_emit 32).
Eval vm_compute in (chunk_emit 33).
Eval vm_compute in (chunk_emit 34).
Eval vm_compute in (chunk_emit 35).
Eval vm_compute in (chunk_emit 36).
Eval vm_compute in (chunk_emit 37).
Eval vm_compute in (chunk_emit 38).
Eval vm_compute in (chunk_emit 39).
Eval vm_compute in (chunk_emit 40).
Eval vm_compute in (chunk_emit 41).
Eval vm_compute in (chunk_emit 42).
Eval vm_compute in (chunk_emit 43).
Eval vm_compute in (chunk_emit 44).
Eval vm_compute in (chunk_emit 45).
Eval vm_compute in (chunk_emit 46).
Eval vm_compute in (chunk_emit 47).
Eval vm_compute in (chunk_emit 48).
Eval vm_compute in (chunk_emit 49).
Eval vm_compute in (chunk_emit 50).
Eval vm_compute in (chunk_emit 51).
Eval vm_compute in (chunk_emit 52).
Eval vm_compute in (chunk_emit 53).
Eval vm_compute in (chunk_emit 54).
Eval vm_compute in (chunk_emit 55).
Eval vm_compute in (chunk_emit 56).
Eval vm_compute in (chunk_emit 57).
Eval vm_compute in (chunk_emit 58).
Eval vm_compute in (chunk_emit 59).
Eval vm_compute in (chunk_emit 60).
Eval vm_compute in (chunk_emit 61).
Eval vm_compute in (chunk_emit 62).
Eval vm_compute in (chunk_emit 63).

End Emission.

Print Assumptions n0_refuse_first.
Print Assumptions explosion_never_leafify.
Print Assumptions algo_switch_precedes_split.
Print Assumptions no_cutpoint_veto.
Print Assumptions wall_ge2_detours_before_split.
Print Assumptions green_frozen_blocks_agent_recast.
Print Assumptions all_bits12_size.
Print Assumptions boundary_unset_never_routes.
Print Assumptions print_block_explosion_never_leafify.
Print Assumptions same_run_recast_once.
Print Assumptions wall_ge2_detours_before_split_v2.
Print Assumptions caller_override_never_bypasses_hard_gate.
Print Assumptions route_features_determine_decision.
Print Assumptions joint_route_v2_features_determined.
Print Assumptions joint_route_v2_prov_invariant.
Print Assumptions all_bits14_size.
Print Assumptions route_rows_size.
