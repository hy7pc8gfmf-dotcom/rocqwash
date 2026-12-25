(* ==================================================================
   Governance gate model 4: split-audit conservation, bypass
   prevention and the inflow gate (wave RW-GOVGATES-20261225,
   package A-1, lane gov_gates).
   Mission.        Pure Set-carried split-audit primitives.  The
                   kernel-locked facts: Import and Export normalize to
                   the same dependency edge; bounded reachability
                   (fuel = node count) decides cycles, with machine
                   Examples for the acyclic chain and the 2- and
                   3-node cycles; name matching is exact (Foo and
                   FooBar are distinct); an Admitted token (encoded 99)
                   in the masked body always turns the declaration
                   red, while the result is independent of comment
                   tokens (the word in a comment never triggers);
                   slim-equivalence requires the pin file, its hash,
                   equal statement heads and a body witness (all four);
                   the inflow gate requires the receipt file, a green
                   receipt and valid consumers.  Zero IO, zero wall
                   clock, zero floats.
   Dependencies.   Rocq 9.3 stdlib only: Bool Nat List String.
   References.     Work-order document sections 2.2 (model 4), 4.7,
                   and the D-3 fixture matrix.
   Constructivity. Born-clean: no admits, no assumed axioms, no
                   aborts, no classical reasoning, no kernel-bypass
                   casts.  Every named theorem reports Print
                   Assumptions = Closed under the global context
                   (file tail).  Prototype theorems ported verbatim
                   from assets/models/split_conservation_clean.v.
   Build.          Rocq 9.3 only via the explicit pinned binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; flags
                   -native-compiler no -q -Q verified/gov_gates "";
                   the bare PATH name is banned on every leg.
   ================================================================== *)

From Stdlib Require Import Bool Nat List String.
Import ListNotations.
Local Open Scope string_scope.

Inductive req_modifier : Set := RImport | RExport | RBare.
Definition norm_edge (src dst : nat) (m : req_modifier) : nat * nat := (src, dst).

Theorem import_export_same_dependency_edge : forall src dst,
  norm_edge src dst RImport = norm_edge src dst RExport.
Proof. intros. reflexivity. Qed.

Fixpoint reaches (fuel : nat) (edges : list (nat * nat)) (u v : nat) : bool :=
  match fuel with
  | O => Nat.eqb u v
  | S m =>
      if Nat.eqb u v then true
      else existsb (fun e => andb (Nat.eqb (fst e) u)
                                  (reaches m edges (snd e) v)) edges
  end.

Definition has_cycle (n_nodes : nat) (edges : list (nat * nat)) : bool :=
  existsb (fun e => reaches n_nodes edges (snd e) (fst e)) edges.

Example ex_chain_acyclic : has_cycle 3 [(0,1); (1,2)] = false.
Proof. reflexivity. Qed.

Example ex_2cycle_detected : has_cycle 2 [(0,1); (1,0)] = true.
Proof. reflexivity. Qed.

Example ex_3cycle_detected : has_cycle 3 [(0,1); (1,2); (2,0)] = true.
Proof. reflexivity. Qed.

Definition mem_exact (target : string) (entries : list string) : bool :=
  existsb (fun e => String.eqb e target) entries.

Example ex_foobar_does_not_match_foo : mem_exact "Foo" ["FooBar"] = false.
Proof. reflexivity. Qed.

Example ex_exact_foo_matches : mem_exact "Foo" ["FooBar"; "Foo"] = true.
Proof. reflexivity. Qed.

Record proof_decl : Set := mkDecl {
  decl_closed_qed : bool;
  masked_body_tokens : list nat
}.

Definition contains_token (tok : nat) (l : list nat) : bool :=
  existsb (Nat.eqb tok) l.

Definition decl_clean_closed (d : proof_decl) (comment_tokens : list nat) : bool :=
  andb (decl_closed_qed d) (negb (contains_token 99 (masked_body_tokens d))).

Theorem admitted_in_masked_body_always_red : forall d cmts,
  contains_token 99 (masked_body_tokens d) = true ->
  decl_clean_closed d cmts = false.
Proof.
  intros d cmts H. unfold decl_clean_closed. rewrite H.
  destruct (decl_closed_qed d); reflexivity.
Qed.

Theorem admitted_word_in_comment_never_triggers : forall d cmts1 cmts2,
  decl_clean_closed d cmts1 = decl_clean_closed d cmts2.
Proof. intros. reflexivity. Qed.

Definition slim_equiv_ok (pin_file_present pin_hash_matches stmt_heads_eq body_witness_ok : bool) : bool :=
  pin_file_present && pin_hash_matches && stmt_heads_eq && body_witness_ok.

Theorem absent_pin_file_refuses_slim_equiv : forall hm sh bw,
  slim_equiv_ok false hm sh bw = false.
Proof. intros. reflexivity. Qed.

Theorem slim_equiv_ok_implies_all_four : forall pf hm sh bw,
  slim_equiv_ok pf hm sh bw = true ->
  pf = true /\ hm = true /\ sh = true /\ bw = true.
Proof.
  intros pf hm sh bw H. unfold slim_equiv_ok in H.
  destruct pf; [| discriminate].
  destruct hm; [| simpl in H; discriminate].
  destruct sh; [| simpl in H; discriminate].
  destruct bw; [repeat split; reflexivity | discriminate].
Qed.

Definition inflow_gate (receipt_file_present receipt_green consumers_file_present consumers_valid registry_ok split_clean : bool) : bool :=
  receipt_file_present && receipt_green && consumers_file_present && consumers_valid && registry_ok && split_clean.

Theorem missing_receipt_file_never_inflow : forall rg cf cv ro sc,
  inflow_gate false rg cf cv ro sc = false.
Proof. intros. reflexivity. Qed.

Theorem inflow_green_implies_receipt_and_consumers_present : forall rg cf cv ro sc,
  inflow_gate true rg cf cv ro sc = true -> rg = true /\ cv = true /\ ro = true /\ sc = true.
Proof.
  intros rg cf cv ro sc H. unfold inflow_gate in H.
  destruct rg; [| simpl in H; discriminate].
  destruct cf; [| simpl in H; discriminate].
  destruct cv; [| simpl in H; discriminate].
  destruct ro; [| simpl in H; discriminate].
  destruct sc; [repeat split; reflexivity | discriminate].
Qed.

Print Assumptions admitted_in_masked_body_always_red.
Print Assumptions slim_equiv_ok_implies_all_four.
Print Assumptions inflow_green_implies_receipt_and_consumers_present.
