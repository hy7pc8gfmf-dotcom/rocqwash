(* ====================================================================
   route_score_ratchet_model.v - Set-carried model face of the
   BP-03-ratchet target (nine-metric forward-only ratchet, append-only
   ledger), mirrored from tools/capability_ratchet.py.
   Purpose.  Pure decision face of the capability ratchet as Set data:
     the frozen nine metric names as a type-level enum
     (METRIC_FAMILIES), the two evolution families, the per-metric
     value order, the four-arm baseline-vs-fresh gate direction
     (judge_gate), the per-metric gate conjunction (gate_ok), and the
     append-only ledger chain model (genesis line, link check, seal
     step, append attempt).  Zero IO, zero wall clock, zero subprocess.
   Interface.  Definition face only.  Every theorem of this target
     lives in route_score_ratchet_forward.v and
     route_score_ratchet_append.v (this seat's other pieces; the three
     pieces do not overlap any sibling seat's files), which consume
     these names.
   Dependencies.  Rocq 9.3 stdlib only: List Bool PeanoNat ZArith
     QArith.  Digests and window anchors are list-nat byte stand-ins;
     digest determinism is definitional, digest injectivity is never
     assumed or needed.
   Evidence.  Target anchors: tools/capability_ratchet.py METRIC_FAMILIES
     :115-125, per-metric wall :32-37, judge_gate :704-727, ledger
     discipline :62-68, GENESIS_PREV_DIGEST :148, append face :889-918.
   Exit-codes.  None of its own; coqc and coqchk keep their own
     semantics.
   ==================================================================== *)

From Stdlib Require Import List Bool PeanoNat ZArith QArith.
Import ListNotations.

(* ------------------------------------------------------------------ *)
(* The frozen nine (capability_ratchet.py:115-125).  The enum itself   *)
(* carries the freeze: the :556 unknown-name check is vacuous at the   *)
(* Coq type level.                                                     *)
(* ------------------------------------------------------------------ *)

Inductive metric_name : Type :=
  | triage_classes | regression_vectors | taxonomy_rows | cure_patterns
  | mcp_roster | selftest_vectors
  | repair_action_rate | b_gate_ready_classes | calibration_agreement_rate.

(* Two evolution families (:32-37): strength = an evidenced capability
   made thicker, gap-fill = an absent capability brought into being. *)
Inductive family_tag : Type := strength | gap_fill.

Definition frozen_family (m : metric_name) : family_tag :=
  match m with
  | triage_classes | regression_vectors | taxonomy_rows
  | cure_patterns | mcp_roster | selftest_vectors => strength
  | repair_action_rate | b_gate_ready_classes
  | calibration_agreement_rate => gap_fill
  end.

Definition nine_names : list metric_name :=
  [triage_classes; regression_vectors; taxonomy_rows; cure_patterns;
   mcp_roster; selftest_vectors; repair_action_rate;
   b_gate_ready_classes; calibration_agreement_rate].

(* ------------------------------------------------------------------ *)
(* Values and the per-metric order.  Counts live in Z, rate shares     *)
(* live in Q.  Cross-kind comparisons are totalized as incomparable    *)
(* (they cannot arise per metric, and an incomparable pair reads as a  *)
(* drop, never as a pass).                                             *)
(* ------------------------------------------------------------------ *)

Inductive mval : Type := Cnt (n : Z) | Rate (q : Q).

Definition mval_le (a b : mval) : bool :=
  match a, b with
  | Cnt x, Cnt y => (x <=? y)%Z
  | Rate x, Rate y => Qle_bool x y
  | _, _ => false
  end.

Definition mval_eqb (a b : mval) : bool :=
  match a, b with
  | Cnt x, Cnt y => (x =? y)%Z
  | Rate x, Rate y => Qeq_bool x y
  | _, _ => false
  end.

(* Strict drop, s04 target R2 draft form: at-or-below and not equal. *)
Definition mval_lt (a b : mval) : bool :=
  mval_le a b && negb (mval_eqb a b).

Definition reading_val := option mval.

(* judge_gate's four arms (capability_ratchet.py:706-721): None vs None
   is flat; measured vs None is a regression (RED, :714-716); None vs
   measured is a first measurement, a rise (:717-718); measured vs
   measured compares on the per-metric order. *)
Definition le_opt (base fresh : reading_val) : bool :=
  match base, fresh with
  | None, None => true
  | Some _, None => false
  | None, Some _ => true
  | Some a, Some b => mval_le a b
  end.

Definition metric_vals := metric_name -> reading_val.

(* The gate judges per metric over the frozen nine (:726, :933-945).
   This is a per-metric conjunction by construction: no family average
   is ever taken, so no family average can hide a single drop (:33-37). *)
Definition gate_ok (base fresh : metric_vals) : bool :=
  forallb (fun m => le_opt (base m) (fresh m)) nine_names.

(* ------------------------------------------------------------------ *)
(* Append-only ledger chain.  The docs/capability-ratchet.jsonl       *)
(* account is append-only and history is never rewritten: the only    *)
(* legal baseline move is forward (:62-68); GENESIS_PREV_DIGEST       *)
(* (:148); the append face resolves the ledger before anything else   *)
(* (:872-873) and writes exactly one line (:907-918).  Digests and    *)
(* window anchors are byte stand-ins as list nat; the canonical       *)
(* serialization is a real Def, deterministic by construction.        *)
(* face resolves the ledger before anything else (:872-873) and writes *)
(* exactly one line (:907-918).  Digests and window anchors are byte   *)
(* stand-ins as list nat; the canonical serialization is a real Def,   *)
(* deterministic by construction.                                      *)
(* ------------------------------------------------------------------ *)

Definition digest := list nat.
Definition sha_hex := list nat.
Definition genesis_prev : digest := [0%nat].

Record snapshot := {
  sn_from : sha_hex;
  sn_to   : sha_hex;
  sn_body : list nat
}.

Record line := {
  l_seq    : nat;
  l_prev   : digest;
  l_from   : sha_hex;
  l_to     : sha_hex;
  l_digest : digest
}.

(* Canonical serialization of the line payload (seq, prev, window).
   Every recorded digest must equal this (snapshot_digest :607-612
   discipline, modeled as plain bytes). *)
Definition payload_bytes (x : line) : list nat :=
  l_seq x :: length (l_prev x) :: (l_prev x ++ l_from x ++ l_to x).

Definition mk_line (sq : nat) (prev from_ to_ : list nat) : line :=
  {| l_seq := sq; l_prev := prev; l_from := from_; l_to := to_;
     l_digest := sq :: length prev :: (prev ++ from_ ++ to_) |}.

Lemma mk_line_digest_canon :
  forall sq prev from_ to_,
  l_digest (mk_line sq prev from_ to_) =
  payload_bytes (mk_line sq prev from_ to_).
Proof.
  intros sq prev from_ to_. unfold mk_line, payload_bytes. simpl.
  reflexivity.
Defined.
(* GRADE: C - definitional closure; the recorded digest is the canonical
   serialization by construction (snapshot_digest :607-612 discipline),
   certificate face, not counted as a theorem KPI. *)

Definition default_line : line := mk_line 1%nat genesis_prev [] [].

Fixpoint nat_list_eqb (a b : list nat) : bool :=
  match a, b with
  | [], [] => true
  | x :: a', y :: b' => (x =? y)%nat && nat_list_eqb a' b'
  | _, _ => false
  end.

(* The first line must be genesis-shaped and self-consistent (:899-903
   genesis branch: seq = 1, prev = genesis, digest = canonical bytes). *)
Definition genesis_ok (x : line) : bool :=
  (l_seq x =? 1)%nat &&
  nat_list_eqb (l_prev x) genesis_prev &&
  nat_list_eqb (l_digest x) (payload_bytes x).

(* Every later line must chain to its predecessor (:899-903 nonempty
   branch): seq advances by one, prev carries the predecessor digest,
   the window continues from the predecessor's to_sha, digest
   self-consistent. *)
Definition link_ok (x y : line) : bool :=
  (S (l_seq x) =? l_seq y)%nat &&
  nat_list_eqb (l_prev y) (l_digest x) &&
  nat_list_eqb (l_from y) (l_to x) &&
  nat_list_eqb (l_digest y) (payload_bytes y).

(* Forward walk from a chain head: each later line must link to the
   line before it. *)
Fixpoint chain_from (h : line) (l : list line) : bool :=
  match l with
  | [] => true
  | y :: l' => link_ok h y && chain_from y l'
  end.

(* Whole-ledger validity: the first line is genesis-shaped, every later
   line links forward (validate_ledger_line + load_ledger :615-662). *)
Definition chain_ok (l : list line) : bool :=
  match l with
  | [] => true
  | x :: l' => genesis_ok x && chain_from x l'
  end.

(* seal_next (the head-advancing step of :899-903): an empty ledger
   seals its first line at genesis; a nonempty ledger seals after its
   current head line. *)
Definition seal_next (l : list line) (s : snapshot) : line :=
  match l with
  | [] => mk_line 1%nat genesis_prev (sn_from s) (sn_to s)
  | _ => let h := last l default_line in
         mk_line (S (l_seq h)) (l_digest h) (l_to h) (sn_to s)
  end.

(* append_attempt (:889-918): the ledger resolves before anything else;
   a damaged chain is refused, never extended; a sound chain grows by
   exactly one appended line, and appending is the only writing mode
   (:66). *)
Definition append_attempt (l : list line) (s : snapshot) :
  option (list line) :=
  if chain_ok l then Some (l ++ [seal_next l s]) else None.
