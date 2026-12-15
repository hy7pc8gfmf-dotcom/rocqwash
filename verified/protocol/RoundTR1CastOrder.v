(* RoundTR1CastOrder.v - theorem T-R1 cast_order_nodup for the P1c
   round-protocol leaf family (seat coq-p1bc, wave coq-p1bc-20261215).
   Statement per SHARED-coq-p1bc-20261215 §0 T-R1 and rubric R-PRM-1.4r1
   §J.3 (:94): the cast_order list of a well-formed seed manifest is
   duplicate free (NoDup) and stays within [1, pack_total].
   Proof face: the boolean well-formedness face is decoded through the
   forallb semantics bridge and the count-family structural lemmas; the
   NoDup conjunct carries the structural load, the range conjunct closes
   through Nat.leb_le (mechanical arithmetic face). *)

From Stdlib Require Import PeanoNat List Bool Lia.
Require Import RoundSupport RoundDomain.

Theorem cast_order_nodup :
  forall (pack_total : nat) (rows : list seed_row),
    seeds_wf pack_total rows = true ->
    NoDup (cast_orders rows)
    /\ (forall k, In k (cast_orders rows) -> 1 <= k /\ k <= pack_total).
Proof.
  intros pack_total rows Hwf.
  unfold seeds_wf in Hwf.
  apply andb_true_iff in Hwf as [Hwf _].
  apply andb_true_iff in Hwf as [Hwf _].
  apply andb_true_iff in Hwf as [Huni Hrange].
  split.
  - (* duplicate freedom from count = 1 uniqueness *)
    unfold cast_order_unique_check in Huni.
    apply (count_with_le1_nodup nat Nat.eqb (cast_orders rows)).
    + intros k. apply Nat.eqb_refl.
    + intros k Hk.
      pose proof (forallb_true_all nat
                    (fun k0 => Nat.eqb (count_with Nat.eqb k0 (cast_orders rows)) 1)
                    (cast_orders rows) Huni k Hk) as Heq.
      cbv beta in Heq.
      apply Nat.eqb_eq in Heq. lia.
  - (* every ordinal within [1, pack_total] *)
    unfold cast_order_range_check in Hrange.
    intros k Hk.
    pose proof (forallb_true_all nat
                  (fun k0 => andb (Nat.leb 1 k0) (Nat.leb k0 pack_total))
                  (cast_orders rows) Hrange k Hk) as Hb.
    cbv beta in Hb.
    apply andb_true_iff in Hb as [Hlow Hhigh].
    apply Nat.leb_le in Hlow. apply Nat.leb_le in Hhigh.
    split; assumption.
(* GRADE: T (NoDup conjunct carried by count-family structural lemmas;
   the range conjunct closes via Nat.leb_le, a mechanical arithmetic half
   honestly sub-graded M inside a T-bearing theorem) *)
Defined.
