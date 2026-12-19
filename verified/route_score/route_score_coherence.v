(* ==================================================================
   BP-01 rt_f_floor leaf 3/4: decidedness coherence
   (seat BP-01-rt-f-floor, wave coq-keep7-20261215; branch
   feat/coq-p1bc, HEAD 5d7ab37; cast 2026-12-15 19:31 +0800).

   Purpose.        The route-side and score-side decidedness faces of
                   one shared row cannot contradict each other: the
                   undecided floor routes to Full_audit, Escalate is
                   the image of exactly the MISMATCH column, Release
                   and Spot_check imply MATCH, Full_audit is
                   characterised (undecided row, or the MATCH/G3
                   qualification gate), and the score-side MISMATCH
                   class is pinned.  These are the named coherence laws
                   of the BP-01 target and the only T-grade members of
                   the leaf family.
   Dependencies.   verified/route_score/route_score_prelude.v (shared
                   verdict, to_route_verdict, to_score_verdict),
                   verified/route_score/route_score_seat_failed.v
                   (route_decide4), verified/score/score_model.v (row
                   record and predicates).  Rocq 9.3 stdlib only
                   otherwise.
   Benchmark.      tools/prm_route.py:314-328 (route_of frozen table)
                   and :443-454 (seat-failure floor), re-read
                   first-hand 2026-12-15 this seat; tools/prm_score.py:
                   327 (decided), :334-343 (agree / false_green /
                   false_cut), re-read first-hand.  Source laws: s13
                   L1-L2 (undecided floor, escalate identity), L3-L4
                   (release gate, spot-check subset of MATCH), s13
                   T-F3; folded into BP-01 by the red team.
   Constructivity. Born-clean path A: Set-carried data faces; zero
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
Require Import route_score_seat_failed.
Require Import score_model.

(* ------------------------------------------------------------------
   1. Undecided routes full-audit (s13 L1 route leg).  Whatever
      routes Full_audit has an undecided row on the score side or is
      the MATCH/G3 qualification gate; conversely, an undecided row
      can only sit on a Full_audit verdict.  GRADE rulings in this
      file follow the blueprint: coherence laws are T-grade; the
      label-cell sweep at the tail is C-grade.
   ------------------------------------------------------------------ *)

Theorem T_F3_undecided_routes_full_audit :
  forall (v : shared_verdict) (g : route_prelude.grade)
         (c : route_prelude.confidence) (lab : bool),
    row_decided (mk_score_row (to_score_verdict v) lab) = false ->
    route_decide4 v g c = route_prelude.Full_audit.
(* The undecided pair is exactly {SV_INSUFFICIENT, SV_SEAT_FAILED}:
   the two decided classes contradict the hypothesis, the two
   undecided classes route Full_audit (nine grid cells for
   INSUFFICIENT, the floor pin for SEAT_FAILED). *)
Proof.
  intros v g c lab H. destruct v.
  - (* SV_MATCH: decided=true on the score side; hypothesis dies. *)
    simpl in H. discriminate H.
  - (* SV_MISMATCH: decided=true; hypothesis dies. *)
    simpl in H. discriminate H.
  - (* SV_INSUFFICIENT: undecided; every grid cell routes Full_audit. *)
    destruct g; destruct c; simpl;
      exact (@eq_refl route_prelude.route route_prelude.Full_audit).
  - (* SV_SEAT_FAILED: undecided; the floor pin routes Full_audit. *)
    simpl. exact (@eq_refl route_prelude.route route_prelude.Full_audit).
Defined.  (* GRADE: T -- hypothesis-bearing case elimination: 2 impossible classes discharged by discriminate, 2 undecided classes routed *)

Theorem T_F3_escalate_iff_mismatch :
  forall (v : shared_verdict) (g : route_prelude.grade)
         (c : route_prelude.confidence),
    route_decide4 v g c = route_prelude.Escalate <-> v = SV_MISMATCH.
(* s13 L2, escalate identity: the MISMATCH column is Escalate on all
   nine (grade, confidence) cells and no other shared verdict has a
   single Escalate cell. *)
Proof.
  intros v g c. split.
  - (* Forward: only the MISMATCH column routes Escalate. *)
    intros H. destruct v.
    + (* SV_MATCH: Release/Spot_check/Full_audit cells only. *)
      destruct g; destruct c; simpl in H; discriminate H.
    + (* SV_MISMATCH: the gate opens. *)
      exact (@eq_refl shared_verdict SV_MISMATCH).
    + (* SV_INSUFFICIENT: Full_audit cells only. *)
      destruct g; destruct c; simpl in H; discriminate H.
    + (* SV_SEAT_FAILED: the floor route. *)
      simpl in H. discriminate H.
  - (* Backward: the MISMATCH column is Escalate everywhere. *)
    intros H. rewrite H.
    destruct g; destruct c; simpl;
      exact (@eq_refl route_prelude.route route_prelude.Escalate).
Defined.  (* GRADE: T -- iff split: forward is 19-cell impossible-image elimination, backward is the 9-cell MISMATCH column *)

Theorem T_F3_release_implies_match :
  forall (v : shared_verdict) (g : route_prelude.grade)
         (c : route_prelude.confidence),
    route_decide4 v g c = route_prelude.Release -> v = SV_MATCH.
(* s13 L3, release gate: Release is produced only inside the MATCH
   column, so its image pins the shared verdict. *)
Proof.
  intros v g c H. destruct v.
  - (* SV_MATCH: the gate cell. *)
    exact (@eq_refl shared_verdict SV_MATCH).
  - (* SV_MISMATCH: Escalate in every cell. *)
    destruct g; destruct c; simpl in H; discriminate H.
  - (* SV_INSUFFICIENT: Full_audit in every cell. *)
    destruct g; destruct c; simpl in H; discriminate H.
  - (* SV_SEAT_FAILED: the floor route. *)
    simpl in H. discriminate H.
Defined.  (* GRADE: T -- gate-directed case elimination: 3 non-MATCH classes discharged, the MATCH class closed by witness *)

Theorem T_F3_spot_check_implies_match :
  forall (v : shared_verdict) (g : route_prelude.grade)
         (c : route_prelude.confidence),
    route_decide4 v g c = route_prelude.Spot_check -> v = SV_MATCH.
(* s13 L4: Spot_check is a subset of the MATCH column
   (MATCH/G2 any confidence, MATCH/G1 at MED/LOW). *)
Proof.
  intros v g c H. destruct v.
  - (* SV_MATCH: the gate column. *)
    exact (@eq_refl shared_verdict SV_MATCH).
  - (* SV_MISMATCH: Escalate in every cell. *)
    destruct g; destruct c; simpl in H; discriminate H.
  - (* SV_INSUFFICIENT: Full_audit in every cell. *)
    destruct g; destruct c; simpl in H; discriminate H.
  - (* SV_SEAT_FAILED: the floor route. *)
    simpl in H. discriminate H.
Defined.  (* GRADE: T -- gate-directed case elimination, same shape as release_implies_match *)

Theorem T_F3_full_audit_characterization :
  forall (v : shared_verdict) (g : route_prelude.grade)
         (c : route_prelude.confidence),
    route_decide4 v g c = route_prelude.Full_audit ->
    row_decided (mk_score_row (to_score_verdict v) true) = false
    \/ (v = SV_MATCH /\ g = route_prelude.G3).
(* Exact characterisation of the Full_audit image: undecided rows
   (INSUFFICIENT anywhere, SEAT_FAILED floor) take the left disjunct;
   decided rows can only reach Full_audit through the MATCH/G3
   qualification gate (prm_route.py:320-321, "MATCH at G3:
   qualification insufficient"); all other MATCH cells contradict. *)
Proof.
  intros v g c H. destruct v.
  - (* SV_MATCH: the G3 column is the only Full_audit column. *)
    destruct g.
    + (* G1: Release or Spot_check, never Full_audit. *)
      destruct c; simpl in H; discriminate H.
    + (* G2: Spot_check in every cell, never Full_audit. *)
      destruct c; simpl in H; discriminate H.
    + (* G3: Full_audit in every confidence cell. *)
      destruct c; (right; split;
        [ exact (@eq_refl shared_verdict SV_MATCH)
        | exact (@eq_refl route_prelude.grade route_prelude.G3) ]).
  - (* SV_MISMATCH: Escalate, never Full_audit. *)
    destruct g; destruct c; simpl in H; discriminate H.
  - (* SV_INSUFFICIENT: undecided row; left disjunct. *)
    left. simpl. exact (@eq_refl bool false).
  - (* SV_SEAT_FAILED: undecided row; left disjunct. *)
    left. simpl. exact (@eq_refl bool false).
Defined.  (* GRADE: T -- 36-cell sweep: disjunct construction on the G3 gate, impossible branches discriminated *)

Theorem T_F3_score_side_mismatch_class :
  forall lab : bool,
    row_decided (mk_score_row MISMATCH lab) = true
    /\ row_false_cut (mk_score_row MISMATCH lab) = lab
    /\ row_false_green (mk_score_row MISMATCH lab) = false.
(* The score-side MISMATCH class: decided, false_cut tracks the label
   exactly, and a MISMATCH row can never run false green.  Two label
   cells, both definitional. *)
Proof.
  intros lab. destruct lab.
  - (* label true: false_cut fires. *)
    split; [ exact (@eq_refl bool true)
           | split; [ exact (@eq_refl bool true)
                    | exact (@eq_refl bool false) ] ].
  - (* label false: nothing fires. *)
    split; [ exact (@eq_refl bool true)
           | split; [ exact (@eq_refl bool false)
                    | exact (@eq_refl bool false) ] ].
Defined.  (* GRADE: C -- two-cell label sweep, discriminating semantics, certificate face *)

(* ------------------------------------------------------------------
   2. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global context";
      any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions T_F3_undecided_routes_full_audit.
Print Assumptions T_F3_escalate_iff_mismatch.
Print Assumptions T_F3_release_implies_match.
Print Assumptions T_F3_spot_check_implies_match.
Print Assumptions T_F3_full_audit_characterization.
Print Assumptions T_F3_score_side_mismatch_class.
