(* ==================================================================
   P1a route prelude: shared enum face for the route leaf family
   (seat D0 sh-prelude, 2026-12-15; branch feat/coq-p1a-route).

   Purpose.        Four enums as Inductive Set (verdict
                   MATCH/MISMATCH/INSUFFICIENT, grade G1/G2/G3,
                   confidence HIGH/MED/LOW, route Release/Spot_check/
                   Full_audit/Escalate), the scrutiny severity order
                   (rank plus boolean comparison, escalate top),
                   decidable boolean equality per enum, and the
                   27-cell enumeration aids (enum lists, cartesian
                   cross, length accounting, membership, dup check).
   Dependencies.   Rocq 9.3 standard library only: List and
                   ListNotations.  No external package.
   Benchmark.      rocqwash tools/prm_route.py read first-hand on
                   2026-12-15: VERDICTS/GRADES/CONFIDENCES :250-252,
                   ROUTE_ORDER :255, SCRUTINY_RANK :256, route_of
                   :313-325.  Python ids spot-check and full-audit
                   become Coq constructors Spot_check and Full_audit.
   Constructivity. Born-clean path A: every named construction
                   Set-carried, every predicate bool-carried; zero
                   Axiom, zero Admitted, zero Abort, zero Unset
                   Checking; every theorem audited by Print
                   Assumptions in the file tail (expected Closed).
   Build.          Rocq 9.3 only, explicit binary under
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; the bare PATH
                   name is banned (retired generation).
   ================================================================== *)

From Stdlib Require Import List.
Import ListNotations.

(* ------------------------------------------------------------------
   1. Four enums.  Each is a small inductive carried in Set, one
   constructor per frozen vocabulary value; the verdict route-side
   extra value SEAT-FAILED belongs to route_input, not to this
   verdict face (route leaf family seats extend, never redefine).
   ------------------------------------------------------------------ *)

Inductive verdict : Set :=
| MATCH : verdict
| MISMATCH : verdict
| INSUFFICIENT : verdict.

Inductive grade : Set :=
| G1 : grade
| G2 : grade
| G3 : grade.

Inductive confidence : Set :=
| HIGH : confidence
| MED : confidence
| LOW : confidence.

Inductive route : Set :=
| Release : route
| Spot_check : route
| Full_audit : route
| Escalate : route.

(* ------------------------------------------------------------------
   2. Decidable boolean equality per enum (Set-carried; these back
   the membership and duplicate checks below).
   ------------------------------------------------------------------ *)

Definition verdict_eqb (a b : verdict) : bool :=
  match a, b with
  | MATCH, MATCH => true
  | MISMATCH, MISMATCH => true
  | INSUFFICIENT, INSUFFICIENT => true
  | _, _ => false
  end.

Definition grade_eqb (a b : grade) : bool :=
  match a, b with
  | G1, G1 => true
  | G2, G2 => true
  | G3, G3 => true
  | _, _ => false
  end.

Definition confidence_eqb (a b : confidence) : bool :=
  match a, b with
  | HIGH, HIGH => true
  | MED, MED => true
  | LOW, LOW => true
  | _, _ => false
  end.

Definition route_eqb (a b : route) : bool :=
  match a, b with
  | Release, Release => true
  | Spot_check, Spot_check => true
  | Full_audit, Full_audit => true
  | Escalate, Escalate => true
  | _, _ => false
  end.

Lemma verdict_eqb_refl : forall v, verdict_eqb v v = true.
Proof. destruct v; reflexivity. Qed.

Lemma grade_eqb_refl : forall g, grade_eqb g g = true.
Proof. destruct g; reflexivity. Qed.

Lemma confidence_eqb_refl : forall c, confidence_eqb c c = true.
Proof. destruct c; reflexivity. Qed.

Lemma route_eqb_refl : forall r, route_eqb r r = true.
Proof. destruct r; reflexivity. Qed.

(* ------------------------------------------------------------------
   3. Frozen enum lists and their lengths (mirrors of VERDICTS
   :250, GRADES :251, CONFIDENCES :252, ROUTE_ORDER :255).
   ------------------------------------------------------------------ *)

