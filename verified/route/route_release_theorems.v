(* ==================================================================
   route_release_theorems.v - T3 anti-release certificate for the
   route leaf family (seat leaf-anti-release, wave
   coq-p1a-route-20261215, branch feat/coq-p1a-route).

   Purpose.        SHARED theorem T3: route = release forces the one
                   judged cell (MATCH, G1, HIGH).  Cast on both
                   faces: the function face (local mirror of the
                   frozen six-branch mapping) and the rows face
                   (frozen 27-row literal table).  Delivered: direct
                   implication (conjunction + unique-cell forms),
                   contrapositive (component + cell forms),
                   constructive release decidability, release-row
                   uniqueness over the frozen rows, release-count
                   differential anchor, function-vs-table agreement,
                   scrutiny corollary.
   Dependencies.   Rocq 9.3 stdlib List + sibling route_prelude.vo
                   (four enums, cell, route_eqb, scrutiny_rank).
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
                   GRADE: C x 12 + T-light x 2, zero T-counted, no
                   inflation (table certificates are C-class).
   Build.          Rocq 9.3 only, explicit binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe, single root
                   -Q . "" (bare PATH coqc = retired 9.1, banned).
   ================================================================== *)

From Stdlib Require Import List.
Import ListNotations.

Require Import route_prelude.

(* ------------------------------------------------------------------
   1. Function face: local mirror of the frozen decision mapping.
      Transcribed first-hand from tools/prm_route.py route_of
      (def :313, branches :314-325): verdict first, then grade,
      then confidence.  Scoped to this seat under a release-scoped
      name; the family-wide decide cast is the route-subset
      prelude seat's unit (s02 section 4.1), so sibling casts never
      clash.  Set-carried, transparent.
   ------------------------------------------------------------------ *)

Definition route_of_cell (v : verdict) (g : grade) (c : confidence) : route :=
  match v with
  | MISMATCH => Escalate
  | INSUFFICIENT => Full_audit
  | MATCH =>
      match g with
      | G3 => Full_audit
      | G2 => Spot_check
      | G1 =>
          match c with
          | HIGH => Release
          | MED => Spot_check
          | LOW => Spot_check
          end
      end
  end.

(* The unique release cell, named once (single source of the
   judged-cell literal in this file). *)
Definition release_cell : cell := (MATCH, (G1, HIGH)).

(* Definitional pin: the unique cell routes to release. *)
Theorem release_cell_maps_release : route_of_cell MATCH G1 HIGH = Release.
Proof. reflexivity. Qed.

(* T3, direct implication, conjunction form.  27-case discriminative
   certificate: 26 branches compute to a non-release constructor and
   die by discriminate; the survivor is the unique release cell. *)
Theorem release_forces_conj :
  forall (v : verdict) (g : grade) (c : confidence),
    route_of_cell v g c = Release -> v = MATCH /\ g = G1 /\ c = HIGH.
Proof.
  intros v g c H.
  destruct v; destruct g; destruct c; cbn in H;
    solve [discriminate H | split; [reflexivity | split; reflexivity]].
Qed.

(* T3, direct implication, unique-cell form. *)
Theorem release_forces_cell :
  forall (v : verdict) (g : grade) (c : confidence),
    route_of_cell v g c = Release -> (v, (g, c)) = release_cell.
Proof.
  intros v g c H.
  destruct (release_forces_conj v g c H) as [Hv [Hg Hc]].
  rewrite Hv, Hg, Hc. reflexivity.
Qed.

(* T3, contrapositive, component form. *)
Theorem release_contrapositive :
  forall (v : verdict) (g : grade) (c : confidence),
    v <> MATCH \/ g <> G1 \/ c <> HIGH -> route_of_cell v g c <> Release.
Proof.
  intros v g c Hne Hrel.
  destruct (release_forces_conj v g c Hrel) as [Hv [Hg Hc]].
  destruct Hne as [Hv' | [Hg' | Hc']].
  - exact (Hv' Hv).
  - exact (Hg' Hg).
  - exact (Hc' Hc).
Qed.

(* T3, contrapositive, cell form (the logical contrapositive of the
   unique-cell statement). *)
Theorem release_contrapositive_cell :
  forall z : cell, z <> release_cell ->
    route_of_cell (fst z) (fst (snd z)) (snd (snd z)) <> Release.
Proof.
  intros [v [g c]] Hne Hrel.
  apply Hne. exact (release_forces_cell v g c Hrel).
Qed.

(* Constructive decidability of the release face: the disjunction is
   decided by enum destruct alone, no classical machinery. *)
Theorem release_dec :
  forall (v : verdict) (g : grade) (c : confidence),
    route_of_cell v g c = Release \/ route_of_cell v g c <> Release.
Proof.
  intros v g c.
  destruct v; destruct g; destruct c; cbn;
    solve [left; reflexivity | right; intros Hc; discriminate Hc].
Qed.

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
Qed.

(* ------------------------------------------------------------------
   2. Rows face: the frozen 27-row table, transcribed verbatim in
      source row order from tools/prm_route.py GRID27 (:275 opens
      the tuple, rows :276-302, :303 closes it; GRID27_DIST :304
      pins the distribution 1/5/12/9).  The table is a literal
      vector, never derived from route_of_cell: a table computed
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
   prelude route_eqb). *)
Definition is_release_row (z : rrow) : bool := route_eqb (snd z) Release.

Lemma is_release_row_true :
  forall z : rrow, snd z = Release -> is_release_row z = true.
Proof.
  intros z H. unfold is_release_row. rewrite H. reflexivity.
Qed.

(* Differential anchor bite 1: the frozen table has 27 rows. *)
Theorem row27_length : length row27 = 27.
Proof. reflexivity. Qed.

(* Differential anchor bite 2 (GRID27_DIST :304 "release": 1):
   filtering the frozen table for release rows yields exactly one. *)
Theorem release_rows_count_one : length (filter is_release_row row27) = 1.
Proof. reflexivity. Qed.

(* Differential anchor bite 3: that one release row is the unique
   judged cell (MATCH, G1, HIGH), kernel-computed over the literal. *)
Theorem release_rows_singleton :
  filter is_release_row row27 = [release_row].
Proof. reflexivity. Qed.

(* Function-vs-table agreement: routing every frozen row through the
   function face reproduces the table column, computed row by row by
   the kernel. *)
Definition row_function_route (z : rrow) : route :=
  route_of_cell (fst (fst z)) (fst (snd (fst z))) (snd (snd (fst z))).
Definition row_table_route (z : rrow) : route := snd z.

Theorem row27_agrees_function :
  map row_function_route row27 = map row_table_route row27.
Proof. reflexivity. Qed.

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
Qed.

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
Qed.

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
