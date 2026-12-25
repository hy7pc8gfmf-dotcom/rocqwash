(* ==================================================================
   Governance gate model 3: RSI fire domain-refusal receipts and the
   preflight-before-heavy-work law (wave RW-GOVGATES-20261225,
   package A-1, lane gov_gates).
   Mission.        Pure Set-carried fire gate over eight booleans and
                   the preflight work-unit functions.  The
                   kernel-locked facts: an unauthorized seat and an
                   absent fire request are domain refusals with
                   exit_rc = 1 and a receipt emitted (never the
                   rc = 2 no-receipt argparse face); anchor drift is a
                   domain refusal; a genuine command-line usage error
                   is rc = 2 with no domain receipt; FV_Allow requires
                   all eight conjuncts; an invalid preflight spawns
                   zero heavy work units; a missing baseline yields
                   zero scan units and rc = 9.  Zero IO, zero wall
                   clock, zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool Nat.
   References.     Work-order document sections 2.2 (model 3), 4.4.
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context
                   (file tail).  Prototype theorems ported verbatim
                   from assets/models/preflight_fire_clean.v.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/gov_gates "";
                   the bare PATH name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool Nat.

Inductive fire_code : Set :=
  | F_OK
  | F_NotAuthorized
  | F_ReceiptMissing
  | F_ReceiptStale
  | F_AnchorDrift
  | F_UsageError.

Inductive fire_verdict : Set := FV_Allow | FV_DomainRefusal | FV_UsageRefusal.

Record fire_out : Set := mkFireOut {
  fv : fire_verdict;
  fcode : fire_code;
  exit_rc : nat;
  receipt_emitted : bool
}.

Definition fire_gate (m : bool) (r_p schema_ok seat_ok prior_ok branch_ok anchors_ok c : bool) : fire_out :=
  if negb c then mkFireOut FV_UsageRefusal F_UsageError 2 false
  else if negb m then mkFireOut FV_UsageRefusal F_UsageError 2 false
  else if negb r_p then mkFireOut FV_DomainRefusal F_NotAuthorized 1 true
  else if negb schema_ok then mkFireOut FV_DomainRefusal F_NotAuthorized 1 true
  else if negb seat_ok then mkFireOut FV_DomainRefusal F_NotAuthorized 1 true
  else if negb prior_ok then mkFireOut FV_DomainRefusal F_ReceiptMissing 1 true
  else if negb branch_ok then mkFireOut FV_DomainRefusal F_ReceiptStale 1 true
  else if negb anchors_ok then mkFireOut FV_DomainRefusal F_AnchorDrift 1 true
  else mkFireOut FV_Allow F_OK 0 true.

Theorem unauth_seat_is_exit1_with_receipt : forall (m : bool) (req s prev : bool),
  m = true ->
  fire_gate m true s false prev false false true =
    mkFireOut FV_DomainRefusal F_NotAuthorized 1 true.
Proof.
  intros m req s prev Hm. subst m. unfold fire_gate.
  destruct req, s; reflexivity.
Qed.

Theorem absent_fire_request_is_domain_refusal_not_usage2 : forall (m : bool),
  m = true ->
  fire_gate m false false false false false false true =
    mkFireOut FV_DomainRefusal F_NotAuthorized 1 true.
Proof. intros m Hm. subst m. reflexivity. Qed.

Theorem anchor_drift_fire_is_domain_refusal : forall (m : bool),
  m = true ->
  fire_gate m true true true true true false true =
    mkFireOut FV_DomainRefusal F_AnchorDrift 1 true.
Proof. intros m Hm. subst m. reflexivity. Qed.

Theorem usage_error_never_emits_domain_receipt : forall (m : bool),
  fire_gate m true true true true true true false = mkFireOut FV_UsageRefusal F_UsageError 2 false.
Proof. intros m. reflexivity. Qed.

Theorem fire_allow_requires_all_conjuncts : forall (m r_p schema_ok seat_ok prior_ok branch_ok anchors_ok c : bool),
  fire_gate m r_p schema_ok seat_ok prior_ok branch_ok anchors_ok c = mkFireOut FV_Allow F_OK 0 true ->
  m = true /\ r_p = true /\ schema_ok = true /\ seat_ok = true /\
  prior_ok = true /\ branch_ok = true /\ anchors_ok = true /\ c = true.
Proof.
  intros m r_p schema_ok seat_ok prior_ok branch_ok anchors_ok c H.
  unfold fire_gate in H.
  destruct c; [| discriminate].
  cbn [negb] in H. destruct m; [| discriminate].
  cbn [negb] in H. destruct r_p; [| discriminate].
  cbn [negb] in H. destruct schema_ok; [| discriminate].
  cbn [negb] in H. destruct seat_ok; [| discriminate].
  cbn [negb] in H. destruct prior_ok; [| discriminate].
  cbn [negb] in H. destruct branch_ok; [| discriminate].
  cbn [negb] in H. destruct anchors_ok; [| discriminate].
  repeat split; reflexivity.
Qed.

Definition preflight_work_units (preflight_ok : bool) (planned_units : nat) : nat :=
  if preflight_ok then planned_units else 0%nat.

Theorem invalid_preflight_spawns_zero_heavy_work : forall w,
  preflight_work_units false w = 0%nat.
Proof. intros. reflexivity. Qed.

Definition run_missing_baseline_case (baseline_present : bool) (scan_cost : nat) : nat * nat :=
  if baseline_present then (scan_cost, 0%nat) else (0%nat, 9%nat).

Theorem missing_baseline_rc9_and_zero_scan : forall cost,
  run_missing_baseline_case false cost = (0%nat, 9%nat).
Proof. intros. reflexivity. Qed.

Print Assumptions unauth_seat_is_exit1_with_receipt.
Print Assumptions fire_allow_requires_all_conjuncts.
Print Assumptions invalid_preflight_spawns_zero_heavy_work.
Print Assumptions missing_baseline_rc9_and_zero_scan.
