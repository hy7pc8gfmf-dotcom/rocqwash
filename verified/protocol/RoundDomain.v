(* RoundDomain.v - Q domain model of the P1c round-protocol leaf family
   (seat coq-p1bc, wave coq-p1bc-20261215).
   Sources pinned line by line:
     - docs/round4-pilot/r1-derivations/seed-manifest.schema.json
       (md5 fe1b4ac64fec547234bced19ae766552, rubric R-PRM-1.4r1 §J :88-104)
     - docs/round4-pilot/r1-derivations/labels.schema.json
       (md5 f5cc69ea5ed76e7724b851c50228993a, rubric R-PRM-1.4r1 §K :106-114)
     - rubric R-PRM-1.4r1 §M :125-133 (judge-assignment explicit map;
       seat-to-pack union j1:[u01-u03]..j8:[u22,u23] per
       derivation-schema钉死.md §8.2)
   Discipline: all predicates are decidable boolean faces (Set carried);
   uniqueness is expressed as occurrence count = 1, never as a bare Prop
   exists-unique (t07 R3 / red-line-law-path-a v2.4). Zero axioms; no
   unfinished proof marker or proof escape appears anywhere; no checking
   downgrades. Every proof ends Defined. *)

From Stdlib Require Import PeanoNat List Bool String.
Require Import RoundSupport.

(* Carriers. *)
Definition unit_id := string.
Definition judge_id := string.
Definition seed_id := string.

(* Boolean equality on strings backed by the decidability of string equality. *)
Definition str_eqb (a b : string) : bool := if string_dec a b then true else false.

Lemma str_eqb_true : forall a b : string, str_eqb a b = true -> a = b.
Proof.
  intros a b H. unfold str_eqb in H. destruct (string_dec a b) as [Heq | Hne].
  - exact Heq.
  - discriminate H.
(* GRADE: C (discriminance-semantics boundary: case split on string_dec,
   each branch closes definitionally) *)
Defined.

Lemma str_eqb_refl : forall s : string, str_eqb s s = true.
Proof.
  intros s. unfold str_eqb. destruct (string_dec s s) as [Heq | Hne].
  - reflexivity.
  - contradiction.
(* GRADE: C (definitional closure) *)
Defined.

Lemma str_eqb_false : forall a b : string, str_eqb a b = false -> a <> b.
Proof.
  intros a b H Heq. rewrite Heq in H. rewrite str_eqb_refl in H. discriminate H.
(* GRADE: C (discriminance-semantics boundary, same shape as str_eqb_true) *)
Defined.

(* Boolean membership over unit ids. *)
Definition unit_in (u : unit_id) (us : list unit_id) : bool :=
  existsb (fun v => str_eqb u v) us.

Lemma unit_in_true : forall (u : unit_id) (us : list unit_id),
  unit_in u us = true -> In u us.
Proof.
  intros u us H. apply existsb_exists in H. destruct H as [v [Hin Hv]].
  rewrite <- (str_eqb_true u v Hv) in Hin. exact Hin.
(* GRADE: T (existsb semantics decoding plus rewrite chain) *)
Defined.

Lemma in_unit_in : forall (u : unit_id) (us : list unit_id),
  In u us -> unit_in u us = true.
Proof.
  intros u us Hin. apply existsb_exists. destruct us as [| v t].
  - destruct Hin.
  - destruct Hin as [Hvu | Ht].
    + exists v. split.
      * left. reflexivity.
      * rewrite Hvu. apply str_eqb_refl.
    + exists u. split.
      * right. exact Ht.
      * apply str_eqb_refl.
(* GRADE: T (membership case analysis with witness construction) *)
Defined.

Lemma unit_in_iff : forall (u : unit_id) (us : list unit_id),
  unit_in u us = true <-> In u us.
Proof.
  intros u us. split.
  - apply unit_in_true.
  - apply in_unit_in.
(* GRADE: C (conjunction of the two directions already established) *)
Defined.

(* Occurrence counting over unit ids (count_occ = 1 uniqueness face). *)
Definition unit_count (u : unit_id) (us : list unit_id) : nat :=
  count_with str_eqb u us.

