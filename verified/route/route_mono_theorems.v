(* ==================================================================
   P1a route leaf, theorem T4: scrutiny monotone (seat leaf-monotone,
   ticket P1-R2 p1a-monotone; branch feat/coq-p1a-route).
   Purpose.        Routing never lowers scrutiny under downgrade.
                   Three downgrade axes (confidence one step down,
                   grade one step down, both at once) over the 27
                   grid cells give 81 pairwise scrutiny comparisons,
                   all true: one theorem, a literal 81-entry vector,
                   a mutual check against the grid enumeration.
                   route_of and the degrade indices cast here because
                   the route-subset prelude unit (P1-R0) had not
                   landed at casting time; the GRID27 literal vector
                   stays the grid seat's unit.
   Dependencies.   verified/route/route_prelude.v; Rocq 9.3 stdlib
                   List only.  No external package.
   Benchmark.      tools/prm_route.py first-hand 2026-12-15:
                   route_of :313-327 (six branches :316-327),
                   SCRUTINY_RANK :258, frozen grid :275-304;
                   differential 27/27 bite via python -I direct
                   calls (evidence in the seat findings volume).
   Constructivity. Born-clean path A: Set-carried definitions,
                   Defined transparent; predicates bool-carried (the
                   three comparisons conjoin with andb); zero Axiom,
                   zero Admitted, zero Abort, zero Unset Checking;
                   Print Assumptions audited at file tail (Closed).
   Build.          Rocq 9.3 only; explicit binary under
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe, bare PATH name
                   banned; compile from verified/route/ (-Q . "").
   ================================================================== *)

From Stdlib Require Import List.
Import ListNotations.
Require Import route_prelude.

(* ------------------------------------------------------------------
   1. Downgrade indices: the canonical one-step downgrade per axis,
   bottom values fixed points.  Mirrors the frozen vocabulary order
   HIGH > MED > LOW on confidence and G1 > G2 > G3 on grade.
   ------------------------------------------------------------------ *)

Definition conf_degrade (c : confidence) : confidence :=
  match c with
  | HIGH => MED
  | MED => LOW
  | LOW => LOW
  end.

Definition grade_degrade (g : grade) : grade :=
  match g with
  | G1 => G2
  | G2 => G3
  | G3 => G3
  end.

Lemma conf_degrade_high : conf_degrade HIGH = MED.
Proof. reflexivity. Qed.

Lemma conf_degrade_med : conf_degrade MED = LOW.
Proof. reflexivity. Qed.

Lemma conf_degrade_low : conf_degrade LOW = LOW.
Proof. reflexivity. Qed.

Lemma grade_degrade_g1 : grade_degrade G1 = G2.
Proof. reflexivity. Qed.

Lemma grade_degrade_g2 : grade_degrade G2 = G3.
Proof. reflexivity. Qed.

Lemma grade_degrade_g3 : grade_degrade G3 = G3.
Proof. reflexivity. Qed.

(* ------------------------------------------------------------------
   2. The route decision function, mirror of route_of at
   tools/prm_route.py:313-327: MISMATCH escalates, INSUFFICIENT goes
   to full-audit, MATCH reads grade then confidence.  Same branch
   order, same routes as the frozen Python table.  The SEAT-FAILED
   input face and the caller envelope fields (:266) never enter this
   face; arbitration above the table is the arbitrate seats' unit.
   ------------------------------------------------------------------ *)

Definition route_of (v : verdict) (g : grade) (c : confidence) : route :=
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
   3. T4 scrutiny monotone.  Pairwise form over the prelude nat
   comparator (scrutiny_le = Nat.leb of the two scrutiny ranks):
   for every cell, the conf-degraded route, the grade-degraded
   route, and the both-degraded route all sit at or above the
   original route on the scrutiny order.  27 cells x 3 axes = 81
   pairwise comparisons conjoined with andb; each leaf closes by
   kernel computation over the frozen table.
   ------------------------------------------------------------------ *)

Theorem scrutinize_monotone :
  forall (v : verdict) (g : grade) (c : confidence),
    andb (scrutiny_le (route_of v g c) (route_of v g (conf_degrade c)))
         (andb (scrutiny_le (route_of v g c) (route_of v (grade_degrade g) c))
               (scrutiny_le (route_of v g c)
                            (route_of v (grade_degrade g) (conf_degrade c))))
    = true.
Proof.
  intros v g c.
  destruct v; destruct g; destruct c; reflexivity.
Qed.

(* ------------------------------------------------------------------
   4. The literal 81-entry expectation vector and its mutual check
   with the enumeration certificate.  mono81 lists, per grid cell in
   grid27 order (verdict major, then grade, then confidence), the
   three pairwise comparisons as literals; cell3 computes the same
   triple from a cell.  The mutual check compiles only if every
   written literal matches what the kernel computes, so any drift of
   route_of away from the frozen Python table turns red here.
   ------------------------------------------------------------------ *)

Definition cell3 (z : cell) : bool * (bool * bool) :=
  (scrutiny_le (route_of (fst z) (fst (snd z)) (snd (snd z)))
               (route_of (fst z) (fst (snd z)) (conf_degrade (snd (snd z)))),
   (scrutiny_le (route_of (fst z) (fst (snd z)) (snd (snd z)))
                (route_of (fst z) (grade_degrade (fst (snd z))) (snd (snd z))),
    scrutiny_le (route_of (fst z) (fst (snd z)) (snd (snd z)))
                (route_of (fst z) (grade_degrade (fst (snd z)))
                          (conf_degrade (snd (snd z)))))).

Definition mono81 : list (bool * (bool * bool)) := [
  (* MATCH, G1: HIGH, MED, LOW *)
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (* MATCH, G2: HIGH, MED, LOW *)
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (* MATCH, G3: HIGH, MED, LOW *)
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (* MISMATCH: G1, G2, G3; each HIGH, MED, LOW *)
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (* INSUFFICIENT: G1, G2, G3; each HIGH, MED, LOW *)
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (true, (true, true)); (true, (true, true)); (true, (true, true));
  (true, (true, true)); (true, (true, true)); (true, (true, true))
].

Lemma mono81_mutual_check : map cell3 grid27 = mono81.
Proof. reflexivity. Qed.

Lemma mono81_certificate_bite :
  forallb (fun p => andb (fst p) (andb (fst (snd p)) (snd (snd p))))
          (map cell3 grid27) = true.
Proof. reflexivity. Qed.

(* ------------------------------------------------------------------
   5. Constructivity audit: Print Assumptions for every theorem in
   this file.  Each must report "Closed under the global context";
   any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions conf_degrade_high.
Print Assumptions conf_degrade_med.
Print Assumptions conf_degrade_low.
Print Assumptions grade_degrade_g1.
Print Assumptions grade_degrade_g2.
Print Assumptions grade_degrade_g3.
Print Assumptions scrutinize_monotone.
Print Assumptions mono81_mutual_check.
Print Assumptions mono81_certificate_bite.
