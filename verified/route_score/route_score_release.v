(* ==================================================================
   BP-01 rt_f_floor leaf 4/4: release-row score classification
   (seat BP-01-rt-f-floor, wave coq-keep7-20261215; branch
   feat/coq-p1bc, HEAD 5d7ab37; cast 2026-12-15 19:31 +0800).

   Purpose.        The release gate's score-side counterpart: a MATCH
                   row's four score predicates are fully classified by
                   the label (decided always, agree = label,
                   false_green = negb label, false_cut never), and the
                   release soundness gate row-level: on the release
                   cell, the row agrees exactly when the label is
                   true.  Batch-level zero tolerance stays in
                   score_theorems.v T_S2 (dedup boundary, s13 bound):
                   this leaf proves the row-level join only.
   Dependencies.   verified/route_score/route_score_prelude.v (shared
                   verdict, to_score_verdict),
                   verified/route_score/route_score_seat_failed.v
                   (route_decide4), verified/score/score_model.v (row
                   record and predicates).  Rocq 9.3 stdlib only
                   otherwise.
   Benchmark.      tools/prm_route.py:294 (release cell:
                   "clean MATCH at HIGH confidence"), :325-326 (G1 and
                   HIGH gate), re-read first-hand 2026-12-15 this
                   seat; tools/prm_score.py:327 (decided), :334-343
                   (agree / false_green / false_cut), re-read
                   first-hand.  Source target: s13 T-F5 (folded into
                   BP-01; dedup boundary against T_S2 recorded in the
                   s13 volume).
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
   1. Release-row classification.  The confidence slot is carried for
      row-shape fidelity (a release row is a (verdict, grade,
      confidence) cell); the per-row score classification does not
      read it, exactly as the s13 draft stated.  GRADE ruling: C -- two
      label cells, every component a closed iota chain.
   ------------------------------------------------------------------ *)

Theorem T_F5_release_row_score_classification :
  forall (c : route_prelude.confidence) (lab : bool),
    row_decided (mk_score_row MATCH lab) = true
    /\ row_agree (mk_score_row MATCH lab) = lab
    /\ row_false_green (mk_score_row MATCH lab) = negb lab
    /\ row_false_cut (mk_score_row MATCH lab) = false.
Proof.
  intros c lab. destruct lab.
  - (* label true: agree fires; no false face. *)
    split; [ exact (@eq_refl bool true)
           | split; [ exact (@eq_refl bool true)
                    | split; [ exact (@eq_refl bool false)
                             | exact (@eq_refl bool false) ] ] ].
  - (* label false: false_green fires; agree false. *)
    split; [ exact (@eq_refl bool true)
           | split; [ exact (@eq_refl bool false)
                    | split; [ exact (@eq_refl bool true)
                             | exact (@eq_refl bool false) ] ] ].
Defined.  (* GRADE: C -- two-cell label sweep, certificate face, not KPI-counted *)

(* ------------------------------------------------------------------
   2. Release soundness, row level.  On the release cell
   (SV_MATCH, G1, HIGH: prm_route.py:294 "clean MATCH at HIGH
   confidence") the row agrees exactly when the label is true -- a
   release voice is sound iff the ground truth says so.  The MED/LOW
   cells route Spot_check, so the gate hypothesis dies there.
   GRADE ruling: T -- iff split with boolean elimination plus gate
   discrimination on the two non-release cells.
   ------------------------------------------------------------------ *)

Theorem T_F5_release_sound_iff_label_true :
  forall (c : route_prelude.confidence) (lab : bool),
    route_decide4 SV_MATCH route_prelude.G1 c = route_prelude.Release ->
    (row_agree (mk_score_row (to_score_verdict SV_MATCH) lab) = true
     <-> lab = true).
Proof.
  intros c lab H. destruct c.
  - (* HIGH: the release cell; agree is label-true exactly. *)
    split.
    + (* Forward: agreement forces the label true. *)
      intros Hagree. destruct lab.
      * exact (@eq_refl bool true).
      * simpl in Hagree. discriminate Hagree.
    + (* Backward: label true computes agreement. *)
      intros Hlab. rewrite Hlab. simpl. exact (@eq_refl bool true).
  - (* MED: Spot_check; the release gate never opens. *)
    simpl in H. discriminate H.
  - (* LOW: Spot_check; the release gate never opens. *)
    simpl in H. discriminate H.
Defined.  (* GRADE: T -- gate-directed iff: boolean elimination on the HIGH cell, impossible MED/LOW cells discriminated *)

(* ------------------------------------------------------------------
   3. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global context";
      any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions T_F5_release_row_score_classification.
Print Assumptions T_F5_release_sound_iff_label_true.
