(* ==================================================================
   BP-02 rt_f_tally: batch tally refinement on shared rows
   (route_score_tally.v; wave coq-keep7-20261215, seat BP-02-rt-f-tally,
   2026-12-15; blueprint BP-02 = s13 T-F6, findings
   s13-route-score-xref-20261215.md:240-266).
   Purpose.        Route four-channel batch counts are completely
                   refined by (verdict, grade, confidence) counts:
                   escalate = mismatch count; release+spot-check =
                   MATCH-at-G1 + MATCH-at-G2 (draft-form correction:
                   the s13 G1-only draft is false on the frozen table,
                   spot-check carries MATCH-at-G2, GRID27 :297-299);
                   full-audit = insufficient + seat-failed +
                   MATCH-at-G3; total-rows join.
   Dependencies.   Rocq 9.3 stdlib List; landed anchors
                   route_prelude.v (enums, route_eqb) and
                   route_model.v (decide, the differential-pinned
                   route_of mirror - reused arm by arm, extend
                   never redefine).
   Benchmark.      prm_route.py route_of :313-328, GRID27 :275-303,
                   GRID27_DIST :304, seat floor :442-454, counts
                   :488-502, conf default :253/:466-475, C-group
                   :1018-1132 (rows :1044-1055, join :1095-1100);
                   prm_score.py :182-188, :327, :370-384.
   Constructivity. Born-clean: every construction Set-carried; zero
                   axiom, zero Admitted, zero Abort, zero Unset
                   Checking; Print Assumptions tail audits all 26
                   named proofs.  GRADE: T x7, C x15, M x4.
   Build.          Rocq 9.3 explicit binary (opam-root/default/bin
                   coqc.exe; bare PATH banned); dual -Q roots.
   ================================================================== *)

From Stdlib Require Import List PeanoNat.
Import ListNotations.

Require Import route_prelude.
Require Import route_model.

(* ------------------------------------------------------------------
   1. Shared verdict face and shared row type.  Mirror of
   ROUTE_VERDICTS (prm_route.py:256) == VERDICTS (prm_score.py:186):
   the three judged values plus SEAT-FAILED, one Set constructor per
   frozen value.  The shared row is the s13 T-F6 four-field row
   (verdict, grade, confidence, label).  Boundary note (s13 GAP-4):
   the canonical shared_row belongs to the route_score prelude seat
   (BP-01); it has not landed at casting time, so this leaf declares
   its own tally-local mirror and the unifier re-points the Require
   when the prelude lands.  The grade/confidence fields of a
   SEAT-FAILED row are placeholders (Python pins grade "none" and
   confidence null, prm_route.py:449-450); route_decide4 and
   count_row_grade never read them on such a row.
   ------------------------------------------------------------------ *)

Inductive shared_verdict : Set :=
| SV_MATCH : shared_verdict
| SV_MISMATCH : shared_verdict
| SV_INSUFFICIENT : shared_verdict
| SV_SEAT_FAILED : shared_verdict.

Definition shared_verdict_eqb (a b : shared_verdict) : bool :=
  match a, b with
  | SV_MATCH, SV_MATCH => true
  | SV_MISMATCH, SV_MISMATCH => true
  | SV_INSUFFICIENT, SV_INSUFFICIENT => true
  | SV_SEAT_FAILED, SV_SEAT_FAILED => true
  | _, _ => false
  end.

Record shared_row : Set := mk_shared_row {
  row_verdict : shared_verdict;
  row_grade : grade;
  row_confidence : confidence;
  row_label : bool
}.

(* ------------------------------------------------------------------
   2. The four-value route decision.  The judged arms reuse the
   landed decide (route_model.v:41-70; every cell pinned row-for-row
   to GRID27, prm_route.py:275-303, and differentially pinned
   against route_of :313-328 by the coq-verify capture leg); the
   SEAT-FAILED arm is the full-audit floor (prm_route.py:442-454,
   confidence null, route_of not called).
   ------------------------------------------------------------------ *)

Definition route_decide4 (v : shared_verdict) (g : grade) (c : confidence) : route :=
  match v with
  | SV_MATCH        => decide MATCH g c
  | SV_MISMATCH     => decide MISMATCH g c
  | SV_INSUFFICIENT => decide INSUFFICIENT g c
  | SV_SEAT_FAILED  => Full_audit
  end.

