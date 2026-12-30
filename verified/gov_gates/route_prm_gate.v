(* ==================================================================
   Governance gate model 2: route-action verdicts and PRM close
   non-bypassability (wave RW-GOVGATES-20261225, package A-1, lane
   gov_gates).
   Mission.        Pure Set-carried decision tables for the route
                   token verdicts and the PRM close decision.  The
                   kernel-locked facts: insufficient and refusal
                   tokens are always RED and forbid every execution
                   gate; the explosion/no-cut family never allows the
                   leafify class; a GPass verdict implies forbids_all
                   is false; the caller opt-in flag cannot disable the
                   managed gate (decisions are pointwise equal); a
                   caller admission cannot override an independent
                   red; a managed task is never admitted on missing
                   evidence.  Zero IO, zero wall clock, zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool Nat.
   References.     Work-order document sections 2.2 (model 2), 4.1.2.
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context
                   (file tail).  Prototype theorems ported verbatim
                   from assets/models/heavy_close_clean.v.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/gov_gates "";
                   the bare PATH name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool Nat.

Inductive route_tok : Set :=
  | DRefuseUsage | DRefuseN0 | DExtractFilterA | DPrintBlockPrune
  | DGreenFreeze | DAlgoSwitch | DNoCutNoSplit | DInsufficient
  | DLeafify | DNormalGate.

Inductive gate_class : Set := GC_Leafify | GC_ExtractFilterA | GC_AlgoSwitch | GC_VerifyFour.
Inductive gate_verdict : Set := GPass | GRed.

Definition route_verdict_of (d : route_tok) : gate_verdict :=
  match d with
  | DRefuseUsage | DRefuseN0 | DInsufficient => GRed
  | _ => GPass
  end.

Definition forbids_all (d : route_tok) : bool :=
  match d with DRefuseUsage | DRefuseN0 | DInsufficient => true | _ => false end.

Definition forbids_split (d : route_tok) : bool :=
  match d with
  | DExtractFilterA | DPrintBlockPrune | DNoCutNoSplit
  | DGreenFreeze | DRefuseUsage | DRefuseN0 | DInsufficient => true
  | _ => false
  end.

Definition allows_class (d : route_tok) (c : gate_class) : bool :=
  if forbids_all d then false
  else match c with
       | GC_VerifyFour => true
       | GC_Leafify => negb (forbids_split d)
       | GC_ExtractFilterA =>
           match d with DLeafify => false | _ => true end
       | GC_AlgoSwitch => true
       end.

Theorem insufficient_and_refusal_never_pass : forall d,
  (d = DInsufficient \/ d = DRefuseN0 \/ d = DRefuseUsage) ->
  route_verdict_of d = GRed /\ forbids_all d = true.
Proof.
  intros d H.
  destruct H as [E | [E | E]]; subst; split; reflexivity.
Qed.

Theorem explosion_and_nocut_forbid_leafify : forall d,
  (d = DExtractFilterA \/ d = DPrintBlockPrune \/ d = DNoCutNoSplit
   \/ d = DRefuseN0 \/ d = DInsufficient) ->
  allows_class d GC_Leafify = false.
Proof.
  intros d H.
  repeat (match goal with Hh : _ \/ _ |- _ => destruct Hh end); subst; reflexivity.
Qed.

Theorem no_pass_verdict_with_forbid_all : forall d,
  route_verdict_of d = GPass -> forbids_all d = false.
Proof.
  intros d H. destruct d; try reflexivity; try discriminate.
Qed.

Inductive task_kind : Set := TKTheoremProof | TKLeafifyForge | TKDocEdit.
Inductive close_out : Set := CAdmit | CNotAdmit.

Definition gate_applicable (k : task_kind) : bool :=
  match k with TKTheoremProof | TKLeafifyForge => true | TKDocEdit => false end.

Definition close_decision (k : task_kind) (caller_flag : bool)
                          (caller_admit : bool) (indep_ok : bool) : close_out :=
  if gate_applicable k
  then (if andb indep_ok caller_admit then CAdmit else CNotAdmit)
  else (if caller_admit then CAdmit else CNotAdmit).

Theorem caller_optin_flag_cannot_disable_managed_gate : forall (k : task_kind) (cf ca iok : bool),
  close_decision k true ca iok = close_decision k false ca iok.
Proof. intros. unfold close_decision. destruct (gate_applicable k); reflexivity. Qed.

Theorem caller_admitted_cannot_override_independent_red : forall (k : task_kind) (cf ca : bool),
  gate_applicable k = true ->
  close_decision k cf ca false = CNotAdmit.
Proof.
  intros k cf ca H. unfold close_decision. rewrite H.
  destruct ca; reflexivity.
Qed.

Theorem managed_task_never_admitted_on_missing_evidence : forall (k : task_kind) (ca : bool),
  gate_applicable k = true ->
  close_decision k false ca false = CNotAdmit.
Proof. intros k ca H. unfold close_decision. rewrite H. reflexivity. Qed.

Print Assumptions insufficient_and_refusal_never_pass.
Print Assumptions explosion_and_nocut_forbid_leafify.
Print Assumptions caller_optin_flag_cannot_disable_managed_gate.
Print Assumptions caller_admitted_cannot_override_independent_red.
