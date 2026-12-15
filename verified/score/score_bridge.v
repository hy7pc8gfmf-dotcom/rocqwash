(* ==================================================================
   P1b score leaf: differential bridge, frozen-vector certificate face
   (seat build-score, wave coq-p1bc-20261215; branch feat/coq-p1bc,
   self-activated tip 73ce12f, 2026-12-15).

   Purpose.        Pin the Python scorer's frozen answers as
                   computational-witness certificates (C grade in the
                   C/M/T canon: certificate face has value, is NOT
                   KPI-counted as theorems).  The Python side was
                   consumed through the registered MCP face
                   mcp__rocqwash__prm_score (schema rocqwash-prm-score/1,
                   rubric R-PRM-1.0), four frozen row vectors, each
                   call rc 0:

     SB-1  four-verdict clean batch   -> counts 4/2/1/1, agree 2,
            zero_tolerance_ok true, agreement 1.0, refusal_rate 0.25,
            label_true 3 + label_false 1, per_label true rows 3 /
            false rows 1.
     SB-2  zero-tolerance trip        -> false_green 1, false_cut 1,
            zero_tolerance_ok false, agreement 0.0, refusal_rate 0.0.
     SB-3  empty batch                -> agreement null,
            refusal_rate null (no fabricated 0.0), counts all zero.
     SB-4  single INSUFFICIENT row    -> decided 0, agreement null,
            refusal_rate 1.0 -- the two denominators are visibly
            distinct (the decided counter vs the total row count).

   Differential mapping note: Python returns rounded floats (1.0,
   0.25, 0.0, 1.0) or null; the model carries exact rationals with
   the same numerator/denominator provenance (Qmake agree decided,
   Qmake refused rows).  The bridge pins the (numerator, denominator)
   pairs and the null face, which is the exact-math counterpart of
   the Python values; the round-to-six-decimals face itself is a
   declared model boundary (score_model.v header).

   Proof shape: every certificate is vm_compute + reflexivity -- an
   honest computational witness, graded C and excluded from the
   theorem KPI face (which lives in score_theorems.v: T-S1..T-S4).
   ================================================================== *)

From Stdlib Require Import QArith.QArith.
From Stdlib Require Import List.
Import ListNotations.
Require Import score_model.
Require Import score_theorems.

(* ------------------------------------------------------------------
   Frozen vectors (transcribed literally; never derived from the
   model).  Constructor order mirrors the JSON rows byte order of
   the four MCP-face calls listed in the header.
   ------------------------------------------------------------------ *)

Definition frozen_rows_sb1 : list score_row :=
  [row_of MATCH true; row_of MISMATCH false;
   row_of REFUSAL true; row_of SEAT_FAILED true].

Definition frozen_rows_sb2 : list score_row :=
  [row_of MATCH false; row_of MISMATCH true].

Definition frozen_rows_sb3 : list score_row := nil.

Definition frozen_rows_sb4 : list score_row := [row_of REFUSAL true].

(* ------------------------------------------------------------------
   SB-1 certificates (Python: counts 4/2/1/1 agree 2 fg 0 fc 0;
   per_label true 3 rows decided 1 / false 1 row decided 1;
   zero_tolerance_ok true; agreement 1.0; refusal_rate 0.25).
   ------------------------------------------------------------------ *)

Lemma bridge_sb1_counts :
  metrics frozen_rows_sb1 = mk_score_counts 4 2 1 1 2 0 0.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb1_per_label :
  per_label_true frozen_rows_sb1 = mk_score_counts 3 1 1 1 1 0 0
  /\ per_label_false frozen_rows_sb1 = mk_score_counts 1 1 0 0 1 0 0.
Proof. split; vm_compute; reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb1_zero_tolerance_ok :
  zero_tolerance_ok (metrics frozen_rows_sb1) = true.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb1_rates :
  agreement_rate frozen_rows_sb1 = Some (Qmake 2 2)
  /\ refusal_rate frozen_rows_sb1 = Some (Qmake 1 4).
Proof. split; vm_compute; reflexivity. Qed.  (* GRADE: C *)

(* ------------------------------------------------------------------
   SB-2 certificates (Python: counts 2/2/0/0 agree 0 fg 1 fc 1;
   zero_tolerance_ok false; agreement 0.0; refusal_rate 0.0).
   This is the zero-tolerance trip vector: false_green > 0 and the
   predicate reports false, live.
   ------------------------------------------------------------------ *)

Lemma bridge_sb2_counts :
  metrics frozen_rows_sb2 = mk_score_counts 2 2 0 0 0 1 1.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb2_zero_tolerance_trips :
  zero_tolerance_ok (metrics frozen_rows_sb2) = false.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb2_rates :
  agreement_rate frozen_rows_sb2 = Some (Qmake 0 2)
  /\ refusal_rate frozen_rows_sb2 = Some (Qmake 0 2).
Proof. split; vm_compute; reflexivity. Qed.  (* GRADE: C *)

(* ------------------------------------------------------------------
   SB-3 certificates (Python: all counters zero; agreement null;
   refusal_rate null; zero_tolerance_ok true on false_green 0).
   ------------------------------------------------------------------ *)

Lemma bridge_sb3_counts :
  metrics frozen_rows_sb3 = mk_score_counts 0 0 0 0 0 0 0.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb3_empty_batch_null :
  agreement_rate frozen_rows_sb3 = None
  /\ refusal_rate frozen_rows_sb3 = None.
Proof. split; vm_compute; reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb3_zero_tolerance_ok :
  zero_tolerance_ok (metrics frozen_rows_sb3) = true.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

(* ------------------------------------------------------------------
   SB-4 certificates (Python: counts 1/0/1/0; agreement null while
   refusal_rate 1.0 -- the distinct-denominator honesty vector).
   ------------------------------------------------------------------ *)

Lemma bridge_sb4_counts :
  metrics frozen_rows_sb4 = mk_score_counts 1 0 1 0 0 0 0.
Proof. vm_compute. reflexivity. Qed.  (* GRADE: C *)

Lemma bridge_sb4_split_denominators :
  agreement_rate frozen_rows_sb4 = None
  /\ refusal_rate frozen_rows_sb4 = Some (Qmake 1 1).
Proof. split; vm_compute; reflexivity. Qed.  (* GRADE: C *)

(* ------------------------------------------------------------------
   Print Assumptions evidence: every certificate must report
   "Closed under the global context".
   ------------------------------------------------------------------ *)

Print Assumptions bridge_sb1_counts.
Print Assumptions bridge_sb1_per_label.
Print Assumptions bridge_sb1_zero_tolerance_ok.
Print Assumptions bridge_sb1_rates.
Print Assumptions bridge_sb2_counts.
Print Assumptions bridge_sb2_zero_tolerance_trips.
Print Assumptions bridge_sb2_rates.
Print Assumptions bridge_sb3_counts.
Print Assumptions bridge_sb3_empty_batch_null.
Print Assumptions bridge_sb3_zero_tolerance_ok.
Print Assumptions bridge_sb4_counts.
Print Assumptions bridge_sb4_split_denominators.
