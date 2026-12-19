(* ==================================================================
   P1a route totality + coverage leaf: theorem faces T1 and T7 of the
   route leaf family (seat leaf-total-coverage, 2026-12-15; branch
   feat/coq-p1a-route).

   Purpose.        T1 route_total: the shared decision function is
                   total over the judged-triple domain with no leak
                   (every decided route stays in the frozen
                   four-value vocabulary), and the 27-cell
                   enumeration reduces cell by cell to a frozen
                   expectation vector.  T7 coverage completeness:
                   the enumeration is bidirectional, so every route
                   value is realized by some concrete cell, with the
                   realizing cell given as a computed witness that is
                   itself a certified member of the grid.
   Dependencies.   verified/route/route_prelude.v (four enums, eqb
                   faces, frozen enum lists, covers, grid27 aids) +
                   verified/route/route_model.v (decide over the
                   shared face, decide_cell wrapper).  Rocq 9.3
                   stdlib List only, no external package.
   Benchmark.      rocqwash tools/prm_route.py read first-hand on
                   2026-12-15: GRID27 :275-303 (frozen 27-cell
                   expectation table, row anchors :276-:302 quoted
                   per entry below), GRID27_DIST :304 (release 1 /
                   spot-check 5 / full-audit 12 / escalate 9),
                   route_of :313-328.  Python ids spot-check and
                   full-audit are spelled Spot_check and Full_audit
                   (hyphen is not a legal Coq identifier character).
                   Boundary: T2 determinism lives in
                   route_det_theorems.v, T4 monotone in
                   route_mono_theorems.v, release_iff and the
                   distribution certificates in the grid-cert seat;
                   SEAT-FAILED / route_input belongs to the
                   arbitrate seats.  This file casts totality and
                   coverage only.
   Constructivity. Born-clean path A: the frozen vector and the
                   witness are transparent Definitions; every
                   statement is an equation or boolean membership
                   over Set-carried terms, the Prop sort appears
                   only as the ambient sort of the proof bridges;
                   zero Axiom, zero Admitted, zero Abort, zero Unset
                   Checking; grades recorded per Qed (C for
                   definitional closes, T-light for single-step
                   certificates; zero KPI-counted T per the schedule
                   iron rule for GRID27 pinning faces); every theorem
                   audited by Print Assumptions at the file tail
                   (expected Closed under the global context).
   Build.          Rocq 9.3 only, explicit binary under
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same
                   root); the bare PATH name is banned (retired
                   generation 9.1.0).
   ================================================================== *)

From Stdlib Require Import List.
Import ListNotations.
Require Import route_prelude.
Require Import route_model.

(* ------------------------------------------------------------------
   1. T1 route_total: no-leak totality over the shared decide face.
      Domain coverage rides the prelude enumeration (grid27_complete:
      every triple is a member of the 27-cell grid) plus the codomain
      face stated here: whatever triple is decided, the decided route
      lands in the frozen four-value route vocabulary.  Consumes the
      prelude routes_cover in full-parameter fusion form.  Grade
      T-light (single exact, fusion form).
   ------------------------------------------------------------------ *)

Theorem route_total : forall (v : verdict) (g : grade) (c : confidence),
  member_eqb route_eqb (decide v g c) routes = true.
Proof.
  intros v g c.
  exact (routes_cover (decide v g c)).
Qed.

(* ------------------------------------------------------------------
   2. The frozen expectation vector, transcribed literally from
      GRID27 (tools/prm_route.py:276-:302) in grid27 enumeration
      order (the prelude cross order: the MATCH row first, then
      MISMATCH, then INSUFFICIENT).  Per the frozen-table law
      (prm_route.py:267-270: a table computed from the function it
      tests would assert nothing) this vector is transcribed, never
      derived from decide; each entry carries its GRID27 row anchor.
      Row counts: Release 1, Spot_check 5, Full_audit 12, Escalate 9
      (= GRID27_DIST :304).
   ------------------------------------------------------------------ *)