(* §J.2 row form, zero variants: five keys, seed id and pack unit id kept as
   two distinct keys (the round-4 dual-caliber incident), ground truth
   constant false, 1-based cast order, provenance note. *)
Record seed_row := MkSeedRow {
  seed_key : seed_id;
  seed_unit : unit_id;
  seed_truth : bool;
  cast_order : nat;
  seed_note : string
}.

(* §K.2 row form: unit id plus ground-truth label. *)
Record label_row := MkLabelRow {
  label_unit : unit_id;
  label_value : bool
}.

(* §M.1 judge-assignment explicit map: one seat and its pack list. *)
Definition judge_assignment := (judge_id * (list unit_id))%type.

Definition assigned_units (assign : list judge_assignment) : list unit_id :=
  List.concat (map snd assign).

Definition seed_units (rows : list seed_row) : list unit_id := map seed_unit rows.
Definition cast_orders (rows : list seed_row) : list nat := map cast_order rows.
Definition label_units (ls : list label_row) : list unit_id := map label_unit ls.

(* §J.3 cast_order law: pairwise distinct ordinals, expressed as count = 1. *)
Definition cast_order_unique_check (rows : list seed_row) : bool :=
  forallb (fun k => Nat.eqb (count_with Nat.eqb k (cast_orders rows)) 1)
          (cast_orders rows).

(* §J.3 cast_order law: every ordinal within [1, pack_total]. *)
Definition cast_order_range_check (pack_total : nat) (rows : list seed_row) : bool :=
  forallb (fun k => andb (Nat.leb 1 k) (Nat.leb k pack_total)) (cast_orders rows).

(* §J.2 + schema cross_checks[3]: every manifest row carries ground truth false. *)
Definition seeds_truth_false_check (rows : list seed_row) : bool :=
  forallb (fun r => negb (seed_truth r)) rows.

(* schema cross_checks[2]: seed unit ids pairwise distinct, count = 1 form. *)
Definition seed_units_unique_check (rows : list seed_row) : bool :=
  forallb (fun u => Nat.eqb (unit_count u (seed_units rows)) 1) (seed_units rows).

(* Whole seed-manifest well-formedness face (§J schema row form). *)
Definition seeds_wf (pack_total : nat) (rows : list seed_row) : bool :=
  cast_order_unique_check rows
  && cast_order_range_check pack_total rows
  && seeds_truth_false_check rows
  && seed_units_unique_check rows.

(* §K labels file face: label unit ids pairwise distinct, count = 1 form. *)
Definition labels_wf (ls : list label_row) : bool :=
  forallb (fun u => Nat.eqb (unit_count u (label_units ls)) 1) (label_units ls).

(* §K.4 consumer-side cross assertion, boolean face:
   every seed unit occurs exactly once among label units, and no label row
   carrying a seed unit is marked true (seed rows are false ALWAYS; real
   negatives stay outside the seed set per §K.3 two disjoint families). *)
Definition seed_label_cross_check (rows : list seed_row) (ls : list label_row) : bool :=
  forallb (fun u => Nat.eqb (unit_count u (label_units ls)) 1) (seed_units rows)
  && forallb (fun lr => implb (unit_in (label_unit lr) (seed_units rows))
                              (negb (label_value lr))) ls.

(* Pack set face: the pack set itself is a set (count = 1 per member). *)
Definition packs_wf (packs : list unit_id) : bool :=
  forallb (fun u => Nat.eqb (unit_count u packs) 1) packs.

(* §M.1 judge-assignment well-formedness face:
   - every pack covered exactly once by the seat union (no omission, no
     duplication, §M.3 exact-equality assertion);
   - nothing outside the pack set (no extra, §M.3 no-silent-shrink);
   - per-seat lists duplicate free. *)
Definition judge_assign_wf (packs : list unit_id) (assign : list judge_assignment) : bool :=
  forallb (fun u => Nat.eqb (unit_count u (assigned_units assign)) 1) packs
  && forallb (fun u => unit_in u packs) (assigned_units assign)
  && forallb (fun ja => forallb (fun u => Nat.leb (unit_count u (snd ja)) 1) (snd ja))
             assign.
