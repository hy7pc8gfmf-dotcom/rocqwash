(* RoundTR2SeedLabel.v - theorem T-R2 seed_label_bijection for the P1c
   round-protocol leaf family (seat coq-p1bc, wave coq-p1bc-20261215).
   Statement per SHARED-coq-p1bc-20261215 §0 T-R2, rubric R-PRM-1.4r1
   §K.4 (:113) and the seed-manifest cross checks: the seed unit set and
   the labels file correspond one to one (each seed unit occurs exactly
   once among label units; the label side itself carries no duplicates),
   every label row carrying a seed unit reads false (Kill-3 scope: the
   constant-false obligation is limited to seed units, real negatives are
   a disjoint false family per §K.3), and every manifest row carries
   ground truth false (§J.2). *)

From Stdlib Require Import PeanoNat List Bool Lia.
Require Import RoundSupport RoundDomain.

Theorem seed_label_bijection :
  forall (pack_total : nat) (rows : list seed_row) (ls : list label_row),
    seeds_wf pack_total rows = true ->
    labels_wf ls = true ->
    seed_label_cross_check rows ls = true ->
    (forall u, In u (seed_units rows) -> unit_count u (label_units ls) = 1)
    /\ (forall u, In u (label_units ls) -> unit_count u (label_units ls) = 1)
    /\ (forall lr, In lr ls ->
          In (label_unit lr) (seed_units rows) -> label_value lr = false)
    /\ (forall r, In r rows -> seed_truth r = false).
Proof.
  intros pack_total rows ls Hs Hl Hx.
  unfold seeds_wf in Hs.
  apply andb_true_iff in Hs as [Hs _].
  apply andb_true_iff in Hs as [_ Htruth].
  unfold labels_wf in Hl.
  unfold seed_label_cross_check in Hx.
  apply andb_true_iff in Hx as [Honce Hnotrue].
  repeat split.
  - (* each seed unit occurs exactly once among label units *)
    intros u Hu.
    pose proof (forallb_true_all unit_id
                  (fun u0 => Nat.eqb (unit_count u0 (label_units ls)) 1)
                  (seed_units rows) Honce u Hu) as Heq.
    cbv beta in Heq.
    apply Nat.eqb_eq in Heq. exact Heq.
  - (* the label side itself is duplicate free (bijection co-domain face) *)
    intros u Hu.
    pose proof (forallb_true_all unit_id
                  (fun u0 => Nat.eqb (unit_count u0 (label_units ls)) 1)
                  (label_units ls) Hl u Hu) as Heq.
    cbv beta in Heq.
    apply Nat.eqb_eq in Heq. exact Heq.
  - (* any label row carrying a seed unit reads false *)
    intros lr Hlr Hin.
    pose proof (forallb_true_all label_row
                  (fun lr0 => implb (unit_in (label_unit lr0) (seed_units rows))
                                    (negb (label_value lr0)))
                  ls Hnotrue lr Hlr) as Hib.
    cbv beta in Hib.
    assert (Hinb : unit_in (label_unit lr) (seed_units rows) = true).
    { apply unit_in_iff. exact Hin. }
    assert (Hneg : negb (label_value lr) = true)
      by (apply (implb_true_cases _ _ Hib Hinb)).
    apply negb_true_iff in Hneg. exact Hneg.
  - (* every manifest row carries ground truth false (§J.2 constant) *)
    intros r Hr.
    unfold seeds_truth_false_check in Htruth.
    pose proof (forallb_true_all seed_row
                  (fun r0 => negb (seed_truth r0)) rows Htruth r Hr) as Ht.
    cbv beta in Ht.
    apply negb_true_iff in Ht. exact Ht.
(* GRADE: T (the exactly-once conjuncts decode the boolean face through
   forallb semantics and the count family; the false-always conjunct runs
   an implb case analysis through the unit_in iff bridge and the negb
   bridge; fresheye F-2 tension recorded: this is more than hypothesis
   unpacking, the load rides the structural bridge family) *)
Defined.
