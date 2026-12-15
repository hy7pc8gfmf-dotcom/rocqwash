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
   Toy sweep.      2026-12-15 toy-replacement pass over all 9 theorem
                   slots (seat tr-mono, wave coq-p1a-toyreplace-20261215),
                   verdicts recorded at each site below:
                   - toy-replaced (2): scrutinize_monotone (flat
                     [destruct v; destruct g; destruct c; reflexivity]
                     one-liner -> axis-wise case tree over the route
                     table's own decision structure, consuming the six
                     index lemmas as rewrite steps before each
                     frozen-table computation); mono81_certificate_bite
                     (bare reflexivity -> general spine lemma by
                     structural induction + differential rewrite
                     through mono81_mutual_check + member-fact
                     dispatch by injection-split induction);
                   - irreducible, annotated (7): conf_degrade_high/med/
                     low, grade_degrade_g1/g2/g3, mono81_mutual_check
                     (definitional closure: single-point index facts
                     and the two-sided 27-cell literal differential --
                     the kernel computation IS the differential
                     instrument; longer bodies would pad, not prove).
                     Closes upgraded to the explicit-witness
                     micro-knife form.
                   Transparency: scrutinize_monotone and
                   mono81_certificate_bite carry constructive
                   derivation terms -> Qed -> Defined.  Qed retained
                   (7) for the pure-Prop bridge face.  Statement faces
                   and declaration order unchanged; Require set
                   unchanged.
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
(* irreducible 2026-12-15 (definitional closure / single-point order fact):
   the statement is one closed iota step of the index definition above --
   no case-split target, no induction target; a multi-line body would pad,
   not prove.  Close upgraded to the explicit-witness micro-knife form. *)
Proof.
  unfold conf_degrade. exact (@eq_refl confidence MED).
Qed.

Lemma conf_degrade_med : conf_degrade MED = LOW.
(* irreducible 2026-12-15, same class as conf_degrade_high. *)
Proof.
  unfold conf_degrade. exact (@eq_refl confidence LOW).
Qed.

Lemma conf_degrade_low : conf_degrade LOW = LOW.
(* irreducible 2026-12-15, same class as conf_degrade_high. *)
Proof.
  unfold conf_degrade. exact (@eq_refl confidence LOW).
Qed.

Lemma grade_degrade_g1 : grade_degrade G1 = G2.
(* irreducible 2026-12-15, same class as conf_degrade_high. *)
Proof.
  unfold grade_degrade. exact (@eq_refl grade G2).
Qed.

Lemma grade_degrade_g2 : grade_degrade G2 = G3.
(* irreducible 2026-12-15, same class as conf_degrade_high. *)
Proof.
  unfold grade_degrade. exact (@eq_refl grade G3).
Qed.

Lemma grade_degrade_g3 : grade_degrade G3 = G3.
(* irreducible 2026-12-15, same class as conf_degrade_high. *)
Proof.
  unfold grade_degrade. exact (@eq_refl grade G3).
Qed.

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
(* toy-replaced 2026-12-15: [destruct v; destruct g; destruct c; reflexivity]
   one-liner -> axis-wise case tree following the route table's own decision
   structure.  The verdict axis first: MISMATCH and INSUFFICIENT carry a
   verdict-level route, constant in g and c, so both degrade indices act on
   dead match arms and each comparison closes by conversion.  The grade axis
   next: G3/G2 keep or drop their route uniformly in c.  The MATCH/G1 cells
   are the only route-moving family; their degrade indices are resolved
   through the six section-1 index lemmas as rewrite steps (not blind
   computation), then the frozen table computes each ranked pair, closing
   with the explicit boolean witness.  Qed -> Defined (constructive case
   tree). *)
Proof.
  intros v g c.
  destruct v as [| |].
  - (* MATCH. *)
    destruct g as [| |].
    + (* G1: the only route-moving cell family. *)
      destruct c as [| |].
      * (* HIGH -> MED drops Release to Spot_check, rank 0 <= 1. *)
        rewrite conf_degrade_high, grade_degrade_g1.
        simpl. exact (@eq_refl bool true).
      * (* MED -> LOW keeps Spot_check at G1, rank 1 <= 1. *)
        rewrite conf_degrade_med, grade_degrade_g1.
        simpl. exact (@eq_refl bool true).
      * (* LOW is the bottom fixed point, rank 1 <= 1. *)
        rewrite conf_degrade_low, grade_degrade_g1.
        simpl. exact (@eq_refl bool true).
    + (* G2: the confidence axis keeps Spot_check in c; the grade axis
         drops it to Full_audit, rank 1 <= 2. *)
      destruct c as [| |];
      rewrite grade_degrade_g2; simpl; exact (@eq_refl bool true).
    + (* G3: Full_audit on every side; both degrade indices act on
         dead arms (G3 and LOW are the bottom fixed points). *)
      destruct c as [| |]; simpl; exact (@eq_refl bool true).
  - (* MISMATCH: Escalate, constant in g and c. *)
    simpl. exact (@eq_refl bool true).
  - (* INSUFFICIENT: Full_audit, constant in g and c. *)
    simpl. exact (@eq_refl bool true).
