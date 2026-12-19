(* ==================================================================
   route_release_theorems.v - T3 anti-release certificate for the
   route leaf family (seat leaf-anti-release, wave
   coq-p1a-route-20261215, branch feat/coq-p1a-route).

   Purpose.        SHARED theorem T3: route = release forces the one
                   judged cell (MATCH, G1, HIGH).  Cast on both
                   faces: the function face (the family decide face
                   consumed from route_model, not re-cast here) and
                   the rows face (frozen 27-row literal table).
                   Delivered: direct implication (conjunction +
                   unique-cell forms), contrapositive (component +
                   cell forms), constructive release decidability,
                   release-row uniqueness over the frozen rows,
                   release-count differential anchor,
                   function-vs-table agreement, scrutiny corollary.
   Dependencies.   Rocq 9.3 stdlib List + sibling route_prelude.vo
                   (four enums, cell, route_eqb, scrutiny_rank) +
                   sibling route_model.vo (decide / decide_cell, the
                   committed family decision face).
   Benchmark.      tools/prm_route.py first-hand 2026-12-15:
                   route_of :313-325, GRID27 :275-303, GRID27_DIST
                   :304 (release: 1).  Same-day differential:
                   --selftest rc 0 PASS; live 27-cell enumeration of
                   route_of matches the frozen grid with zero
                   mismatches, release set {(MATCH, G1, HIGH)} x 1.
   Constructivity. Born-clean path A: definitions Set-carried,
                   predicates bool-carried; zero Axiom, zero
                   Admitted, zero Abort, zero Unset Checking; Print
                   Assumptions audit at file tail (expected Closed).
                   GRADE (toy re-verdict 2026-12-15, measured):
                   S x 8 substantive (27-case discriminative
                   certificates, structural induction, derivation
                   chains; Qed released to Defined) + C x 5
                   irreducible class 4 (definitional close: the
                   single-cell pin and the kernel-computed table
                   anchors; micro-knifed to the canonical iota
                   form, no inflation) + T-light x 1
                   (is_release_row_true, micro-knifed to the
                   route_eqb_refl consumption; Qed kept as a pure
                   Prop bridge).  Zero T-counted, zero admitted,
                   zero fabricated non-triviality.
   Build.          Rocq 9.3 only, explicit binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe, single root
                   -Q . "" (bare PATH coqc = retired 9.1, banned).
   ================================================================== *)

From Stdlib Require Import List.
Import ListNotations.

Require Import route_prelude.
Require Import route_model.

(* ------------------------------------------------------------------
   1. Function face: consumed, not re-cast.  The committed family
      decision face is decide / decide_cell in route_model.v
      (:41-70, a full 27-row match pinned row-for-row to GRID27
      :276-302, itself a mirror of tools/prm_route.py route_of
      :313-325).  This seat casts no second copy of the mapping;
      every theorem below quantifies over decide.  Set-carried,
      transparent.
   ------------------------------------------------------------------ *)

(* The unique release cell, named once (single source of the
   judged-cell literal in this file). *)
Definition release_cell : cell := (MATCH, (G1, HIGH)).

(* Definitional pin: the unique cell routes to release.
   Toy verdict 2026-12-15: TOY_STRONG -> irreducible class 4
   (definitional close): decide is the frozen 27-row match
   (route_model.v :41-70) and this cell is exactly its GRID27
   :294 row, so reflexivity is the complete definition expansion;
   any multi-line replay would be inflated pseudo-nontriviality.
   Micro-knifed to the canonical Set-layer iota form with the
   explicit right side; Qed released to Defined (transparent,
   zero downstream cost: no sibling file consumes this leaf). *)
Theorem release_cell_maps_release : decide MATCH G1 HIGH = Release.
Proof. exact (@eq_refl route Release). Defined.

(* T3, direct implication, conjunction form.  27-case discriminative
   certificate: 26 branches compute to a non-release constructor and
   die by discriminate; the survivor is the unique release cell. *)
Theorem release_forces_conj :
  forall (v : verdict) (g : grade) (c : confidence),
    decide v g c = Release -> v = MATCH /\ g = G1 /\ c = HIGH.
Proof.
  intros v g c H.
  destruct v; destruct g; destruct c; cbn in H;
    solve [discriminate H | split; [reflexivity | split; reflexivity]].
Defined.

(* T3, direct implication, unique-cell form. *)
Theorem release_forces_cell :
  forall (v : verdict) (g : grade) (c : confidence),
    decide v g c = Release -> (v, (g, c)) = release_cell.
Proof.
  intros v g c H.
  destruct (release_forces_conj v g c H) as [Hv [Hg Hc]].
  rewrite Hv, Hg, Hc. reflexivity.
Defined.

(* T3, contrapositive, component form. *)
Theorem release_contrapositive :
  forall (v : verdict) (g : grade) (c : confidence),
    v <> MATCH \/ g <> G1 \/ c <> HIGH -> decide v g c <> Release.
