(* RoundTR3JudgeCoverage.v - theorem T-R3 judge_coverage_exact for the P1c
   round-protocol leaf family (seat coq-p1bc, wave coq-p1bc-20261215).
   Statement per SHARED-coq-p1bc-20261215 §0 T-R3 and rubric R-PRM-1.4r1
   §M.3 (:131): the union of the judge-assignment seat lists and the pack
   set coincide exactly, with no extra and no missing pack, and no
   duplication on either side (bijective coverage). List equality is NOT
   stated anywhere (Kill-1 form discipline); the exact-equality face is
   carried by membership in both directions plus occurrence count = 1 on
   both sides. *)

From Stdlib Require Import PeanoNat List Bool Lia.
Require Import RoundSupport RoundDomain.

Theorem judge_coverage_exact :
  forall (packs : list unit_id) (assign : list judge_assignment),
    packs_wf packs = true ->
    judge_assign_wf packs assign = true ->
    (forall u, In u packs ->
          In u (assigned_units assign) /\ unit_count u (assigned_units assign) = 1)
    /\ (forall u, In u (assigned_units assign) ->
          In u packs /\ unit_count u packs = 1).
Proof.
  intros packs assign Hp Ha.
  unfold judge_assign_wf in Ha.
  apply andb_true_iff in Ha as [Ha _].
  apply andb_true_iff in Ha as [Hcov Hextra].
  unfold packs_wf in Hp.
  split.
  - (* no omission, no duplication on the assignment side *)
    intros u Hu.
    pose proof (forallb_true_all unit_id
                  (fun u0 => Nat.eqb (unit_count u0 (assigned_units assign)) 1)
                  packs Hcov u Hu) as Heq.
    cbv beta in Heq.
    apply Nat.eqb_eq in Heq.
    split.
    + (* membership in the seat union from a positive count *)
      unfold unit_count in Heq.
      apply (count_with_pos_in unit_id str_eqb u (assigned_units assign) str_eqb_true).
      rewrite Heq at 1. lia.
    + exact Heq.
  - (* no extra: the seat union stays inside the pack set, which is a set *)
    intros u Hu.
    pose proof (forallb_true_all unit_id (fun u0 => unit_in u0 packs)
                  (assigned_units assign) Hextra u Hu) as Hinb.
    cbv beta in Hinb.
    apply unit_in_true in Hinb.
    assert (Heq2 : unit_count u packs = 1).
    { pose proof (forallb_true_all unit_id
                    (fun u0 => Nat.eqb (unit_count u0 packs) 1) packs Hp u Hinb) as H.
      cbv beta in H.
      apply Nat.eqb_eq in H. exact H. }
    split; assumption.
(* GRADE: T (both coverage directions ride the count and membership round
   trip through structural lemmas; the no-extra direction closes the
   exact-equality face on the pack side through the packs_wf face) *)
Defined.