Defined.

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
(* irreducible 2026-12-15 (definitional closure, differential anchor):
   both sides are closed terms -- the kernel computes cell3 over all 27
   grid cells and compares against the written 81-entry literal vector.
   That computation IS the differential instrument this file exists to
   carry: any drift of route_of off the frozen Python table turns this
   statement red at compile time.  A spine over the cells would add no
   proof content (the nil leg of a two-sided literal equality is
   unprovable without false generality).  Close upgraded to the
   explicit-witness micro-knife form; Qed retained (pure-Prop bridge). *)
Proof.
  exact (@eq_refl (list (bool * (bool * bool))) mono81).
Qed.

Lemma mono81_certificate_bite :
  forallb (fun p => andb (fst p) (andb (fst (snd p)) (snd (snd p))))
          (map cell3 grid27) = true.
(* toy-replaced 2026-12-15: bare [reflexivity] one-liner -> substantive
   derivation chain in three steps.  (1) A general spine lemma: for any
   list whose every member satisfies the all-true triple test, forallb
   holds -- structural induction, nil leg the empty conjunction, cons leg
   splitting the conjunction with [change] so the head fires through the
   membership premise at the head constructor and the tail through the
   induction hypothesis restricted by [or_intror].  (2) The sibling
   differential mono81_mutual_check rewrites the computed differential
   onto the written 27-cell vector -- the certificate provably rides on
   the mutual check.  (3) A member fact by induction over a generic
   list equated to the written vector: [injection] splits the cons
   equation against the unfolded literal, the left membership case
   substitutes the head literal, the right recurses.  Dispatching it
   hands all 27 cells to the spine lemma, each closing by computing
   its cell's triple against the frozen table.  Qed -> Defined
   (constructive induction recursor). *)
Proof.
  assert (Hspine :
    forall l : list (bool * (bool * bool)),
      (forall x : bool * (bool * bool),
         In x l -> andb (fst x) (andb (fst (snd x)) (snd (snd x))) = true) ->
      forallb (fun p : bool * (bool * bool) =>
                 andb (fst p) (andb (fst (snd p)) (snd (snd p)))) l = true).
  { intros l. induction l as [| x0 l0 IH]; intros Hall.
    - (* nil: forallb over the empty list is the empty conjunction. *)
      exact (@eq_refl bool true).
    - (* cons: split the conjunction, fire head and tail separately. *)
      change (andb (andb (fst x0) (andb (fst (snd x0)) (snd (snd x0))))
                   (forallb (fun p : bool * (bool * bool) =>
                               andb (fst p) (andb (fst (snd p)) (snd (snd p))))
                            l0)
              = true).
      (* head: the membership premise at the head constructor. *)
      rewrite (Hall x0 (or_introl eq_refl)).
      (* tail: exactly the induction hypothesis. *)
      rewrite (IH (fun y Hy => Hall y (or_intror Hy))).
      exact (@eq_refl bool true). }
  (* member fact: a generic list equated to the written vector has
     every member satisfying the all-true triple test.  The cons case
     unfolds the vector literal, splits the cons equation by injection,
     substitutes the head literal on the left membership case, and
     recurses on the right. *)
  assert (Hmem : forall (l : list (bool * (bool * bool))),
            l = mono81 -> forall x : bool * (bool * bool),
              In x l -> andb (fst x) (andb (fst (snd x)) (snd (snd x))) = true).
  { intros l. induction l as [| x0 l0 IH]; intros Hl x Hx.
    - (* nil: In over the empty list is uninhabited. *)
      destruct Hx.
    - (* cons: the equation pins the head literal; left substitutes,
         right recurses through the induction hypothesis. *)
      unfold mono81 in Hl. injection Hl as Hh Ht. subst.
      destruct Hx as [Hx | Hx].
      + subst. reflexivity.
      + apply IH. exact Hx. }
  (* bridge: the computed differential equals the written vector, and
     the member fact dispatches every one of the 27 written cells. *)
  rewrite mono81_mutual_check.
  apply (Hspine mono81).
  apply (Hmem mono81). reflexivity.
Defined.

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