Definition expected27 : list route :=
  [ Release;                              (* GRID27 :294 *)
    Spot_check; Spot_check;               (* GRID27 :295-:296 *)
    Spot_check; Spot_check; Spot_check;   (* GRID27 :297-:299 *)
    Full_audit; Full_audit; Full_audit;   (* GRID27 :300-:302 *)
    Escalate; Escalate; Escalate;         (* GRID27 :276-:278 *)
    Escalate; Escalate; Escalate;         (* GRID27 :279-:281 *)
    Escalate; Escalate; Escalate;         (* GRID27 :282-:284 *)
    Full_audit; Full_audit; Full_audit;   (* GRID27 :285-:287 *)
    Full_audit; Full_audit; Full_audit;   (* GRID27 :288-:290 *)
    Full_audit; Full_audit; Full_audit ]. (* GRID27 :291-:293 *)

(* ------------------------------------------------------------------
   3. T1 per-cell reducibility bite: mapping the shared decide_cell
      over the whole 27-cell grid computes to the frozen vector in
      one kernel reduction.  Any drift in either the decide rows
      (route_model.v) or this transcription breaks the equality, so
      the theorem pins the shared face against an independent
      literal table on all 27 cells.  This is the Coq side of the
      differential bridge (SHARED section 0.4: Coq Compute over all
      27 cells x Python 27-cell measured enumeration, cell by
      cell).  Grade C (definitional close; the kernel carries the
      27 reductions).
   ------------------------------------------------------------------ *)

Theorem route_grid27_computes : map decide_cell grid27 = expected27.
Proof.
  reflexivity.
Qed.

(* ------------------------------------------------------------------
   4. T7 witness: the realizing cell for each route value, chosen
      from the frozen table rows and spelled as a transparent
      Definition (Release rides the only release row GRID27 :294;
      Spot_check the :295 row; Full_audit the :285 row; Escalate the
      :276 row).
   ------------------------------------------------------------------ *)

Definition witness_cell (r : route) : cell :=
  match r with
  | Release => (MATCH, (G1, HIGH))            (* GRID27 :294 *)
  | Spot_check => (MATCH, (G1, MED))          (* GRID27 :295 *)
  | Full_audit => (INSUFFICIENT, (G1, HIGH))  (* GRID27 :285 *)
  | Escalate => (MISMATCH, (G1, HIGH))        (* GRID27 :276 *)
  end.

(* ------------------------------------------------------------------
   5. T7 coverage completeness (proof-bridge form): every route
      value is realized by some concrete cell, the witness supplied
      by computation.  Grade T-light (exists introduction plus four
      definitional closes).
   ------------------------------------------------------------------ *)

Theorem route_coverage_complete : forall (r : route),
  exists z : cell, decide_cell z = r.
Proof.
  intros r.
  destruct r.
  - exists (witness_cell Release). reflexivity.
  - exists (witness_cell Spot_check). reflexivity.
  - exists (witness_cell Full_audit). reflexivity.
  - exists (witness_cell Escalate). reflexivity.
Qed.

(* ------------------------------------------------------------------
   6. T7 Set face: every route value sits in the decided image of
      the grid (boolean membership over map decide_cell grid27).
      This is the bidirectional companion of T1: T1 sends every
      cell into the vocabulary, this sends every vocabulary value
      back to a cell.  Grade C (four definitional closes; the
      kernel runs the membership scan over the 27-element image).
   ------------------------------------------------------------------ *)

Theorem route_bidi : forall (r : route),
  member_eqb route_eqb r (map decide_cell grid27) = true.
Proof.
  intros r.
  destruct r; reflexivity.
Qed.

(* ------------------------------------------------------------------
   7. Witness certification: each realizing cell is itself a member
      of the 27-cell grid, so the backward direction of the
      enumeration is witnessed inside the enumeration domain, not
      outside it.  Grade C (four definitional closes; the kernel
      runs the grid membership scan).
   ------------------------------------------------------------------ *)

Theorem witness_in_grid27 : forall (r : route),
  grid_member (witness_cell r) = true.
Proof.
  intros r.
  destruct r; reflexivity.
Qed.

(* ------------------------------------------------------------------
   8. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global
      context"; any axiom hit is a red-line failure and stops the
      leg.
   ------------------------------------------------------------------ *)

Print Assumptions route_total.
Print Assumptions route_grid27_computes.
Print Assumptions route_coverage_complete.
Print Assumptions route_bidi.
Print Assumptions witness_in_grid27.
