(* ==================================================================
   series_rec_equiv: linear-recurrence equivalence in exact Q
   arithmetic, with the wave completion of the all-prefix convolution
   induction (seat impl8-dual, RW-UPG8 wave).  The five prototype
   theorems are ported verbatim; new material sits after the verbatim
   block.

   Mission.        Prefix generation of the long-division coefficient
                   list, per-step convolution validity, the Qred
                   step-fold bridge, plus the canon 3.2.2 completion:
                   head-slide and suffix-stability lemmas, the dot
                   split distributivity, the interior split of a
                   later prefix dot, and prefix_satisfies_all_conv
                   (the step-n convolution equation read back from
                   any later prefix).
   Dependencies.   Rocq 9.3 standard library only: QArith List Arith
                   Lia.  No external package.
   References.     Design canon section 3.2.2 (three-step completion
                   route); evidence legs chk_series_rec_equiv.log and
                   coqchk.log report no assumptions.
   Constructivity. Born-clean: zero axiom faces, zero admits, zero
                   aborts; ring and field closure on the rational
                   equivalence closes with zero assumptions; every
                   named theorem reports Print Assumptions = Closed
                   under the global context.
   Build.          Rocq 9.3 only; the local leg uses the explicit
                   opam-root coqc.exe binary, the bare PATH name is
                   banned on every leg; CI rides the coq-verify lane.
   ================================================================== *)

From Stdlib Require Import QArith List Arith Lia.
Import ListNotations.
Local Open Scope Q_scope.

Fixpoint dot_from (f : nat -> Q) (k : nat) (l : list Q) : Q :=
  match l with
  | [] => 0
  | x :: xs => f k * x + dot_from f (S k) xs
  end.

Definition dot_tail (b : nat -> Q) (l : list Q) : Q := dot_from (fun i => b (S i)) 0%nat l.

Fixpoint gen_rev (a : nat -> Q) (b : nat -> Q) (n : nat) : list Q :=
  match n with
  | O => []
  | S m =>
      let rc := gen_rev a b m in
      (/ (b 0%nat) * (a m - dot_tail b rc)) :: rc
  end.

Lemma gen_rev_length : forall (a b : nat -> Q) (n : nat), length (gen_rev a b n) = n.
Proof. intros a b n. induction n as [|m IH]; cbn; [reflexivity | rewrite IH; reflexivity]. Qed.

Lemma gen_rev_tail : forall (a b : nat -> Q) (n : nat), tl (gen_rev a b (S n)) = gen_rev a b n.
Proof. intros a b n. cbn. reflexivity. Qed.

(* Each newly emitted coefficient satisfies the exact convolution equation *)
Theorem linear_recurrence_step_valid : forall (a b : nat -> Q) (n : nat),
  ~ ((b 0%nat) == 0%Q) ->
  (b 0%nat) * (hd 0 (gen_rev a b (S n))) + dot_tail b (gen_rev a b n) == a n.
Proof.
  intros a b n Hb. cbn [gen_rev hd].
  field. exact Hb.
Qed.

Definition add_red (q acc : Q) : Q := Qred (acc + q).

Fixpoint fold_red (terms : list Q) (acc : Q) : Q :=
  match terms with
  | [] => acc
  | q :: qs => fold_red qs (add_red q acc)
  end.

Lemma add_red_correct : forall (q acc : Q), add_red q acc == acc + q.
Proof. intros q acc. unfold add_red. apply Qred_correct. Qed.

Theorem fold_red_eq_sum : forall (terms : list Q) (acc : Q),
  fold_red terms acc == fold_right Qplus 0 terms + acc.
Proof.
  induction terms as [|q qs IH]; intros acc.
  - cbn. ring.
  - cbn [fold_red]. cbn [fold_right].
    rewrite IH. rewrite add_red_correct. ring.
Qed.

Print Assumptions linear_recurrence_step_valid.
Print Assumptions fold_red_eq_sum.

(* ------------------------------------------------------------------ *)
(* Wave completion of the all-prefix convolution induction (design    *)
(* canon section 3.2.2, three steps).  Reading: the prefix generated  *)
(* at step n is gen_rev a b n; its head is the coefficient emitted at *)
(* step n; every earlier coefficient keeps its value in every later   *)
(* prefix.                                                            *)
(* ------------------------------------------------------------------ *)

(* Step 1a: head slide.  The coefficient emitted at step n keeps its
   value at position d of the later prefix generated at n + d.  The
   offset d is the induction measure; no subtraction crosses the
   statement. *)
Lemma nth_slide : forall (a b : nat -> Q) (d n : nat),
  nth d (gen_rev a b (S (n + d))) 0 = hd 0 (gen_rev a b (S n)).
