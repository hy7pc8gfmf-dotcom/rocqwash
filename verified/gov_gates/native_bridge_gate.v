(* ==================================================================
   Governance gate model 1: the S-1 C/Python native bridge dispatch
   (wave RW-GOVGATES-20261225, package A-1, lane gov_gates).
   Mission.        Pure Set-carried dispatch table for the four bridge
                   modes.  The kernel-locked facts: off mode always
                   returns the Python reference result; auto falls back
                   to Python on a load fault or a native execution
                   fault, but a native domain-semantic refusal is never
                   bypassed; shadow accepts only when both engines
                   succeed with equal results, and encodes divergence
                   (41) and native fault (42) separately; required mode
                   never falls back (43).  Zero IO, zero wall clock,
                   zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool Nat PeanoNat.
   References.     Work-order document sections 2.2 (model 1), 5.1;
                   error codes 40/41/42/43/44 per the doc's code table.
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context
                   (file tail).  Prototype theorems ported verbatim
                   from assets/models/native_bridge_clean.v.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/gov_gates "";
                   the bare PATH name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool Nat PeanoNat.

Inductive bridge_mode : Set := MOff | MAuto | MShadow | MRequired.

Inductive engine_res : Set :=
  | EOk : nat -> engine_res
  | ESemanticErr : nat -> engine_res
  | ENativeFault : engine_res.

Inductive bridge_out : Set :=
  | BAccept : nat -> bridge_out
  | BRefuse : nat -> bridge_out.

Definition res_eqb (a b : engine_res) : bool :=
  match a, b with
  | EOk x, EOk y => Nat.eqb x y
  | ESemanticErr x, ESemanticErr y => Nat.eqb x y
  | ENativeFault, ENativeFault => true
  | _, _ => false
  end.

Definition py_to_out (r : engine_res) : bridge_out :=
  match r with
  | EOk v => BAccept v
  | ESemanticErr c => BRefuse c
  | ENativeFault => BRefuse 44 (* reference itself broken: never invent green *)
  end.

Definition run_bridge (mode : bridge_mode) (native_ok : bool)
                      (nat_res py_res : engine_res) : bridge_out :=
  match mode with
  | MOff => py_to_out py_res
  | MAuto =>
      if negb native_ok then py_to_out py_res
      else match nat_res with
           | EOk v => BAccept v
           | ESemanticErr c => BRefuse c   (* semantic refusal never falls back *)
           | ENativeFault => py_to_out py_res (* execution fault does fall back *)
           end
  | MShadow =>
      if negb native_ok then BRefuse 40
      else match nat_res with
           | ENativeFault => BRefuse 42
           | ESemanticErr c =>
               if res_eqb nat_res py_res then BRefuse c else BRefuse 41
           | EOk v =>
               if res_eqb nat_res py_res then BAccept v else BRefuse 41
           end
  | MRequired =>
      if negb native_ok then BRefuse 43
      else match nat_res with
           | EOk v => BAccept v
           | ESemanticErr c => BRefuse c
           | ENativeFault => BRefuse 43
           end
  end.

Theorem off_uses_python : forall nok nr pr,
  run_bridge MOff nok nr pr = py_to_out pr.
Proof. intros. reflexivity. Qed.

Theorem auto_load_fault_falls_back : forall nr pr,
  run_bridge MAuto false nr pr = py_to_out pr.
Proof. intros. reflexivity. Qed.

Theorem auto_exec_fault_falls_back : forall pr,
  run_bridge MAuto true ENativeFault pr = py_to_out pr.
Proof. intros. reflexivity. Qed.

Theorem auto_native_semantic_err_never_bypassed : forall pr c,
  run_bridge MAuto true (ESemanticErr c) pr = BRefuse c.
Proof. intros. reflexivity. Qed.

Theorem shadow_accepts_only_when_both_ok_and_equal : forall nok nr pr v,
  run_bridge MShadow nok nr pr = BAccept v ->
  nok = true /\ nr = EOk v /\ pr = EOk v.
Proof.
  intros nok nr pr v H. unfold run_bridge in H.
  destruct nok; [| discriminate].
  destruct nr as [nv | nc |].
  - destruct (res_eqb (EOk nv) pr) eqn:E; [| discriminate].
    destruct pr as [pv | pc |].
    + simpl in E. apply Nat.eqb_eq in E. subst pv. inversion H. subst v.
      repeat split; reflexivity.
    + simpl in E. discriminate.
    + simpl in E. discriminate.
  - destruct (res_eqb (ESemanticErr nc) pr) eqn:E; discriminate.
  - discriminate.
Qed.

Theorem shadow_divergence_refuses : forall nok nr pr,
  nok = true -> res_eqb nr pr = false -> nr <> ENativeFault ->
  run_bridge MShadow nok nr pr = BRefuse 41.
Proof.
  intros nok nr pr Hn He Hne. subst nok. unfold run_bridge. cbn [negb].
  destruct nr as [nv | nc |].
  - destruct (res_eqb (EOk nv) pr) eqn:E; [ congruence | reflexivity ].
  - destruct (res_eqb (ESemanticErr nc) pr) eqn:E; [ congruence | reflexivity ].
  - exfalso. apply Hne. reflexivity.
Qed.

Theorem shadow_native_fault_code42 : forall pr,
  run_bridge MShadow true ENativeFault pr = BRefuse 42.
Proof. intros. reflexivity. Qed.

Theorem required_fault_never_falls_back : forall nok nr pr,
  (nok = false) \/ (nok = true /\ nr = ENativeFault) ->
  run_bridge MRequired nok nr pr = BRefuse 43.
Proof.
  intros nok nr pr H. destruct H as [H | [H ->]]; subst; reflexivity.
Qed.

Print Assumptions auto_exec_fault_falls_back.
Print Assumptions auto_native_semantic_err_never_bypassed.
Print Assumptions shadow_accepts_only_when_both_ok_and_equal.
Print Assumptions shadow_divergence_refuses.
Print Assumptions required_fault_never_falls_back.
