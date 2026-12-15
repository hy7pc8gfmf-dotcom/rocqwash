(* ==================================================================
   P1a route determinism leaf: theorem face T2 of the route leaf
   family (seat leaf-T2-determinism, 2026-12-15; branch
   feat/coq-p1a-route).

   Purpose.        Determinism of the frozen route surface: the same
                   judged triple (verdict, grade, confidence) always
                   yields the same route, stated in the per-cell
                   decide equivalence form.  Two independent Set faces
                   are cast here: route_decide (six-branch mirror of
                   the pure mapping route_of) and det_grid27_route
                   (the 27-cell frozen expectation table, transcribed
                   literally, never derived from route_decide).  The
                   agreement theorem pins the two faces cell by cell
                   over all 27 cells; the transport and eliminator
                   theorems hand downstream consumers the same-triple
                   same-route bridge in usable equation form.
   Dependencies.   verified/route/route_prelude.v (four enums, eqb
                   faces, frozen enum lists, covers, grid aids);
                   Rocq 9.3 stdlib List and ListNotations.  No
                   external package.
   Benchmark.      rocqwash tools/prm_route.py read first-hand on
                   2026-12-15: route_of :313-328 (six branches),
                   GRID27 :275-303 (frozen 27-cell expectation table
                   in source order), GRID27_DIST :304 (1/5/12/9).
                   Python ids spot-check and full-audit carry hyphens
                   and are spelled Spot_check and Full_audit as Coq
                   constructors (prelude header convention).  Boundary
                   notes: the basis strings returned by route_of are
                   audit prose, not enum values, and are not mirrored;
                   the SEAT-FAILED / route_input double domain belongs
                   to the arbitrate seats, not to this judged-triple
                   face.
   Constructivity. Born-clean path A: both model faces and every
                   statement are Set-carried; zero
                   Axiom, zero Admitted, zero Abort, zero Unset
                   Checking; every Definition is transparent
                   (Defined semantics); the
                   Prop sort appears only as the ambient sort of
                   equality proof bridges; grades recorded per Qed
                   (C for definitional closes, T-light for
                   single-step transports); every theorem audited by
                   Print Assumptions in the file tail (expected
                   Closed under the global context).
   Build.          Rocq 9.3 only, explicit binary under
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same root);
                   the bare PATH name is banned (retired generation
                   9.1.0).
   ================================================================== *)

From Stdlib Require Import List.
Import ListNotations.
Require Import route_prelude.

(* ------------------------------------------------------------------
   1. Model face A: route_decide, the six-branch pure mapping.
      Mirror of route_of (tools/prm_route.py:313-328), branches read
      first-hand on 2026-12-15; the tool normalizes and validates
      tokens before route_of runs, so the mapping domain is the
      pre-validated judged triple.  The claimed route on an
      ambiguous cell is always the higher-scrutiny one (spot-check
      or full-audit), and only MATCH at G1 with HIGH confidence
      releases; this asymmetry is part of the frozen semantics and
      is preserved row for row.
   ------------------------------------------------------------------ *)

Definition route_decide (v : verdict) (g : grade) (c : confidence) : route :=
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

(* ------------------------------------------------------------------
   2. Model face B: det_grid27_route, the frozen 27-cell expectation
      table in match form, transcribed literally row by row from
      GRID27 (tools/prm_route.py:275-303) in source order.  The
      Python source states the same discipline at :267-270: a table
      computed from the function it tests would assert nothing, so
      this face is transcribed, never derived.
   ------------------------------------------------------------------ *)

Definition det_grid27_route (v : verdict) (g : grade) (c : confidence) : route :=
  match v, g, c with
  | MISMATCH, G1, HIGH => Escalate
  | MISMATCH, G1, MED => Escalate
  | MISMATCH, G1, LOW => Escalate
  | MISMATCH, G2, HIGH => Escalate
  | MISMATCH, G2, MED => Escalate
  | MISMATCH, G2, LOW => Escalate
  | MISMATCH, G3, HIGH => Escalate
  | MISMATCH, G3, MED => Escalate
  | MISMATCH, G3, LOW => Escalate
  | INSUFFICIENT, G1, HIGH => Full_audit
  | INSUFFICIENT, G1, MED => Full_audit
  | INSUFFICIENT, G1, LOW => Full_audit
  | INSUFFICIENT, G2, HIGH => Full_audit
  | INSUFFICIENT, G2, MED => Full_audit
  | INSUFFICIENT, G2, LOW => Full_audit
  | INSUFFICIENT, G3, HIGH => Full_audit
  | INSUFFICIENT, G3, MED => Full_audit
  | INSUFFICIENT, G3, LOW => Full_audit
  | MATCH, G1, HIGH => Release
  | MATCH, G1, MED => Spot_check
  | MATCH, G1, LOW => Spot_check
  | MATCH, G2, HIGH => Spot_check
  | MATCH, G2, MED => Spot_check
  | MATCH, G2, LOW => Spot_check
  | MATCH, G3, HIGH => Full_audit
  | MATCH, G3, MED => Full_audit
  | MATCH, G3, LOW => Full_audit
  end.

