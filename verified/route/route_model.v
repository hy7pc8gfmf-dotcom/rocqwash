(* ==================================================================
   P1a route model leaf: the frozen 27-cell decision function
   (seat route-model-leaf, 2026-12-15; branch feat/coq-p1a-route).

   Purpose.        The route decision table as one pure function:
                   decide maps every verdict x grade x confidence
                   cell to its route through one full 27-row match
                   (every cell spelled, no wildcard, no fold), plus
                   decide_cell over the prelude cell shape and the
                   wrapper agreement lemma.
   Dependencies.   verified/route/route_prelude.v (four enums, cell
                   type).  Rocq 9.3 stdlib only, no external package.
   Benchmark.      rocqwash tools/prm_route.py first-hand on
                   2026-12-15: route_of :313-328, GRID27 :275-303,
                   GRID27_DIST :304 (1/5/12/9).  Python ids
                   spot-check / full-audit become the Coq
                   constructors Spot_check / Full_audit (hyphen is
                   not a legal Coq identifier character).
   Constructivity. Born-clean path A: Set-carried decision face;
                   zero Axiom, zero Admitted, zero Abort, zero Unset
                   Checking; zero Prop on statement faces; every
                   theorem audited by Print Assumptions at the file
                   tail (expected Closed).
   Build.          Rocq 9.3 explicit binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe (coqchk same
                   root); the bare PATH name is banned.
   ================================================================== *)

Require Import route_prelude.

(* ------------------------------------------------------------------
   1. The frozen 27-cell decision function.  Mirror of route_of
      :313-328, with every cell value pinned row-for-row to the
      GRID27 expectation table :275-303 (each row comment carries
      the table line anchor).  One full match over the three prelude
      enums: 3 x 3 x 3 = 27 concrete rows, no wildcard, no fold, so
      the kernel carries the whole frozen table itself.
   ------------------------------------------------------------------ *)

Definition decide (v : verdict) (g : grade) (c : confidence) : route :=
  match v, g, c with
  | MISMATCH, G1, HIGH => Escalate        (* GRID27 :276 *)
  | MISMATCH, G1, MED => Escalate         (* GRID27 :277 *)
  | MISMATCH, G1, LOW => Escalate         (* GRID27 :278 *)
  | MISMATCH, G2, HIGH => Escalate        (* GRID27 :279 *)
  | MISMATCH, G2, MED => Escalate         (* GRID27 :280 *)
  | MISMATCH, G2, LOW => Escalate         (* GRID27 :281 *)
  | MISMATCH, G3, HIGH => Escalate        (* GRID27 :282 *)
  | MISMATCH, G3, MED => Escalate         (* GRID27 :283 *)
  | MISMATCH, G3, LOW => Escalate         (* GRID27 :284 *)
  | INSUFFICIENT, G1, HIGH => Full_audit  (* GRID27 :285 *)
  | INSUFFICIENT, G1, MED => Full_audit   (* GRID27 :286 *)
  | INSUFFICIENT, G1, LOW => Full_audit   (* GRID27 :287 *)
  | INSUFFICIENT, G2, HIGH => Full_audit  (* GRID27 :288 *)
  | INSUFFICIENT, G2, MED => Full_audit   (* GRID27 :289 *)
  | INSUFFICIENT, G2, LOW => Full_audit   (* GRID27 :290 *)
  | INSUFFICIENT, G3, HIGH => Full_audit  (* GRID27 :291 *)
  | INSUFFICIENT, G3, MED => Full_audit   (* GRID27 :292 *)
  | INSUFFICIENT, G3, LOW => Full_audit   (* GRID27 :293 *)
  | MATCH, G1, HIGH => Release            (* GRID27 :294 *)
  | MATCH, G1, MED => Spot_check          (* GRID27 :295 *)
  | MATCH, G1, LOW => Spot_check          (* GRID27 :296 *)
  | MATCH, G2, HIGH => Spot_check         (* GRID27 :297 *)
  | MATCH, G2, MED => Spot_check          (* GRID27 :298 *)
  | MATCH, G2, LOW => Spot_check          (* GRID27 :299 *)
  | MATCH, G3, HIGH => Full_audit         (* GRID27 :300 *)
  | MATCH, G3, MED => Full_audit          (* GRID27 :301 *)
  | MATCH, G3, LOW => Full_audit          (* GRID27 :302 *)
  end.

(* ------------------------------------------------------------------
   2. Cell-form wrapper over the prelude cell shape (cell :=
      verdict * (grade * confidence), route_prelude.v :343).  The
      grid certificate seat maps its frozen GRID27 literal vector
      through this face; the arbitrate seats consume the triple
      form directly.
   ------------------------------------------------------------------ *)

Definition decide_cell (z : cell) : route :=
  decide (fst z) (fst (snd z)) (snd (snd z)).

(* Wrapper agreement: the cell face and the triple face are the same
   decision function.  All 27 constructor cells close definitionally.
   Toy verdict 2026-12-15 (wave coq-p1a-toyreplace, seat tr-model):
   graded TOY_LIGHT (intros + destruct v; destruct g; destruct c;
   reflexivity); fact is irreducible class 4 (definitional close):
   decide_cell on the explicit pair (v, (g, c)) reduces by projection
   computation to decide v g c, so the closure IS the definition
   expansion and a 27-branch replay would be inflated pseudo-
   nontriviality (same class as release_cell_maps_release,
   route_release_theorems.v :60-71).  Micro-knifed to the canonical
   Set-layer iota form with the explicit right side pinned from the
   statement face; the redundant destruct chain dropped; Qed released
   to Defined (transparent, zero cost: no sibling file consumes
   decide_cell_agrees). *)

Lemma decide_cell_agrees : forall (v : verdict) (g : grade) (c : confidence),
  decide_cell (v, (g, c)) = decide v g c.
Proof.
  intros v g c.
  exact (@eq_refl route (decide v g c)).
Defined.

(* ------------------------------------------------------------------
   3. Constructivity audit: Print Assumptions for every theorem in
      this file.  Each must report "Closed under the global context";
      any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions decide_cell_agrees.
