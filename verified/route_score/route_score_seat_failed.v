(* ==================================================================
   BP-01 rt_f_floor leaf 2/4: SEAT-FAILED floor
   (seat BP-01-rt-f-floor, wave coq-keep7-20261215; branch
   feat/coq-p1bc, HEAD 5d7ab37; cast 2026-12-15 19:31 +0800).

   Purpose.        The four-value decision function route_decide4:
                   judged shared verdicts ride the frozen 27-cell grid
                   unchanged; SV_SEAT_FAILED bypasses the grid and pins
                   Full_audit.  Two floor theorems: the floor itself
                   (route face Full_audit, score face undecided with
                   all four score predicates false) and the never-
                   scrutiny band (never Release / Spot_check /
                   Escalate).
   Dependencies.   verified/route_score/route_score_prelude.v (shared
                   verdict, to_route_verdict), verified/route/
                   route_model.v (decide, the house-certified GRID27
                   mirror), verified/score/score_model.v (row record
                   and predicates).  Rocq 9.3 stdlib only otherwise.
   Benchmark.      tools/prm_route.py:443-454 re-read first-hand
                   2026-12-15 this seat: verdict == SEAT_FAILED rows
                   red-flag any stamped grade (provenance corruption
                   :443-448), then grade_key "none", confidence None,
                   and route "full-audit" (:449-454); judged rows go
                   through route_of :314-328, mirrored by route_model.
                   decide.  Score side: tools/prm_score.py:327 decided
                   = verdict not in (REFUSAL, SEAT_FAILED), re-read
                   first-hand.  Promise face: route_prelude.v:71-72
                   named route_input as the extension point of the
                   route leaf family (extend, never redefine); this
                   leaf is that extension, realised as shared_verdict.
                   Source target: s13 T-F2 (folded into BP-01).
   Constructivity. Born-clean path A: Set-carried decision face; zero
                   Axiom, zero Admitted, zero Abort, zero Unset
                   Checking; Prop only as the proof bridge over
                   Set-level equations; every theorem audited by Print
                   Assumptions at the file tail (expected Closed).
   Build.          Rocq 9.3 explicit binary only:
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same root);
                   bare PATH name banned.  Loadpath: -Q verified/route
                   "" -Q verified/score "" -Q verified/route_score "".
   ================================================================== *)

Require Import route_score_prelude.
Require route_model.
Require Import score_model.

(* ------------------------------------------------------------------
   1. The four-value decision function.  Judged verdicts project to
      Some w and ride route_model.decide (the GRID27 mirror) with the
      carried grade and confidence; the seat-failure state projects
      to None and pins Full_audit -- the Python side gives SEAT-FAILED
      rows "full-audit" regardless of grade and confidence, and reads
      confidence as None (prm_route.py:449-454), so the floor is a
      constant route, not a grid cell.
   ------------------------------------------------------------------ *)

Definition route_decide4 (v : shared_verdict) (g : route_prelude.grade)
  (c : route_prelude.confidence) : route_prelude.route :=
  match to_route_verdict v with
  | Some w => route_model.decide w g c
  | None   => route_prelude.Full_audit
  end.

(* ------------------------------------------------------------------
   2. The SEAT-FAILED floor.  Five conjuncts, one statement: the
      route face is Full_audit for every grade and confidence, and
      the score face of the corresponding row (label carried at the
      row shape, prm_score.py:330) is undecided with agree,
      false_green and false_cut all false -- a seat failure can never
      manufacture agreement, a false green, or a false cut.
      GRADE ruling: C -- every conjunct is a closed iota chain
      (to_route_verdict SV_SEAT_FAILED -> None -> Full_audit;
      to_score_verdict SV_SEAT_FAILED -> SEAT_FAILED -> each predicate
      reads false); certificate face, not KPI-counted.
   ------------------------------------------------------------------ *)

Theorem T_F2_seat_failed_floor :
  forall (g : route_prelude.grade) (c : route_prelude.confidence)
         (lab : bool),
    route_decide4 SV_SEAT_FAILED g c = route_prelude.Full_audit
    /\ row_decided (mk_score_row (to_score_verdict SV_SEAT_FAILED) lab) = false
    /\ row_agree (mk_score_row (to_score_verdict SV_SEAT_FAILED) lab) = false
    /\ row_false_green (mk_score_row (to_score_verdict SV_SEAT_FAILED) lab) = false
    /\ row_false_cut (mk_score_row (to_score_verdict SV_SEAT_FAILED) lab) = false.
Proof.
  intros g c lab.
  split; [ | split; [ | split; [ | split ] ] ].
  - (* Route face: None arm pins Full_audit, no grid lookup. *)
    simpl. exact (@eq_refl route_prelude.route route_prelude.Full_audit).
  - (* Score face, decided: SEAT_FAILED is in the undecided pair. *)
    simpl. exact (@eq_refl bool false).
  - (* agree: undecided rows read false. *)
    simpl. exact (@eq_refl bool false).
  - (* false_green: only MATCH rows can run false green. *)
    simpl. exact (@eq_refl bool false).
  - (* false_cut: only MISMATCH rows can run false cut. *)
    simpl. exact (@eq_refl bool false).
Defined.  (* GRADE: C -- five closed iota chains, certificate face *)

(* ------------------------------------------------------------------
   3. The never-scrutiny band.  The floor route is constructor-
      distinct from the three scrutiny routes below the full-audit
      tier.  Statement face note: the s13 draft quantified an unused
      label here; this statement carries exactly the ask's three-route
      content (never Release / Spot_check / Escalate) with no unused
      slot.  GRADE ruling: C -- discriminating semantics over
      constructor-distinct routes, no derivation target.
   ------------------------------------------------------------------ *)

Theorem T_F2_never_scrutiny_below_floor :
  forall (g : route_prelude.grade) (c : route_prelude.confidence),
    route_decide4 SV_SEAT_FAILED g c <> route_prelude.Release
    /\ route_decide4 SV_SEAT_FAILED g c <> route_prelude.Spot_check
    /\ route_decide4 SV_SEAT_FAILED g c <> route_prelude.Escalate.
Proof.
  intros g c.
  repeat split; simpl; discriminate.
Defined.  (* GRADE: C -- three constructor-distinctness facts, iota then discriminate *)

(* ------------------------------------------------------------------
   4. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global context";
      any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions T_F2_seat_failed_floor.
Print Assumptions T_F2_never_scrutiny_below_floor.