(* ------------------------------------------------------------------
   3. The two counting mirrors over one shared batch.
   route_tally mirrors the build_batch route_counts fold
   (prm_route.py:490-502: one dict increment per routed row; the
   name lookup is route_eqb, route_prelude.v:125-132).
   score_cnt mirrors the verdict counts of the score metrics
   (prm_score.py:370-373).  count_match_with_grade is the
   (verdict == MATCH, grade == g) slice of the grades tally
   (prm_score.py:380-384).  The total faces sum the four channels
   respectively the four verdict counts.
   ------------------------------------------------------------------ *)

Definition route_tally1 (rt : route) (r : shared_row) : nat :=
  if route_eqb (route_decide4 (row_verdict r) (row_grade r) (row_confidence r)) rt
  then 1 else 0.

Fixpoint route_tally (rt : route) (rows : list shared_row) : nat :=
  match rows with
  | [] => 0
  | r :: rs => route_tally1 rt r + route_tally rt rs
  end.

Definition score_cnt1 (v : shared_verdict) (r : shared_row) : nat :=
  if shared_verdict_eqb (row_verdict r) v then 1 else 0.

Fixpoint score_cnt (v : shared_verdict) (rows : list shared_row) : nat :=
  match rows with
  | [] => 0
  | r :: rs => score_cnt1 v r + score_cnt v rs
  end.

Definition count_row_grade (g : grade) (r : shared_row) : nat :=
  if andb (shared_verdict_eqb (row_verdict r) SV_MATCH) (grade_eqb (row_grade r) g)
  then 1 else 0.

Fixpoint count_match_with_grade (rows : list shared_row) (g : grade) : nat :=
  match rows with
  | [] => 0
  | r :: rs => count_row_grade g r + count_match_with_grade rs g
  end.

Definition route_tally_total (rows : list shared_row) : nat :=
  route_tally Release rows
    + (route_tally Spot_check rows
       + (route_tally Full_audit rows + route_tally Escalate rows)).

Definition score_cnt_total (rows : list shared_row) : nat :=
  score_cnt SV_MATCH rows
    + (score_cnt SV_MISMATCH rows
       + (score_cnt SV_INSUFFICIENT rows + score_cnt SV_SEAT_FAILED rows)).

(* ------------------------------------------------------------------
   4. Mechanical arithmetic plumbing (GRADE: M, not KPI-counted).
   Nat regrouping facts used only to align the cons-step goal shapes;
   locally named to avoid stdlib deprecation drift (house precedent,
   route_prelude.v:299).
   ------------------------------------------------------------------ *)

Lemma add_shuffle0_own : forall a b c : nat, a + (b + c) = b + (a + c).
Proof.
  intros a b c. induction a as [| a IH].
  - reflexivity.
  - simpl. rewrite IH. rewrite (Nat.add_comm b (a + c)).
    rewrite (Nat.add_comm b (S (a + c))). simpl. reflexivity.
(* GRADE: M *)
Defined.

Lemma add4_regroup : forall a b c d : nat, (a + b) + (c + d) = (a + c) + (b + d).
Proof.
  intros a b c d.
  rewrite <- (Nat.add_assoc a b (c + d)).
  rewrite <- (Nat.add_assoc a c (b + d)).
  rewrite (add_shuffle0_own b c d). reflexivity.
(* GRADE: M *)
Defined.

Lemma add6_regroup : forall a b c d e f : nat,
  (a + (b + c)) + (d + (e + f)) = (a + d) + ((b + e) + (c + f)).
Proof.
  intros a b c d e f.
  rewrite (add4_regroup a (b + c) d (e + f)).
  rewrite (add4_regroup b c e f). reflexivity.
(* GRADE: M *)
Defined.

Lemma add8_regroup : forall a b c d e f g h : nat,
  (a + b) + ((c + d) + ((e + f) + (g + h)))
  = (a + (c + (e + g))) + (b + (d + (f + h))).
Proof.
  intros a b c d e f g h.
  rewrite (add4_regroup e f g h).
  rewrite (add4_regroup c d (e + g) (f + h)).
  rewrite (add4_regroup a b (c + (e + g)) (d + (f + h))). reflexivity.
(* GRADE: M *)
Defined.

