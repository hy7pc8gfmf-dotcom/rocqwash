(* ==================================================================
   P1b score leaf: Q domain model of the PRM score denominator face
   (seat build-score, wave coq-p1bc-20261215; branch feat/coq-p1bc,
   self-activated tip 73ce12f, 2026-12-15).

   Purpose.        Mirror the frozen denominator / zero-tolerance
                   surface of tools/prm_score.py as a Set-carried Rocq
                   model: the four-value verdict, the per-row boolean
                   predicates, the denominator record (metrics), the
                   per-label map, the zero-tolerance predicate, and
                   the two null-honest rate faces.  Every unit cites
                   its Python anchor line so the differential bridge
                   and future audits can re-pin against the tree.

   Source anchors (first-hand read 2026-12-15, this seat):
                   prm_score.py:327   decided = verdict not in
                                      (REFUSAL, SEAT_FAILED)
                   prm_score.py:337-341  agree predicate
                   prm_score.py:342   false_green predicate
                   prm_score.py:343   false_cut predicate
                   prm_score.py:351   build_score
                   prm_score.py:357   _score_from_records / metrics
                   prm_score.py:362-375  counter block
                   prm_score.py:376   agreement null face
                   prm_score.py:377   refusal_rate null face
                   prm_score.py:387-388  label_true / label_false
                   prm_score.py:390-395  per_label map
                   prm_score.py:401   zero_tolerance_ok
                   prm_score.py:182-189  constant block (MATCH,
                                      MISMATCH, "INSUFFICIENT",
                                      "SEAT-FAILED", LABEL_KEYS)

   Boundary notes (model face, declared honestly):
                   - The Python counters count verdict == REFUSAL
                     (:365) and verdict == SEAT_FAILED (:373) and the
                     decided predicate excludes exactly those two
                     verdicts (:327); conservation (theorem face,
                     score_theorems.v) therefore rests on the
                     four-verdict enumeration being exhaustive.
                   - Python rounds both rates to six decimals;
                     the model carries exact rationals instead.  The
                     rounding face is out of the denominator model
                     (declared divergence, not silently mirrored).
                   - refusal_rate keeps the current single-denominator
                     semantics (total rows, :377).  The rubric
                     dual-record target (rubric R-PRM-1.4r1 section L)
                     is a SPEC-NOT-CODE face and is deliberately NOT
                     pinned here: no denominator-semantics theorem is
                     cast against the pre-L face (ticket redline,
                     s09 section 4.10 / t12 F2).
                   - grade / route / run_id columns of the Python
                     record are out of the denominator face and are
                     not mirrored.

   Dependencies.   Rocq 9.3 stdlib QArith (Q domain face) and List.
                   No local prelude: the leaf is self-contained by
                   construction (the shared sh-prelude D0 unit was not
                   on disk at build time; nothing here consumes it).

   Constructive redlines honoured: none of the five forbidden proof
                   escapes appears anywhere in this leaf; all named
                   constructions Set carried; Prop appears only as the
                   proof bridge over Set-level equations; every
                   definition transparent (no Opaque); .v text all
                   English.

   ================================================================== *)

From Stdlib Require Import QArith.QArith.
From Stdlib Require Import List.
From Stdlib Require Import Arith.
Import ListNotations.

(* ------------------------------------------------------------------
   1. The four-value verdict.  Python represents these as string
      constants (prm_score.py:182-185): "MATCH", "MISMATCH",
      "INSUFFICIENT" (named REFUSAL in the Python source), and
      "SEAT-FAILED" (named SEAT_FAILED).  The enumeration is
      exhaustive by definition, which is what the conservation
      theorem in score_theorems.v consumes.
   ------------------------------------------------------------------ *)

Inductive verdict : Set :=
| MATCH
| MISMATCH
| REFUSAL
| SEAT_FAILED.

(* One judged row, restricted to the denominator face: verdict and
   ground-truth label.  The Python record carries more columns
   (grade, route, run_id); they are out of this face. *)
Record score_row : Set := mk_score_row {
  row_verdict : verdict;
  row_label : bool
}.

(* ------------------------------------------------------------------
   2. Per-row boolean predicates.  Each is a direct mirror of one
      Python anchor; all are bool-valued (decidable, Set face).
   ------------------------------------------------------------------ *)

(* prm_score.py:327  decided = verdict not in (REFUSAL, SEAT_FAILED) *)
Definition row_decided (r : score_row) : bool :=
  match row_verdict r with
  | MATCH => true
  | MISMATCH => true
  | REFUSAL => false
  | SEAT_FAILED => false
  end.

(* prm_score.py:337-341
   agree = decided and ((verdict == MATCH and label)
                        or (verdict == MISMATCH and not label)) *)
Definition row_agree (r : score_row) : bool :=
  andb (row_decided r)
    (match row_verdict r with
     | MATCH => row_label r
     | MISMATCH => negb (row_label r)
     | REFUSAL => false
     | SEAT_FAILED => false
     end).

(* prm_score.py:342  false_green = verdict == MATCH and not label *)
Definition row_false_green (r : score_row) : bool :=
  match row_verdict r with
  | MATCH => negb (row_label r)
  | MISMATCH => false
  | REFUSAL => false
  | SEAT_FAILED => false
  end.