Proof.
  intros a b d. induction d as [|d' IH]; intros n.
  - rewrite Nat.add_0_r. cbn [gen_rev nth hd]. reflexivity.
  - assert (Hpeel : nth (S d') (gen_rev a b (S (n + S d'))) 0
                  = nth d' (gen_rev a b (n + S d')) 0).
    { cbn [gen_rev nth]. reflexivity. }
    rewrite Hpeel, Nat.add_succ_r. apply IH.
Qed.  (* GRADE: T -- offset induction with a one-layer cons peel and a
         list-lemma rewrite *)

(* Step 1b: suffix stability.  Skipping the d newest coefficients of
   the prefix generated at n + d restores the prefix generated at n
   (the d-fold tail iteration, subtraction-free). *)
Lemma skipn_slide : forall (a b : nat -> Q) (d n : nat),
  skipn d (gen_rev a b (n + d)) = gen_rev a b n.
Proof.
  intros a b d. induction d as [|d' IH]; intros n.
  - rewrite Nat.add_0_r. cbn [skipn]. reflexivity.
  - rewrite Nat.add_succ_r. cbn [gen_rev skipn]. apply IH.
Qed.  (* GRADE: T -- offset induction with a one-layer gen_rev peel *)

(* Step 1b, S-form: the suffix of a later prefix read from position
   S d is exactly the prefix generated at n. *)
Lemma skipn_slide_s : forall (a b : nat -> Q) (d n : nat),
  skipn (S d) (gen_rev a b (S (n + d))) = gen_rev a b n.
Proof.
  intros a b d n. cbn [gen_rev skipn]. apply skipn_slide.
Qed.  (* GRADE: T -- named-lemma apply accompanied by a normalization
         step beyond intro handling *)

(* Step 2: dot-product split distributivity over concatenation (the
   design canon names this lemma verbatim). *)
Lemma dot_from_app : forall (b : nat -> Q) (l1 : list Q) (k : nat) (l2 : list Q),
  dot_from b k (l1 ++ l2) == dot_from b k l1 + dot_from b (k + length l1) l2.
Proof.
  intros b l1. induction l1 as [|x xs IH]; intros k l2.
  - cbn. rewrite Nat.add_0_r. ring.
  - cbn [app dot_from length]. rewrite (IH (S k) l2).
    assert (Hs : (S k + length xs)%nat = (k + S (length xs))%nat) by lia.
    rewrite Hs. ring.
Qed.  (* GRADE: T -- list induction with an index-shift rewrite and a
         ring closure on the rational equivalence *)

(* Step 2, interior split: the full dot of a later prefix decomposes
   into the newly emitted head block plus the earlier block with the b
   index shifted by d.  That shift is exactly why the final theorem
   reads the step-n sum from the suffix (where the index restarts at
   zero) rather than from the full later prefix. *)
Lemma later_prefix_sum_split : forall (a b : nat -> Q) (n d : nat),
  dot_tail b (gen_rev a b (n + d)) ==
  dot_from (fun i => b (S i)) 0 (firstn d (gen_rev a b (n + d)))
    + dot_from (fun i => b (S i)) d (gen_rev a b n).
Proof.
  intros a b n d. unfold dot_tail.
  rewrite <- (firstn_skipn d (gen_rev a b (n + d))) at 1.
  rewrite dot_from_app, skipn_slide, Nat.add_0_l, firstn_length, gen_rev_length.
  assert (Hm : Nat.min d (n + d) = d) by (apply Nat.min_l; lia).
  rewrite Hm. reflexivity.
Qed.  (* GRADE: T -- split rewrite chain over firstn/skipn closed by
         natural-number index lemmas *)

(* Step 3: the all-prefix convolution theorem.  For every later prefix
   (offset d arbitrary), the step-n convolution equation holds with
   the coefficient read at position d and the companion sum read from
   the suffix of that same later prefix; both reads restore the
   freshly emitted values, so the convolution equation holds on the
   whole prefix family. *)
Theorem prefix_satisfies_all_conv : forall (a b : nat -> Q) (n d : nat),
  ~ ((b 0%nat) == 0%Q) ->
  (b 0%nat) * nth d (gen_rev a b (S (n + d))) 0
    + dot_tail b (skipn (S d) (gen_rev a b (S (n + d)))) == a n.
Proof.
  intros a b n d Hb.
  rewrite nth_slide, skipn_slide_s.
  exact (linear_recurrence_step_valid a b n Hb).
Qed.  (* GRADE: T -- two slide rewrites feeding the verified step
         theorem; the suffix read keeps the b index at one *)

Print Assumptions nth_slide.
Print Assumptions skipn_slide.
Print Assumptions skipn_slide_s.
Print Assumptions dot_from_app.
Print Assumptions later_prefix_sum_split.
Print Assumptions prefix_satisfies_all_conv.
Print Assumptions gen_rev_length.
Print Assumptions gen_rev_tail.
Print Assumptions add_red_correct.