Definition verdicts : list verdict := [MATCH; MISMATCH; INSUFFICIENT].
Definition grades : list grade := [G1; G2; G3].
Definition confidences : list confidence := [HIGH; MED; LOW].
Definition routes : list route := [Release; Spot_check; Full_audit; Escalate].

Lemma verdicts_length : length verdicts = 3.
Proof. reflexivity. Qed.

Lemma grades_length : length grades = 3.
Proof. reflexivity. Qed.

Lemma confidences_length : length confidences = 3.
Proof. reflexivity. Qed.

Lemma routes_length : length routes = 4.
Proof. reflexivity. Qed.

(* ------------------------------------------------------------------
   4. Boolean membership and duplicate check over eqb-bearing lists
   (Set-carried; used by the enumeration certificates below and by
   the later grid seat).
   ------------------------------------------------------------------ *)

Definition member_eqb {A : Set} (eqab : A -> A -> bool)
  (x : A) (l : list A) : bool :=
  existsb (fun y => eqab x y) l.

Fixpoint nodup_check {A : Set} (eqab : A -> A -> bool)
  (l : list A) : bool :=
  match l with
  | [] => true
  | x :: xs => andb (negb (existsb (fun y => eqab x y) xs))
                    (nodup_check eqab xs)
  end.

(* Enum coverage: every value of each enum is a member of its list. *)

Lemma verdicts_cover : forall v, member_eqb verdict_eqb v verdicts = true.
Proof. destruct v; reflexivity. Qed.

Lemma grades_cover : forall g, member_eqb grade_eqb g grades = true.
Proof. destruct g; reflexivity. Qed.

Lemma confidences_cover : forall c, member_eqb confidence_eqb c confidences = true.
Proof. destruct c; reflexivity. Qed.

Lemma routes_cover : forall r, member_eqb route_eqb r routes = true.
Proof. destruct r; reflexivity. Qed.

(* ------------------------------------------------------------------
   5. Cartesian cross of two eqb-free lists and its length
   accounting (single structural induction; helper lemmas are
   locally named to avoid stdlib deprecation drift).
   ------------------------------------------------------------------ *)

Fixpoint cross {A B : Set} (xs : list A) (ys : list B) : list (A * B) :=
  match xs with
  | [] => []
  | x :: xs' => map (fun y => (x, y)) ys ++ cross xs' ys
  end.

Lemma map_length_gen :
  forall (A B : Set) (f : A -> B) (l : list A),
    length (map f l) = length l.