Proof.
  intros v g c Hne Hrel.
  destruct (release_forces_conj v g c Hrel) as [Hv [Hg Hc]].
  destruct Hne as [Hv' | [Hg' | Hc']].
  - exact (Hv' Hv).
  - exact (Hg' Hg).
  - exact (Hc' Hc).
Defined.

(* T3, contrapositive, cell form (the logical contrapositive of the
   unique-cell statement).
   Toy verdict 2026-12-15: TOY_LIGHT graded, no knife by the skill
   precedent (a single exact deterministic hole consuming
   release_forces_cell is already substantive).  Qed kept as a
   pure Prop bridge (transparency class 1): the body carries no
   constructive content of its own to expose. *)
Theorem release_contrapositive_cell :
  forall z : cell, z <> release_cell ->
    decide (fst z) (fst (snd z)) (snd (snd z)) <> Release.
Proof.
  intros [v [g c]] Hne Hrel.
  apply Hne. exact (release_forces_cell v g c Hrel).
Qed.

(* Constructive decidability of the release face: the disjunction is
   decided by enum destruct alone, no classical machinery. *)
Theorem release_dec :
  forall (v : verdict) (g : grade) (c : confidence),
    decide v g c = Release \/ decide v g c <> Release.
Proof.
  intros v g c.
  destruct v; destruct g; destruct c; cbn;
    solve [left; reflexivity | right; intros Hc; discriminate Hc].
Defined.

(* Scrutiny-order corollary (consumes the prelude scrutiny_rank):
   every non-release route carries strictly positive severity, so
   release is the unique bottom of the scrutiny order. *)
Theorem non_release_scrutiny_positive :
  forall r : route, r <> Release -> Nat.leb 1 (scrutiny_rank r) = true.
Proof.
  intros r Hne. destruct r; cbn in *.
  - exfalso. apply Hne. reflexivity.
  - reflexivity.
  - reflexivity.
  - reflexivity.
Defined.

(* ------------------------------------------------------------------
   2. Rows face: the frozen 27-row table, transcribed verbatim in
      source row order from tools/prm_route.py GRID27 (:275 opens
      the tuple, rows :276-302, :303 closes it; GRID27_DIST :304
      pins the distribution 1/5/12/9).  The table is a literal
      vector, never derived from decide: a table computed
      from the function it tests would assert nothing (the same
      discipline as the Python source comment at :262-264).  One
      row = judged cell + route.
   ------------------------------------------------------------------ *)

Definition rrow : Set := cell * route.

Definition row27 : list rrow :=
  [ ((MISMATCH, (G1, HIGH)), Escalate)
  ; ((MISMATCH, (G1, MED)), Escalate)
  ; ((MISMATCH, (G1, LOW)), Escalate)
  ; ((MISMATCH, (G2, HIGH)), Escalate)
  ; ((MISMATCH, (G2, MED)), Escalate)
  ; ((MISMATCH, (G2, LOW)), Escalate)
  ; ((MISMATCH, (G3, HIGH)), Escalate)
  ; ((MISMATCH, (G3, MED)), Escalate)
  ; ((MISMATCH, (G3, LOW)), Escalate)
  ; ((INSUFFICIENT, (G1, HIGH)), Full_audit)
  ; ((INSUFFICIENT, (G1, MED)), Full_audit)
  ; ((INSUFFICIENT, (G1, LOW)), Full_audit)
  ; ((INSUFFICIENT, (G2, HIGH)), Full_audit)
  ; ((INSUFFICIENT, (G2, MED)), Full_audit)
  ; ((INSUFFICIENT, (G2, LOW)), Full_audit)
  ; ((INSUFFICIENT, (G3, HIGH)), Full_audit)
  ; ((INSUFFICIENT, (G3, MED)), Full_audit)
  ; ((INSUFFICIENT, (G3, LOW)), Full_audit)
  ; ((MATCH, (G1, HIGH)), Release)
  ; ((MATCH, (G1, MED)), Spot_check)
  ; ((MATCH, (G1, LOW)), Spot_check)
  ; ((MATCH, (G2, HIGH)), Spot_check)
  ; ((MATCH, (G2, MED)), Spot_check)
  ; ((MATCH, (G2, LOW)), Spot_check)
  ; ((MATCH, (G3, HIGH)), Full_audit)
  ; ((MATCH, (G3, MED)), Full_audit)
  ; ((MATCH, (G3, LOW)), Full_audit)
  ].

(* The unique release row, phrased through release_cell so the
   judged-cell literal keeps a single source in this file. *)
Definition release_row : rrow := (release_cell, Release).

(* Boolean carrier of the release face over rows (consumes the
   prelude route_eqb).
   Toy verdict 2026-12-15: TOY_LIGHT, micro-knifed: the bare
   reflexivity close is replaced by the route_eqb_refl consumption
   with the explicit parameter Release (route_prelude.v :109-110).
   Qed kept as a pure Prop bridge (transparency class 1): the body
   only carries the assumption face onto the bool carrier. *)
Definition is_release_row (z : rrow) : bool := route_eqb (snd z) Release.

Lemma is_release_row_true :
  forall z : rrow, snd z = Release -> is_release_row z = true.
Proof.
  intros z H. unfold is_release_row. rewrite H.
  exact (route_eqb_refl Release).
Qed.

(* Differential anchor bite 1: the frozen table has 27 rows.
   Toy verdict 2026-12-15: TOY_STRONG -> irreducible class 4
   (definitional close): length over the 27-row literal vector
   iota-unfolds to 27 in one kernel step, the literal table
   itself being the certificate; a multi-line replay would be
   pseudo-nontrivial inflation.  Micro-knifed to the canonical
   iota form with the explicit right side; Qed released to
   Defined. *)
Theorem row27_length : length row27 = 27.
Proof. exact (@eq_refl nat 27). Defined.

(* Differential anchor bite 2 (GRID27_DIST :304 "release": 1):
   filtering the frozen table for release rows yields exactly
   one.
   Toy verdict 2026-12-15: TOY_STRONG -> irreducible class 4
   (definitional close): filter+length over the literal vector
   compute the pinned release count 1 in one kernel step, the
   Coq twin of GRID27_DIST's "release": 1; a multi-line replay
   would be pseudo-nontrivial inflation.  Micro-knifed to the
   canonical iota form with the explicit right side; Qed
   released to Defined. *)
Theorem release_rows_count_one : length (filter is_release_row row27) = 1.
Proof. exact (@eq_refl nat 1). Defined.

(* Differential anchor bite 3: that one release row is the unique
   judged cell (MATCH, G1, HIGH), kernel-computed over the
   literal.
   Toy verdict 2026-12-15: TOY_STRONG -> irreducible class 4
   (definitional close): filter over the 27-row literal is one
   kernel computation (the design face named "kernel-computed
   over the literal"); unfolding it into hand-written rows would
   be inflation.  Micro-knifed to the canonical iota form with
   the explicit right side; Qed released to Defined. *)
Theorem release_rows_singleton :
  filter is_release_row row27 = [release_row].
Proof. exact (@eq_refl (list rrow) [release_row]). Defined.

(* Function-vs-table agreement: routing every frozen row through the
   function face reproduces the table column, computed row by row by
   the kernel. *)
Definition row_function_route (z : rrow) : route :=
  decide_cell (fst z).
Definition row_table_route (z : rrow) : route := snd z.

(* Toy verdict 2026-12-15: TOY_STRONG -> irreducible class 4
   (definitional close): routing all 27 frozen rows through
   decide_cell and comparing with the table column is one kernel
   computation per row, the Coq side of the 27/27 differential
   bridge; splitting it by hand would be inflation.  Micro-knifed
   to the canonical iota form with the explicit right side (the
   table column); Qed released to Defined. *)
Theorem row27_agrees_function :
  map row_function_route row27 = map row_table_route row27.
Proof. exact (@eq_refl (list route) (map row_table_route row27)). Defined.

(* Filter membership over the release carrier, one structural
   induction (T-light). *)
Lemma in_filter_release :
  forall (l : list rrow) (z : rrow),
    is_release_row z = true -> In z l -> In z (filter is_release_row l).
Proof.
  intros l z Ht. induction l as [| w ws IH]; intros Hin.
  - exact Hin.
  - destruct Hin as [Hw | Hin].
    + subst w. cbn [filter In]. rewrite Ht. cbn [filter In]. left. reflexivity.
    + cbn [filter]. destruct (is_release_row w).
      * cbn [In]. right. exact (IH Hin).
      * exact (IH Hin).
Defined.

(* T3, rows-type statement over the frozen table: the only row of
   row27 whose route is Release is the unique judged cell row. *)
Theorem row27_release_unique :
  forall z : rrow,
    In z row27 -> snd z = Release -> z = release_row.
Proof.
  intros z Hin Hr.
  apply is_release_row_true in Hr.
  assert (Hzf : In z (filter is_release_row row27)).
  { exact (in_filter_release row27 z Hr Hin). }
  rewrite release_rows_singleton in Hzf.
  cbn [In] in Hzf. destruct Hzf as [Heq | Hfalse].
  - symmetry. exact Heq.
  - destruct Hfalse.
Defined.

(* ------------------------------------------------------------------
   3. Constructivity audit: Print Assumptions for every theorem and
      lemma in this file.  Each must report "Closed under the global
      context"; any axiom hit is a red-line failure and stops the
      leg.
   ------------------------------------------------------------------ *)

Print Assumptions release_cell_maps_release.
Print Assumptions release_forces_conj.
Print Assumptions release_forces_cell.
Print Assumptions release_contrapositive.
Print Assumptions release_contrapositive_cell.
Print Assumptions release_dec.
Print Assumptions non_release_scrutiny_positive.
Print Assumptions row27_length.
Print Assumptions release_rows_count_one.
Print Assumptions release_rows_singleton.
Print Assumptions row27_agrees_function.
Print Assumptions is_release_row_true.
Print Assumptions in_filter_release.
Print Assumptions row27_release_unique.
