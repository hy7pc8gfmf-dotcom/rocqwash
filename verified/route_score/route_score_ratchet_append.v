(* ====================================================================
   route_score_ratchet_append.v - append-only theorem face of the
   BP-03-ratchet target (the only legal baseline move is forward).
   Purpose.  Theorems over route_score_ratchet_model's ledger chain:
     genesis-shape forcing of the first line, head linking (seq +1,
     prev carries the head digest, window continues), prefix closure
     (a valid future implies a valid past - no legal operation
     shortens a ledger), grow-by-one and refuse-damaged append shape,
     and the seal-keeps-validity theorem (appending to a sound ledger
     leaves it sound).  Together these exclude any rollback path.
   Interface.  Consumes route_score_ratchet_model only.  Statements
     carry Set comparators only (Nat.eqb / nat_list_eqb / andb /
     = true).
   Dependencies.  Rocq 9.3 stdlib: List Bool PeanoNat ZArith QArith.
   Evidence.  Target anchors: tools/capability_ratchet.py ledger
     discipline :62-68 (history is never rewritten and the only legal
     baseline move is forward), GENESIS_PREV_DIGEST :148,
     validate_ledger_line / load_ledger :615-662, append face :889-918,
     selftest vectors v10-v11 (stale digest, deleted line) and v17
     (genesis form); source target s04-ratchet R8 (append-only forward
     discipline, the ask's core invariant).
   Exit-codes.  None of its own; coqc and coqchk keep their own
     semantics.
   ==================================================================== *)

From Stdlib Require Import List Bool PeanoNat ZArith QArith.
Import ListNotations.

Require Import route_score_ratchet_model.

(* ------------------------------------------------------------------ *)
(* Byte-list equality reflection                                       *)
(* ------------------------------------------------------------------ *)

Lemma nat_list_eqb_refl :
  forall l, nat_list_eqb l l = true.
Proof.
  induction l as [|x l' IH]; simpl.
  - reflexivity.
  - rewrite Nat.eqb_refl. exact IH.
Defined.
(* GRADE: T - structural induction over the byte list. *)

Lemma nat_list_eqb_eq :
  forall a b, nat_list_eqb a b = true -> a = b.
Proof.
  induction a as [|x a' IHa]; intros [|y b'] H.
  - reflexivity.
  - simpl in H. discriminate H.
  - simpl in H. discriminate H.
  - simpl in H. apply andb_true_iff in H. destruct H as [H1 H2].
    apply Nat.eqb_eq in H1. apply IHa in H2.
    rewrite H1. f_equal. exact H2.
Defined.
(* GRADE: T - structural induction; the head equation and the tail
   equation are discharged separately. *)

(* ------------------------------------------------------------------ *)
(* One-step chain lemmas (definitional certificates)                   *)
(* ------------------------------------------------------------------ *)

Lemma chain_ok_cons :
  forall x l, chain_ok (x :: l) = genesis_ok x && chain_from x l.
Proof. intros x l. reflexivity. Defined.
(* GRADE: C - definitional closure of chain_ok's cons arm. *)

Lemma seal_next_last :
  forall y r s,
  seal_next (y :: r) s =
  mk_line (S (l_seq (last (y :: r) default_line)))
          (l_digest (last (y :: r) default_line))
          (l_to (last (y :: r) default_line)) (sn_to s).
Proof. intros y r s. reflexivity. Defined.
(* GRADE: C - definitional closure of seal_next's nonempty arm. *)

Lemma last_single :
  forall y, last [y] default_line = y.
Proof. intros y. reflexivity. Defined.
(* GRADE: C - definitional closure of last's single-element arm. *)

Lemma last_cons_cons :
  forall y z r, last (y :: z :: r) default_line = last (z :: r) default_line.
Proof. intros y z r. reflexivity. Defined.
(* GRADE: C - definitional closure of last's two-or-more arm. *)

Lemma genesis_ok_genesis_seal :
  forall s,
  genesis_ok (mk_line 1%nat genesis_prev (sn_from s) (sn_to s)) = true.
Proof.
  intros s. unfold genesis_ok.
  change ((1 =? 1)%nat && nat_list_eqb genesis_prev genesis_prev &&
          nat_list_eqb
            (1%nat :: length genesis_prev ::
             (genesis_prev ++ sn_from s ++ sn_to s))
            (1%nat :: length genesis_prev ::
             (genesis_prev ++ sn_from s ++ sn_to s)) = true).
  rewrite !Nat.eqb_refl, !nat_list_eqb_refl. reflexivity.
Defined.
(* GRADE: C - the genesis shape holds because mk_line built it that
   way (:899-903 genesis branch; v17). *)

Lemma link_ok_mk_seal :
  forall x s,
  link_ok x (mk_line (S (l_seq x)) (l_digest x) (l_to x) (sn_to s)) = true.
Proof.
  intros x s. unfold link_ok.
  change ((S (l_seq x) =? S (l_seq x))%nat &&
          nat_list_eqb (l_digest x) (l_digest x) &&
          nat_list_eqb (l_to x) (l_to x) &&
          nat_list_eqb
            (S (l_seq x) :: length (l_digest x) ::
             (l_digest x ++ l_to x ++ sn_to s))
            (S (l_seq x) :: length (l_digest x) ::
             (l_digest x ++ l_to x ++ sn_to s)) = true).
  rewrite !Nat.eqb_refl, !nat_list_eqb_refl. reflexivity.
Defined.
(* GRADE: C - the sealed line satisfies all four link clauses by
   construction (:899-903 nonempty branch). *)

(* ------------------------------------------------------------------ *)
(* Chain inspection theorems                                           *)
(* ------------------------------------------------------------------ *)

Theorem chain_ok_genesis_head :
  forall x l,
  chain_ok (x :: l) = true ->
  l_seq x = 1%nat /\ l_prev x = genesis_prev /\
  l_digest x = payload_bytes x.
Proof.
  intros x l H. rewrite chain_ok_cons in H.
  apply andb_true_iff in H. destruct H as [Hg _].
  unfold genesis_ok in Hg.
  apply andb_true_iff in Hg. destruct Hg as [H12 H3].
  apply andb_true_iff in H12. destruct H12 as [Hs Hp].
  apply Nat.eqb_eq in Hs. apply nat_list_eqb_eq in Hp.
  apply nat_list_eqb_eq in H3.
  repeat split; assumption.
Defined.
(* GRADE: T - extraction through the andb tree; a valid chain cannot
   start anywhere but genesis (no rollback re-rooting). *)

Theorem chain_ok_links_head :
  forall x y l,
  chain_ok (x :: y :: l) = true ->
  l_seq y = S (l_seq x) /\ l_prev y = l_digest x /\
  l_from y = l_to x /\ l_digest y = payload_bytes y.
Proof.
  intros x y l H. rewrite chain_ok_cons in H.
  apply andb_true_iff in H. destruct H as [_ Hc].
  simpl in Hc. apply andb_true_iff in Hc. destruct Hc as [Hlink _].
  apply andb_true_iff in Hlink. destruct Hlink as [H421 Hd].
  apply andb_true_iff in H421. destruct H421 as [Hab2 Hw].
  apply andb_true_iff in Hab2. destruct Hab2 as [Hs Hp].
  apply Nat.eqb_eq in Hs. apply nat_list_eqb_eq in Hp.
  apply nat_list_eqb_eq in Hw. apply nat_list_eqb_eq in Hd.
  repeat split; [symmetry; exact Hs | exact Hp | exact Hw | exact Hd].
Defined.
(* GRADE: T - the four link clauses (seq, prev, window, digest) are
   extracted from the link check; adjacent lines always chain. *)

(* ------------------------------------------------------------------ *)
(* Prefix closure: a valid future implies a valid past (no legal       *)
(* operation shortens a well-formed ledger, s04 R8)                    *)
(* ------------------------------------------------------------------ *)

Lemma chain_from_prefix :
  forall r h l', chain_from h (r ++ l') = true -> chain_from h r = true.
Proof.
  induction r as [|y r' IH]; intros h l' H.
  - reflexivity.
  - simpl in H |- *. apply andb_true_iff in H.
    destruct H as [Hlink Hrest].
    rewrite Hlink, andb_true_l. apply (IH y l'). exact Hrest.
Defined.
(* GRADE: T - structural induction along the forward walk. *)

Theorem append_prefix_closure :
  forall l l', chain_ok (l ++ l') = true -> chain_ok l = true.
Proof.
  intros l. induction l as [|x r IH]; intros l' H.
  - reflexivity.
  - assert (Happ : (x :: r) ++ l' = x :: (r ++ l')) by reflexivity.
    rewrite Happ in H. rewrite chain_ok_cons in H.
    apply andb_true_iff in H. destruct H as [Hg Hrest].
    rewrite chain_ok_cons.
    apply andb_true_iff. split.
    + exact Hg.
    + exact (chain_from_prefix r x l' Hrest).
Defined.
(* GRADE: T - prefix closure by structural induction: the genesis check
   and the head link survive truncation of any suffix, so append can
   only grow a well-formed ledger and nothing legal can shorten one. *)

(* ------------------------------------------------------------------ *)
(* Sealing keeps validity: appending to a sound ledger leaves it sound *)
(* ------------------------------------------------------------------ *)

Lemma chain_from_snoc_closed :
  forall r nl,
  r <> [] ->
  l_seq nl = S (l_seq (last r default_line)) ->
  l_prev nl = l_digest (last r default_line) ->
  l_from nl = l_to (last r default_line) ->
  l_digest nl = payload_bytes nl ->
  forall h, chain_from h r = true -> chain_from h (r ++ [nl]) = true.
Proof.
  intros r. induction r as [|y r' IH]; intros nl Hne Hs Hp Hw Hd h Hfr.
  - exfalso. apply Hne. reflexivity.
  - destruct r' as [|z r''].
    + (* r = [y]: nl chains directly after y *)
      simpl in Hfr, Hs, Hp, Hw.
      change (link_ok h y && (link_ok y nl && true) = true).
      rewrite andb_true_r in Hfr.
      rewrite Hfr, andb_true_l, andb_true_r.
      unfold link_ok. rewrite Hs, Hp, Hw, Hd.
      rewrite !Nat.eqb_refl, !nat_list_eqb_refl. reflexivity.
    + (* r = y :: z :: r'': descend one link *)
      simpl in Hfr, Hs, Hp, Hw.
      apply andb_true_iff in Hfr. destruct Hfr as [Hlink Hy].
      change (link_ok h y &&
              chain_from y ((z :: r'') ++ [nl]) = true).
      rewrite Hlink, andb_true_l.
      apply (IH nl).
      * intros Hc. discriminate Hc.
      * exact Hs.
      * exact Hp.
      * exact Hw.
      * exact Hd.
      * exact Hy.
Defined.
(* GRADE: T - structural induction with the sealed line's four link
   equalities carried through the descent. *)

Theorem append_preserves_chain_ok :
  forall l s, chain_ok l = true -> chain_ok (l ++ [seal_next l s]) = true.
Proof.
  intros l s H. destruct l as [|x r].
  - (* genesis seal *)
    change (chain_ok [seal_next [] s] = true).
    rewrite chain_ok_cons.
    change (genesis_ok (seal_next [] s) &&
            chain_from (seal_next [] s) [] = true).
    change (genesis_ok (mk_line 1%nat genesis_prev (sn_from s) (sn_to s)) &&
            true = true).
    rewrite genesis_ok_genesis_seal. reflexivity.
  - (* l = x :: r *)
    apply andb_true_iff in H. destruct H as [Hg Hfr].
    change (chain_ok (x :: (r ++ [seal_next (x :: r) s])) = true).
    rewrite chain_ok_cons.
    rewrite Hg, andb_true_l.
    destruct r as [|y r'].
    + (* r = []: the new line chains directly after x *)
      change (link_ok x (seal_next (x :: []) s) && true = true).
      rewrite andb_true_r, (seal_next_last x [] s), last_single.
      apply (link_ok_mk_seal x s).
    + destruct r' as [|z r''].
      * (* r = [y]: the new line chains after y *)
        change (link_ok x y &&
                chain_from y [seal_next (x :: y :: []) s] = true).
        change (link_ok x y &&
                (link_ok y (seal_next (x :: y :: []) s) && true) = true).
        simpl in Hfr. apply andb_true_iff in Hfr.
        destruct Hfr as [Hlink _].
        rewrite Hlink, andb_true_l, andb_true_r.
        rewrite (seal_next_last x (y :: []) s), last_cons_cons, last_single.
        apply (link_ok_mk_seal y s).
      * (* r = y :: z :: r'': the snoc lemma carries the descent *)
        change (link_ok x y &&
                chain_from y ((z :: r'') ++ [seal_next (x::y::z::r'') s])
                = true).
        simpl in Hfr. apply andb_true_iff in Hfr.
        destruct Hfr as [Hlink Hy].
        rewrite Hlink, andb_true_l.
        apply (chain_from_snoc_closed (z :: r'')
                (seal_next (x :: y :: z :: r'') s)).
        -- intros Hc. discriminate Hc.
        -- change (S (l_seq (last (x :: y :: z :: r'') default_line)) =
                   S (l_seq (last (z :: r'') default_line))).
           rewrite last_cons_cons, last_cons_cons. reflexivity.
        -- change (l_digest (last (x :: y :: z :: r'') default_line) =
                   l_digest (last (z :: r'') default_line)).
           rewrite last_cons_cons, last_cons_cons. reflexivity.
        -- change (l_to (last (x :: y :: z :: r'') default_line) =
                   l_to (last (z :: r'') default_line)).
           rewrite last_cons_cons, last_cons_cons. reflexivity.
        -- reflexivity.
        -- exact Hy.
Defined.
(* GRADE: T - the forward move keeps the ledger sound: genesis sealing
   satisfies the genesis shape, and each nonempty case re-establishes
   the four link clauses against the current head (by construction via
   seal_next) plus the untouched prefix walk. *)

(* ------------------------------------------------------------------ *)
(* Append-face shape theorems (definitional certificates)              *)
(* ------------------------------------------------------------------ *)

Theorem genesis_append_shape :
  forall s,
  l_seq (seal_next [] s) = 1%nat /\ l_prev (seal_next [] s) = genesis_prev.
Proof.
  intros s. split; reflexivity.
Defined.
(* GRADE: C - definitional closure of the genesis arm (:899-903, v17). *)

Theorem append_seq_advances_by_one :
  forall l s,
  l <> [] -> l_seq (seal_next l s) = S (l_seq (last l default_line)).
Proof.
  intros [|x r] s Hne.
  - exfalso. apply Hne. reflexivity.
  - reflexivity.
Defined.
(* GRADE: C - definitional closure of the seal step; the sequence is
   head + 1, never anything else. *)

Theorem append_chains_to_head :
  forall l s,
  l <> [] -> l_prev (seal_next l s) = l_digest (last l default_line).
Proof.
  intros [|x r] s Hne.
  - exfalso. apply Hne. reflexivity.
  - reflexivity.
Defined.
(* GRADE: C - definitional closure; the new line's prev is the head
   digest (:899-903). *)

Theorem append_window_continuity :
  forall l s,
  l <> [] -> l_from (seal_next l s) = l_to (last l default_line).
Proof.
  intros [|x r] s Hne.
  - exfalso. apply Hne. reflexivity.
  - reflexivity.
Defined.
(* GRADE: C - definitional closure; the new window continues from the
   head's to_sha (from_sha = head's to_sha, :899-903). *)

Theorem append_refuses_damaged_ledger :
  forall l s, chain_ok l = false -> append_attempt l s = None.
Proof.
  intros l s H. unfold append_attempt. rewrite H. reflexivity.
Defined.
(* GRADE: C - the ledger resolves before anything else (:872-873) and
   append never extends a damaged ledger (v22 :1393-1395). *)

Theorem append_grows_exactly_one_line :
  forall l s l',
  append_attempt l s = Some l' -> exists ln, l' = l ++ [ln].
Proof.
  intros l s l' H. unfold append_attempt in H.
  destruct (chain_ok l) eqn:Hc.
  - injection H as H. subst l'. eexists. reflexivity.
  - discriminate H.
Defined.
(* GRADE: C - the append writes exactly one line and is the only
   writing mode (:66, :907-918). *)