(* ------------------------------------------------------------------
   5. Cons-step unfold faces (definitional closure of the fixpoints
   on a cons; GRADE: C, irreducible class 4 - reflexivity is the
   definition expansion itself).
   ------------------------------------------------------------------ *)

Lemma route_tally_cons : forall (rt : route) (r : shared_row) (rows : list shared_row),
  route_tally rt (r :: rows) = route_tally1 rt r + route_tally rt rows.
Proof. intros. reflexivity.
(* GRADE: C *)
Qed.

Lemma score_cnt_cons : forall (v : shared_verdict) (r : shared_row) (rows : list shared_row),
  score_cnt v (r :: rows) = score_cnt1 v r + score_cnt v rows.
Proof. intros. reflexivity.
(* GRADE: C *)
Qed.

Lemma count_match_with_grade_cons : forall (r : shared_row) (rows : list shared_row) (g : grade),
  count_match_with_grade (r :: rows) g
  = count_row_grade g r + count_match_with_grade rows g.
Proof. intros. reflexivity.
(* GRADE: C *)
Qed.

(* ------------------------------------------------------------------
   6. Per-row discriminating bridges (GRADE: C, irreducible class 2 -
   discriminating semantics: each verdict x grade x confidence cell
   closes definitionally; there is no distinct multi-line path, and
   an explicit 36-bullet expansion would be padding, not substance;
   house precedent route_prelude.v:374-384).  These are the
   computation leaves the T theorems propagate.
   ------------------------------------------------------------------ *)

Lemma row_escalate_counts_as_mismatch :
  forall r, route_tally1 Escalate r = score_cnt1 SV_MISMATCH r.
(* The MISMATCH arm fires route_eqb Escalate Escalate; the other
   three verdicts land on Release/Full_audit only (route_of
   prm_route.py:315-318 + seat floor :442-454). *)
Proof.
  intros r. destruct r as [v g c lab].
  destruct v; destruct g; destruct c; reflexivity.
(* GRADE: C *)
Defined.

Lemma row_release_spot_counts_as_match_g1g2 :
  forall r,
    route_tally1 Release r + route_tally1 Spot_check r
    = count_row_grade G1 r + count_row_grade G2 r.
(* Release+Spot fires exactly on MATCH at G1 (HIGH -> Release,
   MED/LOW -> Spot_check) and MATCH at G2 (always Spot_check),
   GRID27 prm_route.py:294-299. *)
Proof.
  intros r. destruct r as [v g c lab].
  destruct v; destruct g; destruct c; reflexivity.
(* GRADE: C *)
Defined.

Lemma row_full_audit_refines :
  forall r,
    route_tally1 Full_audit r
    = score_cnt1 SV_INSUFFICIENT r
      + (score_cnt1 SV_SEAT_FAILED r + count_row_grade G3 r).
(* Full_audit fires on INSUFFICIENT (GRID27 :285-293), SEAT-FAILED
   (:442-454), and MATCH-at-G3 (:300-302) exactly. *)
Proof.
  intros r. destruct r as [v g c lab].
  destruct v; destruct g; destruct c; reflexivity.
(* GRADE: C *)
Defined.

Lemma row_match_channel_partition :
  forall r,
    route_tally1 Release r + (route_tally1 Spot_check r + count_row_grade G3 r)
    = score_cnt1 SV_MATCH r.
(* The three MATCH sub-channels Release / Spot_check / Full_audit(G3)
   sum to one exactly on MATCH rows and to zero elsewhere. *)
Proof.
  intros r. destruct r as [v g c lab].
  destruct v; destruct g; destruct c; reflexivity.
(* GRADE: C *)
Defined.

Lemma row_channels_sum_to_one :
  forall r,
    route_tally1 Release r
      + (route_tally1 Spot_check r
         + (route_tally1 Full_audit r + route_tally1 Escalate r)) = 1.
(* Every routed row lands in exactly one channel (route_counts
   increments once per row, prm_route.py:490-502). *)
Proof.
  intros r. destruct r as [v g c lab].
  destruct v; destruct g; destruct c; reflexivity.
(* GRADE: C *)
Defined.

Lemma row_verdicts_sum_to_one :
  forall r,
    score_cnt1 SV_MATCH r
      + (score_cnt1 SV_MISMATCH r
         + (score_cnt1 SV_INSUFFICIENT r + score_cnt1 SV_SEAT_FAILED r)) = 1.
