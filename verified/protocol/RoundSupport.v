(* RoundSupport.v - mechanical boolean bridge family for the P1c round
   protocol leaf family (seat coq-p1bc, wave coq-p1bc-20261215).
   Discipline: every named construction is Set carried; Prop appears only as
   the proof bridge face of the lemmas. Zero axioms; no unfinished proof
   marker or proof escape appears anywhere; no checking downgrades. Every
   proof ends Defined (transparency law). *)

From Stdlib Require Import PeanoNat List Bool Lia.

(* forallb semantics: a true forallb answer decides every member. *)
Lemma forallb_true_all :
  forall (A : Type) (f : A -> bool) (l : list A),
    forallb f l = true -> forall x, In x l -> f x = true.
Proof.
  intros A f l. induction l as [| a t IH]; simpl.
  - intros H x Hx. destruct Hx.
  - intros H x Hx. apply andb_true_iff in H as [Hf Hrec].
    destruct Hx as [Ha | Ht].
    + subst a. exact Hf.
    + exact (IH Hrec x Ht).
(* GRADE: T (structural list induction) *)
Defined.

(* implb closure: antecedent true forces consequent true. *)
Lemma implb_true_cases :
  forall (a b : bool), implb a b = true -> a = true -> b = true.
Proof.
  intros a b H Ha. rewrite Ha in H. simpl in H. exact H.
(* GRADE: C (definitional closure of implb on the true antecedent) *)
Defined.

(* Generic occurrence counter over a boolean equality. *)
Fixpoint count_with {A : Type} (eqb : A -> A -> bool) (x : A) (l : list A) : nat :=
  match l with
  | nil => 0
  | y :: t => (if eqb x y then 1 else 0) + count_with eqb x t
  end.

(* Membership forces a positive count, under a reflexive boolean equality. *)
Lemma count_with_in_pos :
  forall (A : Type) (eqb : A -> A -> bool) (x : A) (l : list A),
    (forall a, eqb a a = true) -> In x l -> 0 < count_with eqb x l.
Proof.
  intros A eqb x l. induction l as [| y t IH].
  - intros _ H. destruct H.
  - intros Href H. destruct H as [Hy | Ht].
    + subst y. cbn. rewrite (Href x). cbn. lia.
    + specialize (IH Href Ht). cbn. lia.
(* GRADE: T (structural list induction) *)
Defined.

(* A positive count forces membership, under a sound boolean equality. *)
Lemma count_with_pos_in :
  forall (A : Type) (eqb : A -> A -> bool) (x : A) (l : list A),
    (forall a b, eqb a b = true -> a = b) -> 0 < count_with eqb x l -> In x l.
Proof.
  intros A eqb x l Hconv. induction l as [| y t IH]; simpl.
  - intros H. lia.
  - intros H. destruct (eqb x y) eqn:E.
    + left. symmetry. exact (Hconv x y E).
    + cbn in H. right. apply IH. exact H.
(* GRADE: T (structural list induction with boolean case analysis) *)
Defined.

(* At most one occurrence per element yields a duplicate free list. *)
Lemma count_with_le1_nodup :
  forall (A : Type) (eqb : A -> A -> bool) (l : list A),
    (forall a, eqb a a = true) ->
    (forall x, In x l -> count_with eqb x l <= 1) ->
    NoDup l.
Proof.
  intros A eqb l. induction l as [| a t IH]; simpl.
  - intros _. constructor.
  - intros Href Hbound. constructor.
    + intro Hin.
      specialize (Hbound a (or_introl eq_refl)). cbn in Hbound.
      rewrite (Href a) in Hbound. cbn in Hbound.
      assert (Hpos : 0 < count_with eqb a t) by (apply (count_with_in_pos A eqb a t Href Hin)).
      lia.
    + apply IH.
      * exact Href.
      * intros x0 Hx0. specialize (Hbound x0 (or_intror Hx0)). cbn in Hbound. lia.
(* GRADE: T (structural list induction driving the NoDup constructors) *)
Defined.
