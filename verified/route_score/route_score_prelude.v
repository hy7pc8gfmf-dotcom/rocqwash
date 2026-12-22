(* ==================================================================
   BP-01 rt_f_floor leaf 1/4: shared four-value verdict bridge
   (seat BP-01-rt-f-floor, wave coq-keep7-20261215; branch
   feat/coq-p1bc, HEAD 5d7ab37; cast 2026-12-15 19:31 +0800).

   Purpose.        The shared verdict face that route_prelude.v:68-73
                   promised under the name route_input: one four-value
                   enumeration SV_MATCH / SV_MISMATCH / SV_INSUFFICIENT /
                   SV_SEAT_FAILED, the route-side projection
                   (option-shaped, honest about the judged/seat-failed
                   gap), the score-side projection, and the score-side
                   inverse.  Pure maps; extend, never redefine: no
                   existing leaf is touched.
   Dependencies.   verified/route/route_prelude.v (three-value
                   verdict, grade, confidence, route).  verified/score/
                   score_model.v (four-value verdict, row record).
                   Rocq 9.3 stdlib only otherwise; no external package.
   Benchmark.      tools/prm_route.py:250-252 (VERDICTS three-tuple),
                   :255 (SEAT_FAILED "SEAT-FAILED"), :256 (ROUTE_VERDICTS
                   = VERDICTS + SEAT_FAILED); tools/prm_score.py:182-186
                   (REFUSAL names the external word "INSUFFICIENT",
                   VERDICTS four-tuple).  All anchors re-read first-hand
                   2026-12-15 this seat.  Source target: s13 T-F1,
                   folded into BP-01 by the red team (blueprint 3.1).
   Constructivity. Born-clean path A: every named construction
                   Set-carried; zero Axiom, zero Admitted, zero Abort,
                   zero Unset Checking; Prop only as the proof bridge
                   over Set-level equations; every theorem audited by
                   Print Assumptions at the file tail (expected Closed).
   Build.          Rocq 9.3 explicit binary only:
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same root);
                   bare PATH name banned (retired 9.1).  Loadpath:
                   -Q verified/route "" -Q verified/score ""
                   -Q verified/route_score "".
   ================================================================== *)

Require route_prelude.
Require score_model.

(* ------------------------------------------------------------------
   1. The shared verdict domain, four values.  The route side keeps
      SEAT-FAILED outside its VERDICTS word table (prm_route.py:250
      vs :255-256) and the score side carries all four (prm_score.py:
      182-186), so one shared enumeration here projects into each
      side; the route-side projection is option-shaped because the
      seat-failure state has no route-side verdict value.
   ------------------------------------------------------------------ *)

Inductive shared_verdict : Set :=
| SV_MATCH : shared_verdict
| SV_MISMATCH : shared_verdict
| SV_INSUFFICIENT : shared_verdict
| SV_SEAT_FAILED : shared_verdict.

(* ------------------------------------------------------------------
   2. Route-side projection.  Judged values map into the route-side
      three-value verdict; SV_SEAT_FAILED maps to None.  The Some/
      None shape is the Coq-side honest form of the Python word-table
      gap, not a partiality choice: every consumer case-splits on it
      (see route_score_seat_failed.v route_decide4, where the None
      arm is the full-audit floor).
   ------------------------------------------------------------------ *)

Definition to_route_verdict (v : shared_verdict)
  : option route_prelude.verdict :=
  match v with
  | SV_MATCH        => Some route_prelude.MATCH
  | SV_MISMATCH     => Some route_prelude.MISMATCH
  | SV_INSUFFICIENT => Some route_prelude.INSUFFICIENT
  | SV_SEAT_FAILED  => None
  end.

(* ------------------------------------------------------------------
   3. Score-side projection and its inverse.  The score-side enum is
      total over the shared domain.  The Python source-internal name
      REFUSAL carries the external word "INSUFFICIENT" (prm_score.py:
      184), so SV_INSUFFICIENT maps to score_model.REFUSAL: a name
      pin, not a semantic choice (s13 GAP-2: extend, never rename).
   ------------------------------------------------------------------ *)

Definition to_score_verdict (v : shared_verdict) : score_model.verdict :=
  match v with
  | SV_MATCH        => score_model.MATCH
  | SV_MISMATCH     => score_model.MISMATCH
  | SV_INSUFFICIENT => score_model.REFUSAL
  | SV_SEAT_FAILED  => score_model.SEAT_FAILED
  end.