Proof.
  intros A B f l. induction l as [| x xs IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Lemma app_length_gen :
  forall (A : Set) (l1 l2 : list A),
    length (l1 ++ l2) = length l1 + length l2.
Proof.
  intros A l1 l2. induction l1 as [| x xs IH].
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Qed.

Lemma cross_length :
  forall (A B : Set) (xs : list A) (ys : list B),
    length (cross xs ys) = length xs * length ys.
Proof.
  intros A B xs ys. induction xs as [| x xs' IH].
  - reflexivity.
  - simpl. rewrite app_length_gen. rewrite map_length_gen.
    rewrite IH. reflexivity.
Qed.

(* ------------------------------------------------------------------
   6. The 27-cell grid shape: verdict x grade x confidence.  This is
   the enumeration aid face; the grid certificate seat casts the
   frozen GRID27 literal vector itself.
   ------------------------------------------------------------------ *)

Definition cell : Set := verdict * (grade * confidence).

Definition cell_eqb (x y : cell) : bool :=
  andb (verdict_eqb (fst x) (fst y))
       (andb (grade_eqb (fst (snd x)) (fst (snd y)))
             (confidence_eqb (snd (snd x)) (snd (snd y)))).

Definition grid27 : list cell := cross verdicts (cross grades confidences).

Definition grid_member (z : cell) : bool :=
  existsb (fun w => cell_eqb z w) grid27.

Lemma grid27_length : length grid27 = 27.
Proof.
  (* Definitional close: grid27, cross, and the three enum lists are
     all transparent, so the kernel computes 3 * (3 * 3) = 27. *)
  reflexivity.
Qed.

Lemma grid27_complete : forall (v : verdict) (g : grade) (c : confidence),
  grid_member (v, (g, c)) = true.
Proof. destruct v; destruct g; destruct c; reflexivity. Qed.

Lemma grid27_nodup : nodup_check cell_eqb grid27 = true.
Proof. reflexivity. Qed.

(* ------------------------------------------------------------------
   7. Scrutiny severity order over route (mirror of SCRUTINY_RANK
   :256: release 0, spot-check 1, full-audit 2, escalate 3).  The
   comparison is bool-carried; the algebra below is the Set face of
   "severity" used by the arbitrate seats.
   ------------------------------------------------------------------ *)

Definition scrutiny_rank (r : route) : nat :=
  match r with
  | Release => 0
  | Spot_check => 1
  | Full_audit => 2
  | Escalate => 3
  end.

Definition scrutiny_le (r s : route) : bool :=
  Nat.leb (scrutiny_rank r) (scrutiny_rank s).

Lemma scrutiny_rank_release : scrutiny_rank Release = 0.
Proof. reflexivity. Qed.

Lemma scrutiny_rank_spot_check : scrutiny_rank Spot_check = 1.
Proof. reflexivity. Qed.

Lemma scrutiny_rank_full_audit : scrutiny_rank Full_audit = 2.
Proof. reflexivity. Qed.

Lemma scrutiny_rank_escalate : scrutiny_rank Escalate = 3.
Proof. reflexivity. Qed.

Lemma scrutiny_le_refl : forall r, scrutiny_le r r = true.
Proof. destruct r; reflexivity. Qed.

Lemma scrutiny_le_total : forall r s,
  orb (scrutiny_le r s) (scrutiny_le s r) = true.
Proof. destruct r; destruct s; reflexivity. Qed.

Lemma scrutiny_le_antisym : forall r s,
  scrutiny_le r s = true -> scrutiny_le s r = true -> r = s.
Proof.
  intros r s H1 H2.
  destruct r; destruct s; simpl in H1, H2;
    solve [reflexivity | discriminate].
Qed.

Lemma scrutiny_le_trans : forall r s t,
  scrutiny_le r s = true -> scrutiny_le s t = true -> scrutiny_le r t = true.
Proof.
  intros r s t H1 H2.
  destruct r; destruct s; destruct t; simpl in *;
    solve [reflexivity | discriminate H1 | discriminate H2].
Qed.

Lemma scrutiny_escalate_top : forall r, scrutiny_le r Escalate = true.
Proof. destruct r; reflexivity. Qed.

Lemma scrutiny_release_bottom : forall r, scrutiny_le Release r = true.
Proof. destruct r; reflexivity. Qed.

(* ------------------------------------------------------------------
   8. Constructivity audit: Print Assumptions for every theorem in
   this file.  Each must report "Closed under the global context";
   any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions verdict_eqb_refl.
Print Assumptions grade_eqb_refl.
Print Assumptions confidence_eqb_refl.
Print Assumptions route_eqb_refl.
Print Assumptions verdicts_length.
Print Assumptions grades_length.
Print Assumptions confidences_length.
Print Assumptions routes_length.
Print Assumptions verdicts_cover.
Print Assumptions grades_cover.
Print Assumptions confidences_cover.
Print Assumptions routes_cover.
Print Assumptions map_length_gen.
Print Assumptions app_length_gen.
Print Assumptions cross_length.
Print Assumptions grid27_length.
Print Assumptions grid27_complete.
Print Assumptions grid27_nodup.
Print Assumptions scrutiny_rank_release.
Print Assumptions scrutiny_rank_spot_check.
Print Assumptions scrutiny_rank_full_audit.
Print Assumptions scrutiny_rank_escalate.
Print Assumptions scrutiny_le_refl.
Print Assumptions scrutiny_le_total.
Print Assumptions scrutiny_le_antisym.
Print Assumptions scrutiny_le_trans.
Print Assumptions scrutiny_escalate_top.
Print Assumptions scrutiny_release_bottom.
