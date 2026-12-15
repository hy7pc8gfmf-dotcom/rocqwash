(* ==================================================================== *)
(* ledger_model.v - the Q-domain model of the PRM calibration ledger:    *)
(* the landed row record, the admission-state lookup (last matching row  *)
(* in file order), and the dual-axis seen set (id axis + fingerprint     *)
(* carrier axis) with the seen-set-idempotent append.                    *)
(* Purpose.  P1b ledger-leaf construction seat (wave coq-p1bc-20261215,  *)
(*   branch feat/coq-p1bc).  Transcribes the state/seen-set section of   *)
(*   rocqwash tools/prm_ledger.py into a constructive Set-carried Rocq   *)
(*   model.  The three leaf theorems (state_frame, seen_set_idempotence, *)
(*   rubric_ver_closed) are proved in ledger_theorems.v, a separate      *)
(*   single-writer file in the same directory.                           *)
(* Sources.  First-hand 2026-12-15 reads of tools/prm_ledger.py:         *)
(*   VERDICTS :105, RECORD_FIELDS :106-107, fingerprint four carrier     *)
(*   keys :143-150, validate_record :167-200 (verdict vocabulary gate    *)
(*   :188-190), append_record parse-before-write + dual-axis seen set    *)
(*   + skip branches :281-336, state_face last-match semantics           *)
(*   :355-383, stats_face fold reading :386-401.                         *)
(* Dependencies.  Stdlib (QArith_base List String) + ListNotations;      *)
(*   sibling ledger_theorems.vo consumes every definition below (the     *)
(*   TG5 zero-consumption red has no owner here).                        *)
(* Constructivity.  Born-clean path A: Set-carried definitions, zero     *)
(*   Axiom, zero Admitted, zero Abort, zero Unset Checking; zero Prop    *)
(*   on statement faces (Prop rides only inside proofs); all proofs in   *)
(*   the theorem file end in Defined (transparent); every theorem there  *)
(*   carries a Print Assumptions audit (expected Closed).                *)
(* Boundary (registered model limits - honest faces, not silent gaps):   *)
(*   1. sha256 face out of bounds: the live fingerprint is sha256 over   *)
(*      the four carrier keys (:149-150); no collision-freedom axiom is  *)
(*      admissible (constructive red line), so the model carries the     *)
(*      fingerprint as an opaque key and the idempotence theorems are    *)
(*      conditional on seen-key membership.  They hold for every key     *)
(*      assignment, so the opaque key costs the leaf nothing.            *)
(*   2. String fields (round/domain/actor/batch per :183-187) are        *)
(*      modeled as decidable ordinal keys; string identity and the       *)
(*      sanitize_token face (:248-249) are out of this model.            *)
(*   3. rubric_ver: the live validator enforces a non-empty string only  *)
(*      (:183-187); the calibration ledger carries eight distinct        *)
(*      observed values (measured 2026-12-15 in                          *)
(*      docs/prm-calibration-ledger.jsonl: R-PRM-1.0 x20, R-PRM-1.1 x1,  *)
(*      R-PRM-1.2 x91, R-PRM-1.3 x13, R-PRM-1.3-20261212 x8,             *)
(*      R-PRM-1.4 x44, R-PRM-1.4r1 x61, R-PRM-1.4r1-20261213 x1).        *)
(*      The closed inductive below is the MODEL-face frozen inventory    *)
(*      of that measured set; no cross-chain consistency law is claimed  *)
(*      (the killed claim F1 stays killed - five-seat kill, framework    *)
(*      plan section 8.2).                                               *)
(*   4. metrics numbers live in the Q domain (exact rationals): the      *)
(*      Python non-finite gate _check_finite (:153-164: NaN is not       *)
(*      data) is vacuously closed here because Q has no NaN              *)
(*      inhabitant; the float face stays Python-side.                    *)
(* Build.  Rocq 9.3 explicit binary                                      *)
(*   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/  *)
(*   coqc.exe (coqchk same root); the bare PATH name is banned.          *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

From Stdlib Require Import QArith_base List String.
Import ListNotations.
Open Scope string_scope.

(* ============ 1. Admission-state vocabulary (VERDICTS :105) ========== *)

(* Mirror of VERDICTS = ("admitted", "not-admitted", "pending") :105.  *)
(* The validator admits exactly these three (:188-190) and state_face   *)
(* rejects any stored verdict outside them (:373-376).                  *)
Inductive admission_verdict : Set :=
  | Av_admitted
  | Av_not_admitted
  | Av_pending.

(* Decidable equality over the closed three-value vocabulary. *)
Definition admission_verdict_eqb (a b : admission_verdict) : bool :=
  match a, b with
  | Av_admitted, Av_admitted => true
  | Av_not_admitted, Av_not_admitted => true
  | Av_pending, Av_pending => true
  | _, _ => false
  end.

(* ============ 2. rubric_ver closed inventory (measured) ============= *)

(* MODEL-face frozen inventory of the eight rubric_ver strings measured *)
(* in the live calibration ledger on 2026-12-15 (counts in the comment  *)
(* column).  Closure is carried by the inductive definition itself: no  *)
(* ninth inhabitant can be constructed, which is exactly the shape the  *)
(* leaf theorem rubric_ver_closed certifies.                            *)
Inductive rubric_ver : Set :=
  | Rv_1_0              (* "R-PRM-1.0"             x20 *)
  | Rv_1_1              (* "R-PRM-1.1"             x1  *)
  | Rv_1_2              (* "R-PRM-1.2"             x91 *)
  | Rv_1_3              (* "R-PRM-1.3"             x13 *)
  | Rv_1_3_20261212     (* "R-PRM-1.3-20261212"    x8  *)
  | Rv_1_4              (* "R-PRM-1.4"             x44 *)
  | Rv_1_4r1            (* "R-PRM-1.4r1"           x61 *)
  | Rv_1_4r1_20261213.  (* "R-PRM-1.4r1-20261213"  x1  *)

Definition rubric_ver_all : list rubric_ver :=
  [Rv_1_0; Rv_1_1; Rv_1_2; Rv_1_3; Rv_1_3_20261212; Rv_1_4; Rv_1_4r1;
   Rv_1_4r1_20261213].

Definition rubric_ver_eqb (a b : rubric_ver) : bool :=
  match a, b with
  | Rv_1_0, Rv_1_0 => true
  | Rv_1_1, Rv_1_1 => true
  | Rv_1_2, Rv_1_2 => true
  | Rv_1_3, Rv_1_3 => true
  | Rv_1_3_20261212, Rv_1_3_20261212 => true
  | Rv_1_4, Rv_1_4 => true
  | Rv_1_4r1, Rv_1_4r1 => true
  | Rv_1_4r1_20261213, Rv_1_4r1_20261213 => true
  | _, _ => false
  end.

(* Membership of the closed inventory (boolean face, Set-carried). *)
Definition rubric_ver_in (rv : rubric_ver) : bool :=
  existsb (fun v => rubric_ver_eqb v rv) rubric_ver_all.

(* Duplicate-free check over the frozen inventory (computed, not        *)
(* asserted: the certificate theorem in the theorem file runs this).    *)
Fixpoint rubric_ver_nodupb (l : list rubric_ver) : bool :=
  match l with
  | [] => true
  | a :: l' =>
      negb (existsb (fun b => rubric_ver_eqb a b) l')
      && rubric_ver_nodupb l'
  end.

(* The verbatim live strings, one per constructor (single name table:   *)
(* the parse face below reuses it, so no second literal source exists). *)
Definition rv_name (rv : rubric_ver) : string :=
  match rv with
  | Rv_1_0 => "R-PRM-1.0"
  | Rv_1_1 => "R-PRM-1.1"
  | Rv_1_2 => "R-PRM-1.2"
  | Rv_1_3 => "R-PRM-1.3"
  | Rv_1_3_20261212 => "R-PRM-1.3-20261212"
  | Rv_1_4 => "R-PRM-1.4"
  | Rv_1_4r1 => "R-PRM-1.4r1"
  | Rv_1_4r1_20261213 => "R-PRM-1.4r1-20261213"
  end.

(* Parse face over the closed inventory: an unknown version string      *)
(* parses to None (the model invents nothing).  Live-face note:         *)
(* validate_record :183-187 accepts ANY non-empty string for rubric_ver *)
(* - this closed parse face is model-side only, which is precisely the  *)
(* divergence registered in the killed claim F1.                        *)
Definition rv_of_name (s : string) : option rubric_ver :=
  if String.eqb s (rv_name Rv_1_0) then Some Rv_1_0
  else if String.eqb s (rv_name Rv_1_1) then Some Rv_1_1
  else if String.eqb s (rv_name Rv_1_2) then Some Rv_1_2
  else if String.eqb s (rv_name Rv_1_3) then Some Rv_1_3
  else if String.eqb s (rv_name Rv_1_3_20261212) then Some Rv_1_3_20261212
  else if String.eqb s (rv_name Rv_1_4) then Some Rv_1_4
  else if String.eqb s (rv_name Rv_1_4r1) then Some Rv_1_4r1
  else if String.eqb s (rv_name Rv_1_4r1_20261213)
       then Some Rv_1_4r1_20261213
  else None.

(* ============ 3. The landed row (record + entry face) =============== *)

(* One landed ledger row.  RECORD_FIELDS :106-107 (the eight validated  *)
(* record fields) plus the landed entry identity fields minted by       *)
(* append_record :310-324 (id, fingerprint).  String faces are ordinal  *)
(* keys (boundary note 2); metrics values live in Q (boundary note 4);  *)
(* id and fingerprint are opaque keys (boundary note 1).                *)
Record ledger_row : Set := Mk_row {
  row_id : nat;                  (* entry id axis; live mint :248-249 *)
  row_domain : nat;              (* domain key (non-empty string face :183-187) *)
  row_round : nat;               (* round key *)
  row_rubric_ver : rubric_ver;   (* closed inventory value (section 2) *)
  row_pilot_n : nat;             (* non-negative integer face :191-195 *)
  row_metrics : list (nat * Q);  (* metric key ordinal x Q value *)
  row_verdict : admission_verdict; (* VERDICTS :105 value *)
  row_actor : nat;               (* actor key *)
  row_batch : nat;               (* batch key (carrier field) *)
  row_fp : nat                   (* fingerprint carrier key (opaque) *)
}.

(* ============ 4. State lookup: last matching row in file order ====== *)

(* Mirror of state_face :355-383: admission_state is the verdict of the *)
(* LAST matching row in file order (a same-round re-verdict resolves to *)
(* the later recording, :358-361); a domain with no recorded rounds has *)
(* no state to report - the model returns None where the tool exits 9   *)
(* (:368-370, an unrecorded state is never invented).  stats_face folds *)
(* the same law per domain (:386-401), so the fold reading below is the *)
(* shared core of both faces.                                           *)
Definition state_step (d : nat) (acc : option admission_verdict)
  (row : ledger_row) : option admission_verdict :=
  if Nat.eqb (row_domain row) d then Some (row_verdict row) else acc.

Definition state_of (d : nat) (L : list ledger_row) : option admission_verdict :=
  fold_left (state_step d) L None.

(* ============ 5. Seen-set dual axes + idempotent append ============= *)

(* Mirror of append_record :281-336.  The live face builds two seen     *)
(* maps over the existing ledger (:289-297: seen_ids from the id field, *)
(* seen_fps from the fingerprint field; the setdefault first-wins dedup *)
(* only affects WHICH entry is reported on a skip, not whether the      *)
(* branch skips, so membership-list modeling below is faithful for the  *)
(* branch behavior).  Then: the id axis catches an exact replay         *)
(* (:303-305), the fingerprint carrier axis catches a same-carrier      *)
(* different-id replay (:306-308), and only a fresh record appends one  *)
(* row (:309-331, write-through append-only).                           *)
Definition id_axis_hit (i : nat) (L : list ledger_row) : bool :=
  existsb (fun row => Nat.eqb (row_id row) i) L.

Definition fp_axis_hit (k : nat) (L : list ledger_row) : bool :=
  existsb (fun row => Nat.eqb (row_fp row) k) L.

Definition append_row (L : list ledger_row) (r : ledger_row) : list ledger_row :=
  if id_axis_hit (row_id r) L then L
  else if fp_axis_hit (row_fp r) L then L
  else L ++ [r].