Definition of_score_verdict (v : score_model.verdict) : shared_verdict :=
  match v with
  | score_model.MATCH       => SV_MATCH
  | score_model.MISMATCH    => SV_MISMATCH
  | score_model.REFUSAL     => SV_INSUFFICIENT
  | score_model.SEAT_FAILED => SV_SEAT_FAILED
  end.

(* ------------------------------------------------------------------
   4. Bridge theorems.  Blueprint GRADE ruling for BP-01: the bridge
      face is C-grade, honest declaration -- every constructor cell
      closes by iota computation over the finite four-value domain
      (discriminating semantics, no induction target), so none of
      these counts toward the T-level theorem KPI.  Quantification
      stays on the finite enum (card E-STAGING-1270: no bare
      function-domain quantification anywhere in this family).
   ------------------------------------------------------------------ *)

Theorem T_F1_bridge_roundtrip :
  forall v : shared_verdict, of_score_verdict (to_score_verdict v) = v.
(* Four-cell sweep: for each constructor the two projections compose
   to the identity by iota; close is the explicit witness per cell. *)
Proof.
  intros v. destruct v.
  - (* SV_MATCH -> MATCH -> SV_MATCH. *)
    exact (@eq_refl shared_verdict SV_MATCH).
  - (* SV_MISMATCH -> MISMATCH -> SV_MISMATCH. *)
    exact (@eq_refl shared_verdict SV_MISMATCH).
  - (* SV_INSUFFICIENT -> REFUSAL -> SV_INSUFFICIENT. *)
    exact (@eq_refl shared_verdict SV_INSUFFICIENT).
  - (* SV_SEAT_FAILED -> SEAT_FAILED -> SV_SEAT_FAILED. *)
    exact (@eq_refl shared_verdict SV_SEAT_FAILED).
Defined.  (* GRADE: C -- four-cell discriminating sweep, iota closes every cell *)

Theorem T_F1_route_side_injective :
  forall v w : shared_verdict,
    to_route_verdict v = to_route_verdict w ->
    v = w \/ (v = SV_SEAT_FAILED /\ w = SV_SEAT_FAILED).
(* 16-cell matrix over (v, w): the four diagonal cells take the left
   disjunct with the equality witness; the twelve off-diagonal cells
   have option images with constructor-distinct content, discharged
   by discriminate.  Injectivity up to the shared seat-failure state:
   two judged values with equal route-side images are equal, and the
   only collision class is SEAT_FAILED paired with itself. *)
Proof.
  intros v w H.
  destruct v; destruct w; simpl in H;
    solve [ left; exact eq_refl | discriminate H ].
Defined.  (* GRADE: C -- 16-cell discriminating-semantics matrix: 4 equality cells + 12 impossible-image cells *)

Theorem T_F1_class_preserved :
  forall v : shared_verdict,
    (v = SV_MATCH /\ to_score_verdict v = score_model.MATCH)
    \/ (v = SV_MISMATCH /\ to_score_verdict v = score_model.MISMATCH)
    \/ (v = SV_INSUFFICIENT /\ to_score_verdict v = score_model.REFUSAL)
    \/ (v = SV_SEAT_FAILED /\ to_score_verdict v = score_model.SEAT_FAILED).
(* Class preservation pins the projection cell by cell: each shared
   value selects its own disjunct, both components definitional. *)
Proof.
  intros v. destruct v.
  - (* SV_MATCH: first disjunct. *)
    left. split.
    + exact (@eq_refl shared_verdict SV_MATCH).
    + exact (@eq_refl score_model.verdict score_model.MATCH).
  - (* SV_MISMATCH: second disjunct. *)
    right. left. split.
    + exact (@eq_refl shared_verdict SV_MISMATCH).
    + exact (@eq_refl score_model.verdict score_model.MISMATCH).
  - (* SV_INSUFFICIENT: third disjunct, score-side name REFUSAL. *)
    right. right. left. split.
    + exact (@eq_refl shared_verdict SV_INSUFFICIENT).
    + exact (@eq_refl score_model.verdict score_model.REFUSAL).
  - (* SV_SEAT_FAILED: fourth disjunct. *)
    right. right. right. split.
    + exact (@eq_refl shared_verdict SV_SEAT_FAILED).
    + exact (@eq_refl score_model.verdict score_model.SEAT_FAILED).
Defined.  (* GRADE: C -- four-cell discriminating sweep, per-cell iota closes both components *)

(* ------------------------------------------------------------------
   5. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global context";
      any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions T_F1_bridge_roundtrip.
Print Assumptions T_F1_route_side_injective.
Print Assumptions T_F1_class_preserved.