(* Every row carries exactly one verdict. *)
Proof.
  intros r. destruct r as [v g c lab]. destruct v; reflexivity.
(* GRADE: C *)
Defined.

(* ------------------------------------------------------------------
   7. The refinement theorems (GRADE: T - structural induction over
   the unbounded shared batch; the cons step rewrites the cons faces,
   the per-row discriminating bridge, and the induction hypothesis).
   ------------------------------------------------------------------ *)

Theorem T_F6_escalate_equals_mismatch_count :
  forall rows, route_tally Escalate rows = score_cnt SV_MISMATCH rows.
Proof.
  intros rows. induction rows as [| r rs IH].
  - reflexivity.
  - rewrite route_tally_cons. rewrite score_cnt_cons.
    rewrite row_escalate_counts_as_mismatch. rewrite IH. reflexivity.
(* GRADE: T *)
Defined.

Theorem T_F6_release_spotcheck_equals_match_g1g2 :
  forall rows,
    route_tally Release rows + route_tally Spot_check rows
    = count_match_with_grade rows G1 + count_match_with_grade rows G2.
(* Draft-form correction: s13 T_F6_release_spotcheck_equals_match_g1
   (findings :251-254) states release+spot-check = #MATCH-at-G1,
   which is false on the frozen table because the three MATCH-at-G2
   cells route to spot-check (GRID27 prm_route.py:297-299); the
   proven form counts G1 and G2, and the G3 remainder is pinned
   against the MATCH total by T_F6_match_channel_partition below.
   The single-row falsity vector (MATCH/G2/HIGH: release+spot = 1,
   #MATCH-at-G1 = 0) is in the seat findings differential. *)
Proof.
  intros rows. induction rows as [| r rs IH].
  - reflexivity.
  - rewrite route_tally_cons. rewrite route_tally_cons.
    rewrite count_match_with_grade_cons. rewrite count_match_with_grade_cons.
    rewrite (add4_regroup (route_tally1 Release r) (route_tally Release rs)
                          (route_tally1 Spot_check r) (route_tally Spot_check rs)).
    rewrite (add4_regroup (count_row_grade G1 r) (count_match_with_grade rs G1)
                          (count_row_grade G2 r) (count_match_with_grade rs G2)).
    rewrite row_release_spot_counts_as_match_g1g2. rewrite IH. reflexivity.
(* GRADE: T *)
Defined.

Theorem T_F6_full_audit_refinement :
  forall rows,
    route_tally Full_audit rows
    = score_cnt SV_INSUFFICIENT rows
      + (score_cnt SV_SEAT_FAILED rows + count_match_with_grade rows G3).
(* s13 draft form (findings :256-260), right-associated; the flat and
   right-associated sums are the same number. *)
Proof.
  intros rows. induction rows as [| r rs IH].
  - reflexivity.
  - rewrite route_tally_cons. rewrite score_cnt_cons. rewrite score_cnt_cons.
    rewrite count_match_with_grade_cons.
    rewrite row_full_audit_refines. rewrite IH. apply add6_regroup.
(* GRADE: T *)
Defined.

Theorem T_F6_match_channel_partition :
  forall rows,
    route_tally Release rows + (route_tally Spot_check rows + count_match_with_grade rows G3)
    = score_cnt SV_MATCH rows.
(* The MATCH rows are partitioned exactly by the three route
   sub-channels: Release (G1+HIGH), Spot_check (G1 non-HIGH and all
   of G2), Full_audit (G3). *)
Proof.
  intros rows. induction rows as [| r rs IH].
  - reflexivity.
  - rewrite route_tally_cons. rewrite route_tally_cons.
    rewrite count_match_with_grade_cons. rewrite score_cnt_cons.
    rewrite <- IH. rewrite <- add6_regroup.
    rewrite row_match_channel_partition. reflexivity.
(* GRADE: T *)
Defined.

Lemma route_tally_total_length : forall rows, route_tally_total rows = length rows.
(* Four-channel fold: every row contributes exactly one channel
   increment (prm_route.py:488-502), so the route_counts sum is the
   row count. *)
Proof.
  intros rows. induction rows as [| r rs IH].
  - reflexivity.
  - unfold route_tally_total. repeat rewrite route_tally_cons.
    rewrite add8_regroup. rewrite row_channels_sum_to_one.
    replace (route_tally Release rs
               + (route_tally Spot_check rs
                  + (route_tally Full_audit rs + route_tally Escalate rs)))
      with (route_tally_total rs) by reflexivity.
    rewrite IH. reflexivity.
(* GRADE: T *)
Defined.

Lemma score_cnt_total_length : forall rows, score_cnt_total rows = length rows.
(* Four-verdict fold: every row carries exactly one verdict
   (prm_score.py:370-373), so the verdict-count sum is the row
   count. *)
Proof.
  intros rows. induction rows as [| r rs IH].
  - reflexivity.
  - unfold score_cnt_total. repeat rewrite score_cnt_cons.
    rewrite add8_regroup. rewrite row_verdicts_sum_to_one.
    replace (score_cnt SV_MATCH rs
               + (score_cnt SV_MISMATCH rs
                  + (score_cnt SV_INSUFFICIENT rs + score_cnt SV_SEAT_FAILED rs)))
      with (score_cnt_total rs) by reflexivity.
    rewrite IH. reflexivity.
(* GRADE: T *)
Defined.

Theorem T_F6_total_rows_join :
  forall rows,
    route_tally_total rows = length rows /\ score_cnt_total rows = length rows.
(* The s13 draft (findings :262-263) states the chained equality;
   Coq carries it as the conjunction of the two folds.  This is the
   cross-face row join pin (prm_route.py:1095-1100, C3). *)
Proof.
  intros rows. split.
  - apply route_tally_total_length.
  - apply score_cnt_total_length.
(* GRADE: T *)
Defined.

(* ------------------------------------------------------------------
   8. Frozen batch certificates (computational witnesses, GRADE: C,
   not KPI-counted).  rows_c is the C-group shared batch of
   prm_route.py:1044-1055 verbatim: c2 and c4 carry no confidence
   key, so Python pins the default MED (:253, :466-475); c5 is the
   SEAT-FAILED row with grade null and confidence null (:449-450), so
   its Coq grade/confidence fields are placeholders that
   route_decide4 and count_row_grade never read.  Expected faces are
   the CI-pinned ones: routes [release, spot-check, escalate,
   full-audit, full-audit], counts {release 1, spot-check 1,
   full-audit 2, escalate 1}, 5 rows (prm_route.py:1063-1072,
   :1083-1088, :1095-1100).
   ------------------------------------------------------------------ *)

Definition rows_c : list shared_row :=
  [ mk_shared_row SV_MATCH G1 HIGH true
  ; mk_shared_row SV_MATCH G1 MED false
  ; mk_shared_row SV_MISMATCH G2 LOW true
  ; mk_shared_row SV_INSUFFICIENT G3 MED false
  ; mk_shared_row SV_SEAT_FAILED G1 HIGH true ].

Theorem T_F6_rows_c_route_counts :
  route_tally Release rows_c = 1
  /\ route_tally Spot_check rows_c = 1
  /\ route_tally Full_audit rows_c = 2
  /\ route_tally Escalate rows_c = 1.
Proof.
  repeat split; vm_compute; reflexivity.
(* GRADE: C *)
Qed.

Theorem T_F6_rows_c_score_counts :
  score_cnt SV_MATCH rows_c = 2
  /\ score_cnt SV_MISMATCH rows_c = 1
  /\ score_cnt SV_INSUFFICIENT rows_c = 1
  /\ score_cnt SV_SEAT_FAILED rows_c = 1
  /\ count_match_with_grade rows_c G1 = 2.
Proof.
  repeat split; vm_compute; reflexivity.
(* GRADE: C *)
Qed.

Theorem T_F6_rows_c_totals :
  route_tally_total rows_c = 5
  /\ score_cnt_total rows_c = 5
  /\ length rows_c = 5.
Proof.
  repeat split; vm_compute; reflexivity.
(* GRADE: C *)
Qed.

(* GRID27 distribution batch: one row per judged cell in the frozen
   table order (MISMATCH x9 prm_route.py:276-284, INSUFFICIENT x9
   :285-293, MATCH x9 :294-302) plus one SEAT-FAILED row.  Expected
   route faces = GRID27_DIST {release 1, spot-check 5, full-audit 12,
   escalate 9} (:304) with the seat floor added to full-audit
   (:442-454).  Label values are not read by any tally function. *)

Definition row4 (v : shared_verdict) (g : grade) (c : confidence) : shared_row :=
  mk_shared_row v g c true.

Definition rows_grid28 : list shared_row :=
  [ row4 SV_MISMATCH G1 HIGH; row4 SV_MISMATCH G1 MED; row4 SV_MISMATCH G1 LOW
  ; row4 SV_MISMATCH G2 HIGH; row4 SV_MISMATCH G2 MED; row4 SV_MISMATCH G2 LOW
  ; row4 SV_MISMATCH G3 HIGH; row4 SV_MISMATCH G3 MED; row4 SV_MISMATCH G3 LOW
  ; row4 SV_INSUFFICIENT G1 HIGH; row4 SV_INSUFFICIENT G1 MED; row4 SV_INSUFFICIENT G1 LOW
  ; row4 SV_INSUFFICIENT G2 HIGH; row4 SV_INSUFFICIENT G2 MED; row4 SV_INSUFFICIENT G2 LOW
  ; row4 SV_INSUFFICIENT G3 HIGH; row4 SV_INSUFFICIENT G3 MED; row4 SV_INSUFFICIENT G3 LOW
  ; row4 SV_MATCH G1 HIGH; row4 SV_MATCH G1 MED; row4 SV_MATCH G1 LOW
  ; row4 SV_MATCH G2 HIGH; row4 SV_MATCH G2 MED; row4 SV_MATCH G2 LOW
  ; row4 SV_MATCH G3 HIGH; row4 SV_MATCH G3 MED; row4 SV_MATCH G3 LOW
  ; mk_shared_row SV_SEAT_FAILED G1 HIGH false ].

Theorem T_F6_rows_grid28_route_counts :
  route_tally Release rows_grid28 = 1
  /\ route_tally Spot_check rows_grid28 = 5
  /\ route_tally Full_audit rows_grid28 = 13
  /\ route_tally Escalate rows_grid28 = 9.
Proof.
  repeat split; vm_compute; reflexivity.
(* GRADE: C *)
Qed.

Theorem T_F6_rows_grid28_score_counts :
  score_cnt SV_MATCH rows_grid28 = 9
  /\ score_cnt SV_MISMATCH rows_grid28 = 9
  /\ score_cnt SV_INSUFFICIENT rows_grid28 = 9
  /\ score_cnt SV_SEAT_FAILED rows_grid28 = 1
  /\ count_match_with_grade rows_grid28 G1 = 3.
Proof.
  repeat split; vm_compute; reflexivity.
(* GRADE: C *)
Qed.

Theorem T_F6_rows_grid28_totals :
  route_tally_total rows_grid28 = 28
  /\ score_cnt_total rows_grid28 = 28
  /\ length rows_grid28 = 28.
Proof.
  repeat split; vm_compute; reflexivity.
(* GRADE: C *)
Qed.

(* ------------------------------------------------------------------
   9. Constructivity audit: Print Assumptions for every named proof
   in this file.  Each must report "Closed under the global
   context"; any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions add_shuffle0_own.
Print Assumptions add4_regroup.
Print Assumptions add6_regroup.
Print Assumptions add8_regroup.
Print Assumptions route_tally_cons.
Print Assumptions score_cnt_cons.
Print Assumptions count_match_with_grade_cons.
Print Assumptions row_escalate_counts_as_mismatch.
Print Assumptions row_release_spot_counts_as_match_g1g2.
Print Assumptions row_full_audit_refines.
Print Assumptions row_match_channel_partition.
Print Assumptions row_channels_sum_to_one.
Print Assumptions row_verdicts_sum_to_one.
Print Assumptions T_F6_escalate_equals_mismatch_count.
Print Assumptions T_F6_release_spotcheck_equals_match_g1g2.
Print Assumptions T_F6_full_audit_refinement.
Print Assumptions T_F6_match_channel_partition.
Print Assumptions route_tally_total_length.
Print Assumptions score_cnt_total_length.
Print Assumptions T_F6_total_rows_join.
Print Assumptions T_F6_rows_c_route_counts.
Print Assumptions T_F6_rows_c_score_counts.
Print Assumptions T_F6_rows_c_totals.
Print Assumptions T_F6_rows_grid28_route_counts.
Print Assumptions T_F6_rows_grid28_score_counts.
Print Assumptions T_F6_rows_grid28_totals.