(* ------------------------------------------------------------------
   3. Theorem T2, generic determinism face: same triple, same route.
      route_decide is a pure Set-level function, so equal inputs
      carry equal outputs by definitional equality after
      substitution.  Grade T-light (single substitution plus a
      definitional close).
   ------------------------------------------------------------------ *)

Theorem route_decide_deterministic :
  forall (v1 v2 : verdict) (g1 g2 : grade) (c1 c2 : confidence),
    v1 = v2 -> g1 = g2 -> c1 = c2 ->
    route_decide v1 g1 c1 = route_decide v2 g2 c2.
Proof.
  intros v1 v2 g1 g2 c1 c2 Hv Hg Hc.
  subst.
  reflexivity.
Qed.

(* ------------------------------------------------------------------
   4. Theorem T2, per-cell decide equivalence form: the frozen table
      and the decide mapping agree on every one of the 27 cells.
      One subgoal per cell; each cell is a definitional close
      comparing the two independently transcribed faces, so any
      transcription drift on either side breaks this theorem.  The
      converse direction is eq_sym of this theorem.  Grade C
      (per-cell computational certificate, 27 definitional closes).
   ------------------------------------------------------------------ *)

Theorem route_decide_grid27_agrees :
  forall (v : verdict) (g : grade) (c : confidence),
    det_grid27_route v g c = route_decide v g c.
Proof.
  intros v g c.
  destruct v; destruct g; destruct c; reflexivity.
Qed.

(* ------------------------------------------------------------------
   5. Transport: any route equation witnessed against the frozen
      table transports to the decide mapping.  This is the bridge
      downstream seats use to convert a cell lookup into a decided
      route without re-deriving the table.  Grade T-light (one
      rewrite plus symmetry and a single apply).
   ------------------------------------------------------------------ *)

Theorem route_decide_transport :
  forall (v : verdict) (g : grade) (c : confidence) (r : route),
    det_grid27_route v g c = r -> route_decide v g c = r.
Proof.
  intros v g c r H.
  rewrite <- H.
  symmetry.
  apply route_decide_grid27_agrees.
Qed.

(* ------------------------------------------------------------------
   6. Eliminator: two computations over the same triple meet in one
      route.  This is the same-triple same-route statement in the
      equation form a consumer needs: given two route equations
      against the frozen table for the same triple, the routes are
      equal.  Grade T-light (two rewrites plus a definitional
      close).
   ------------------------------------------------------------------ *)

Theorem route_decide_same_triple_same_route :
  forall (v : verdict) (g : grade) (c : confidence) (r1 r2 : route),
    det_grid27_route v g c = r1 ->
    det_grid27_route v g c = r2 ->
    r1 = r2.
Proof.
  intros v g c r1 r2 H1 H2.
  rewrite <- H1, <- H2.
  reflexivity.
Qed.

(* ------------------------------------------------------------------
   7. Vocabulary closure: every decided route lands in the frozen
      four-value route vocabulary of the prelude (consumes
      route_prelude routes_cover).  Grade T-light (single
      full-parameter exact, fusion form).
   ------------------------------------------------------------------ *)

Theorem route_decide_in_vocabulary :
  forall (v : verdict) (g : grade) (c : confidence),
    member_eqb route_eqb (route_decide v g c) routes = true.
Proof.
  intros v g c.
  exact (routes_cover (route_decide v g c)).
Qed.

(* ------------------------------------------------------------------
   8. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global
      context"; any axiom hit is a red-line failure and stops the
      leg.
   ------------------------------------------------------------------ *)

Print Assumptions route_decide_deterministic.
Print Assumptions route_decide_grid27_agrees.
Print Assumptions route_decide_transport.
Print Assumptions route_decide_same_triple_same_route.
Print Assumptions route_decide_in_vocabulary.