(* prm_score.py:343  false_cut = verdict == MISMATCH and label *)
Definition row_false_cut (r : score_row) : bool :=
  match row_verdict r with
  | MATCH => false
  | MISMATCH => row_label r
  | REFUSAL => false
  | SEAT_FAILED => false
  end.

(* Verdict-class indicator faces consumed by the denominator record.
   They mirror the two counting comprehensions that do not go through
   the decided predicate: prm_score.py:365 (verdict == REFUSAL) and
   prm_score.py:373 (verdict == SEAT_FAILED). *)
Definition row_is_refusal (r : score_row) : bool :=
  match row_verdict r with
  | REFUSAL => true
  | _ => false
  end.

Definition row_is_seat_failed (r : score_row) : bool :=
  match row_verdict r with
  | SEAT_FAILED => true
  | _ => false
  end.

(* ------------------------------------------------------------------
   3. Counter workhorse and the denominator record.  The record is
      the metrics(subset) dict of prm_score.py:361-378 transcribed
      field by field; the counters fold over the row list exactly as
      the Python sum(1 for r in subset if pred) comprehensions do.
   ------------------------------------------------------------------ *)

Definition count_rows_pred (f : score_row -> bool)
  (rows : list score_row) : nat :=
  fold_right (fun r acc => if f r then S acc else acc) 0%nat rows.

Record score_counts : Set := mk_score_counts {
  cnt_rows : nat;             (* metrics "rows",        prm_score.py:362 *)
  cnt_decided : nat;          (* metrics "decided",     prm_score.py:363 *)
  cnt_refused : nat;          (* metrics "insufficient", prm_score.py:365 *)
  cnt_seat_failed : nat;      (* metrics "seat_failed", prm_score.py:373 *)
  cnt_agree : nat;            (* metrics "agree",       prm_score.py:364 *)
  cnt_false_green : nat;      (* metrics "false_green", prm_score.py:374 *)
  cnt_false_cut : nat         (* metrics "false_cut",   prm_score.py:375 *)
}.

Definition metrics (rows : list score_row) : score_counts :=
  mk_score_counts
    (length rows)                          (* :362 *)
    (count_rows_pred row_decided rows)     (* :363 *)
    (count_rows_pred row_is_refusal rows)  (* :365 *)
    (count_rows_pred row_is_seat_failed rows) (* :373 *)
    (count_rows_pred row_agree rows)       (* :364 *)
    (count_rows_pred row_false_green rows) (* :374 *)
    (count_rows_pred row_false_cut rows).  (* :375 *)

(* ------------------------------------------------------------------
   4. The per-label map.  Python splits the record list on the label
      boolean and calls metrics on each subset (prm_score.py:390-395),
      and additionally carries label_true / label_false row counts
      (:387-388).  LABEL_KEYS (prm_score.py:189) names the two
      subsets "true" and "false"; the model keeps the boolean split
      itself and leaves the string keys on the Python side.
   ------------------------------------------------------------------ *)

Definition label_true_rows (rows : list score_row) : list score_row :=
  filter (fun r => row_label r) rows.

Definition label_false_rows (rows : list score_row) : list score_row :=
  filter (fun r => negb (row_label r)) rows.

Definition per_label_true (rows : list score_row) : score_counts :=
  metrics (label_true_rows rows).

Definition per_label_false (rows : list score_row) : score_counts :=
  metrics (label_false_rows rows).

(* ------------------------------------------------------------------
   5. The zero-tolerance predicate.  prm_score.py:401
      "zero_tolerance_ok": counts["false_green"] == 0  -- mirrored as
      a boolean equality, so the predicate lives on the Set face and
      the implication theorem in score_theorems.v is a proof bridge
      over Set-level equations.
   ------------------------------------------------------------------ *)

Definition zero_tolerance_ok (c : score_counts) : bool :=
  Nat.eqb (cnt_false_green c) 0.

(* ------------------------------------------------------------------
   6. The two null-honest rate faces, carried as option Q.

   prm_score.py:376  "agreement": round(agree / decided, 6)
                     if decided else None
   prm_score.py:377  "refusal_rate": round(insufficient / n, 6)
                     if n else None

   The honesty law of this leaf: a zero denominator yields None,
   never a fabricated 0.0.  The model makes that behaviour
   structural: the zero branch is None by construction.  The Python
   round-to-six-decimals face is not mirrored (declared boundary,
   see the header): the model carries the exact rational ratio.
   ------------------------------------------------------------------ *)

Definition agreement_rate (rows : list score_row) : option Q :=
  match cnt_decided (metrics rows) with
  | O => None
  | S d =>
      Some (Qmake (Z.of_nat (cnt_agree (metrics rows)))
                   (Pos.of_succ_nat d))
  end.

Definition refusal_rate (rows : list score_row) : option Q :=
  match cnt_rows (metrics rows) with
  | O => None
  | S n =>
      Some (Qmake (Z.of_nat (cnt_refused (metrics rows)))
                   (Pos.of_succ_nat n))
  end.

(* ------------------------------------------------------------------
   7. Rows constructor shorthands used by the differential bridge
   (score_bridge.v) to freeze vectors; plain transparent wrappers.
   ------------------------------------------------------------------ *)

Definition row_of (v : verdict) (lab : bool) : score_row :=
  mk_score_row v lab.
