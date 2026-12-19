(* ==================================================================
   P1a route arbitrate leaf: T5 priority-row arbitration and T6
   envelope independence (seat leaf-arbitrate-envelope, 2026-12-15;
   branch feat/coq-p1a-route).

   Purpose.        The two arbitrate-face theorem leaves of the P1a
                   route family, over routed rows built by the frozen
                   verdict x grade x confidence decision table.  T5:
                   the governing row returned by the arbitration is
                   maximal under the scrutiny order (its route dominates
                   every remaining row) and ties resolve to the
                   earliest input row (any row strictly before the
                   governing row has strictly smaller rank).  T6: the
                   ref envelope never enters the decision path - any
                   two envelope values give the same route, in the
                   single form and in the batch arbitration alike
                   (governing index and governing route are invariant).
                   Also carried: the fold-direction trap control (a
                   later-wins-ties shape is detectably different on an
                   equal-route tie) and the 27-cell differential anchor
                   pinning the frozen table column.
   Dependencies.   Rocq 9.3 standard library only: List (with
                   ListNotations), PeanoNat, Lia.  Requires the D0
                   prelude route_prelude (enums, scrutiny order,
                   27-cell grid aids).
   Benchmark.      rocqwash tools/prm_route.py read first-hand on
                   2026-12-15: route_of :313-328, arbitrate_routes
                   :523-541 (strict greater-than keeps the earliest
                   row on equal severity, empty batch to None),
                   REF_FIELDS :266 with the decision path never
                   reading the envelope :259-265, GRID27 :275-303,
                   selftest groups S1 :843-867 and AR1-AR6
                   :1168-1252.
   Constructivity. Born-clean path A: every named construction
                   Set-carried; theorems are proof bridges over Set
                   data (bool equality and nat comparisons only);
                   zero Axiom, zero Admitted, zero Abort, zero Unset
                   Checking; every theorem audited by Print
                   Assumptions in the file tail (expected Closed).
   Build.          Rocq 9.3 only, explicit binary under
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/
                   opam-root/default/bin/coqc.exe; the bare PATH
                   name is banned (retired generation).
   ================================================================== *)

From Stdlib Require Import Ascii String.
From Stdlib Require Import List PeanoNat Lia.
Import ListNotations.
Open Scope string_scope.
Require Import route_prelude.

(* ------------------------------------------------------------------
   1. Row faces.  The envelope is the four caller-carried referent
   fields (REF_FIELDS :266); absent fields are None and the empty
   envelope models the ref-absent contract.  A row is a judged triple
   plus its envelope; a routed payload pairs the row with the route
   computed by the frozen table.  The decision function reads only the
   triple - the envelope is stamped alongside, never consulted
   (:259-265 "the decision path (route_of) never reads them").
   ------------------------------------------------------------------ *)

Record envelope : Set := mk_env {
  env_chain_id : option string;
  env_step_no : option string;
  env_pack_md5 : option string;
  env_pack_ref : option string
}.

Definition empty_env : envelope := mk_env None None None None.

Record row : Set := mk_row {
  row_verdict : verdict;
  row_grade : grade;
  row_confidence : confidence;
  row_ref : envelope
}.

Record routed : Set := mk_routed {
  routed_row : row;
  routed_route : route
}.

(* The frozen decision table (route_of :313-328).  Prefixed arb_ to
   stay disjoint from the sibling route leaves. *)

Definition arb_route_of (v : verdict) (g : grade) (c : confidence) : route :=
  match v with
  | MISMATCH => Escalate
  | INSUFFICIENT => Full_audit
  | MATCH =>
      match g with
      | G3 => Full_audit
      | G2 => Spot_check
      | G1 => if confidence_eqb c HIGH then Release else Spot_check
      end
  end.

Definition route_row (r : row) : routed :=
  mk_routed r (arb_route_of (row_verdict r) (row_grade r) (row_confidence r)).

(* Default payload for nth indexing; only read at in-range indices,
   so its content never reaches a theorem conclusion. *)

Definition arb_dflt : routed :=
  mk_routed (mk_row MATCH G1 HIGH empty_env) Release.

(* ------------------------------------------------------------------
   2. Arbitration face.  arb_combine is the selection step of the
   arbitrate_routes loop :537-541: the accumulated winner is replaced
   only when the new row has strictly greater scrutiny rank, so equal
   severity keeps the earliest row.  arbitrate folds it over the
   batch with the 0-based row index threaded through (governing_row
   is the 0-based index :64-68).  arbitrate_aux and arbitrate_from
   are the index-carrying and payload-only characterizations the
   proofs run on; arbitrate_from always answers Some on a nonempty
   batch and None on the empty batch :537-541.
   ------------------------------------------------------------------ *)

Definition arb_combine
  (base cur : option (nat * routed)) : option (nat * routed) :=
  match base, cur with
  | None, _ => cur
  | _, None => base
  | Some (j, w), Some (j2, w2) =>
      if Nat.ltb (scrutiny_rank (routed_route w))
                 (scrutiny_rank (routed_route w2))
      then Some (j2, w2)
      else Some (j, w)
  end.

Definition arb_fold (acc : nat * option (nat * routed)) (p : routed)
  : nat * option (nat * routed) :=
  (S (fst acc), arb_combine (snd acc) (Some (fst acc, p))).

Definition arbitrate (l : list routed) : option (nat * routed) :=
  snd (fold_left arb_fold l (0, None)).

Fixpoint arbitrate_aux (i : nat) (l : list routed)
  : nat * option (nat * routed) :=
  match l with
  | [] => (i, None)
  | p :: ps =>
      let '(i2, acc) := arbitrate_aux (S i) ps in
      (i2, arb_combine (Some (i, p)) acc)
  end.

Fixpoint arbitrate_from (i : nat) (l : list routed) : option (nat * routed) :=
  match l with
  | [] => None
  | p :: ps =>
      match arbitrate_from (S i) ps with
      | None => Some (i, p)
      | Some (j, w) =>
          if Nat.ltb (scrutiny_rank (routed_route p))
                     (scrutiny_rank (routed_route w))
          then Some (j, w)
          else Some (i, p)
      end
  end.

(* ------------------------------------------------------------------
   3. Characterization: the fold and the fixpoint agree, and the
   winner of the fixpoint satisfies the arbitration laws.  These
   carry the whole proof load of sections 4 and 5.
   ------------------------------------------------------------------ *)

(* arb_combine picks the rank-maximal payload with the earliest index
   on ties, so it is associative (compute-closed over the 4 routes). *)

Lemma arb_combine_assoc :
  forall a b c : option (nat * routed),
    arb_combine (arb_combine a b) c = arb_combine a (arb_combine b c).
Proof.
  intros a b c.
  destruct a as [[j [r1 rr1]]|]; destruct b as [[j2 [r2 rr2]]|];
  destruct c as [[j3 [r3 rr3]]|];
  try destruct rr1; try destruct rr2; try destruct rr3;
  reflexivity.
Qed.

Lemma arbitrate_aux_index :
  forall (l : list routed) (i : nat),
    fst (arbitrate_aux i l) = i + length l.
Proof.
  induction l as [| p ps IHl]; intros i.
  - cbn. lia.
  - cbn [arbitrate_aux].
    pose proof (IHl (S i)) as Hlen.
    destruct (arbitrate_aux (S i) ps) as [i2 acc] eqn:Eaux.
    cbn in Hlen. cbn. rewrite Hlen. lia.
Qed.

Lemma arb_fold_general :
  forall (l : list routed) (i : nat) (b : option (nat * routed)),
    fold_left arb_fold l (i, b)
    = (i + length l, arb_combine b (snd (arbitrate_aux i l))).
Proof.
  induction l as [| p ps IHl]; intros i b.
  - cbn [fold_left length]. rewrite Nat.add_0_r.
    destruct b as [[j w]|]; cbn [arbitrate_aux snd arb_combine]; reflexivity.
  - cbn [fold_left]. unfold arb_fold. cbn [fst snd].
    cbn [length]. cbn [arbitrate_aux].
    destruct (arbitrate_aux (S i) ps) as [i2 acc] eqn:Eaux.
    cbn [snd].
    rewrite (IHl (S i)).
    rewrite Eaux. cbn [snd].
    rewrite arb_combine_assoc.
    assert (Hlen2 : S i + length ps = i + S (length ps)) by lia.
    rewrite Hlen2. reflexivity.
Qed.

Lemma arb_fold_none :
  forall (l : list routed) (i : nat),
    fold_left arb_fold l (i, None) = arbitrate_aux i l.
Proof.
  intros l i. rewrite arb_fold_general. cbn [arb_combine].
  rewrite <- (arbitrate_aux_index l i). symmetry.
  apply surjective_pairing.
Qed.

Lemma arbitrate_aux_snd :
  forall (l : list routed) (i : nat),
    snd (arbitrate_aux i l) = arbitrate_from i l.
Proof.
  induction l as [| p ps IHl]; intros i.
  - reflexivity.
  - cbn [arbitrate_aux].
    destruct (arbitrate_aux (S i) ps) as [i2 acc] eqn:Eaux.
    cbn [snd]. cbn [arbitrate_from].
    rewrite <- (IHl (S i)). rewrite Eaux. cbn [snd].
    destruct acc as [[j w]|].
    + cbn [arb_combine]. reflexivity.
    + reflexivity.
Qed.

Lemma arbitrate_from_none_eq :
  forall (l : list routed) (i : nat),
    arbitrate_from i l = None -> l = [].
Proof.
  intros [| p ps] i H; [reflexivity |].
  cbn [arbitrate_from] in H.
  destruct (arbitrate_from (S i) ps) as [[j w]|] eqn:E.
  - cbn [arbitrate_from] in H.
    destruct (Nat.ltb (scrutiny_rank (routed_route p))
                      (scrutiny_rank (routed_route w))).
    + discriminate H.
    + discriminate H.
  - cbn [arbitrate_from] in H. discriminate H.
Qed.

(* The master law.  The winner of a nonempty batch: exists, in range,
   a member, held at its own index, rank-maximal (nothing surviving
   beats it under scrutiny_le), and strictly before it every row has
   strictly smaller rank (the tie-earliest face of :528-529). *)

Lemma arbitrate_from_winner :
  forall (l : list routed) (i j : nat) (w : routed),
    arbitrate_from i l = Some (j, w) ->
    i <= j /\ j < i + length l /\ In w l
    /\ nth (j - i) l arb_dflt = w
    /\ (forall k, i <= k -> k < i + length l ->
          scrutiny_le (routed_route (nth (k - i) l arb_dflt))
                      (routed_route w) = true)
    /\ (forall k, i <= k -> k < j ->
          Nat.ltb (scrutiny_rank (routed_route (nth (k - i) l arb_dflt)))
                  (scrutiny_rank (routed_route w)) = true).
Proof.
  induction l as [| p ps IHl]; intros i j w H.
  - simpl in H. discriminate H.
  - cbn [arbitrate_from] in H.
    destruct (arbitrate_from (S i) ps) as [[j' w']|] eqn:E.
    + cbn [arbitrate_from] in H.
      destruct (Nat.ltb (scrutiny_rank (routed_route p))
                        (scrutiny_rank (routed_route w'))) eqn:Hc; cbn in H.
      * injection H as Hj Hw. subst j w.
        pose proof (IHl (S i) j' w' E) as [Hij [Hj [Hin [Hnth [Hmax Htie]]]]].
        repeat split.
        -- lia.
        -- cbn [length]. lia.
        -- apply in_cons. exact Hin.
        -- replace (j' - i) with (S (j' - S i)) by lia.
           cbn [nth]. exact Hnth.
        -- intros k Hk1 Hk2. cbn [length] in Hk2.
           destruct (Nat.eq_dec k i).
           ++ subst k. rewrite Nat.sub_diag. cbn [nth].
              unfold scrutiny_le. apply Nat.leb_le.
              apply Nat.lt_le_incl. apply Nat.ltb_lt. exact Hc.
           ++ assert (Hk3 : S i <= k) by lia.
              replace (k - i) with (S (k - S i)) by lia.
              cbn [nth]. apply Hmax; [exact Hk3 | lia].
        -- intros k Hk1 Hk2.
           destruct (Nat.eq_dec k i).
           ++ subst k. rewrite Nat.sub_diag. cbn [nth]. exact Hc.
           ++ assert (Hk3 : S i <= k) by lia.
              replace (k - i) with (S (k - S i)) by lia.
              cbn [nth]. apply Htie; [exact Hk3 | lia].
      * injection H as Hj Hw. subst j w.
        pose proof (IHl (S i) j' w' E) as [Hij [Hj [Hin [Hnth [Hmax Htie]]]]].
        repeat split.
        -- apply Nat.le_refl.
        -- cbn [length]. lia.
        -- left. reflexivity.
        -- rewrite Nat.sub_diag. reflexivity.
        -- intros k Hk1 Hk2. cbn [length] in Hk2.
           destruct (Nat.eq_dec k i).
           ++ subst k. rewrite Nat.sub_diag. cbn [nth].
              unfold scrutiny_le. apply Nat.leb_le. apply Nat.le_refl.
           ++ assert (Hk3 : S i <= k) by lia.
              replace (k - i) with (S (k - S i)) by lia.
              cbn [nth]. unfold scrutiny_le. apply Nat.leb_le.
              apply Nat.le_trans with (m := scrutiny_rank (routed_route w')).
              ** apply Nat.leb_le.
                 unfold scrutiny_le in Hmax.
                 apply Hmax; [exact Hk3 | lia].
              ** apply Nat.ltb_ge. exact Hc.
        -- intros k Hk1 Hk2. exfalso. lia.
    + cbn [arbitrate_from] in H. injection H as Hj Hw. subst j w.
      pose proof (arbitrate_from_none_eq ps (S i) E) as Hps. subst ps.
      repeat split.
      -- apply Nat.le_refl.
      -- cbn [length]. lia.
      -- left. reflexivity.
      -- rewrite Nat.sub_diag. reflexivity.
      -- intros k Hk1 Hk2. cbn [length] in Hk2.
         assert (Hki : k = i) by lia. subst k.
         rewrite Nat.sub_diag. cbn [nth].
         unfold scrutiny_le. apply Nat.leb_le. apply Nat.le_refl.
      -- intros k Hk1 Hk2. exfalso. lia.
Qed.

Theorem arbitrate_eq_from :
  forall l : list routed, arbitrate l = arbitrate_from 0 l.
Proof.
  intros l. unfold arbitrate. rewrite arb_fold_none.
  apply arbitrate_aux_snd.
Qed.

(* ------------------------------------------------------------------
   4. T5: the governing-row arbitration laws, on the fold face
   (arbitrate = arbitrate_routes :523-541).
   ------------------------------------------------------------------ *)

(* The empty batch arbitrates to nothing (:541, AR1b/AR6). *)

Theorem arbitrate_none : arbitrate [] = None.
Proof. reflexivity. Qed.

(* The governing payload is a member of the batch and sits verbatim
   at its reported index (payload identity, AR1 :1169-1177). *)

Theorem arbitrate_winner_member :
  forall (l : list routed) (j : nat) (w : routed),
    arbitrate l = Some (j, w) -> In w l.
Proof.
  intros l j w H. rewrite arbitrate_eq_from in H.
  destruct (arbitrate_from_winner l 0 j w H) as [_ [_ [Hin _]]].
  exact Hin.
Qed.

Theorem arbitrate_winner_at_index :
  forall (l : list routed) (j : nat) (w : routed),
    arbitrate l = Some (j, w) -> nth j l arb_dflt = w.
Proof.
  intros l j w H. rewrite arbitrate_eq_from in H.
  destruct (arbitrate_from_winner l 0 j w H) as [_ [_ [_ [Hnth _]]]].
  rewrite Nat.sub_0_r in Hnth. exact Hnth.
Qed.

(* T5 law one: the governing route dominates every remaining row
   under the scrutiny order (scrutiny-first :527-529). *)

Theorem arbitrate_governing_maximal :
  forall (l : list routed) (j : nat) (w : routed),
    arbitrate l = Some (j, w) ->
    forall k, k < length l ->
      scrutiny_le (routed_route (nth k l arb_dflt))
                  (routed_route w) = true.
Proof.
  intros l j w H k Hk. rewrite arbitrate_eq_from in H.
  destruct (arbitrate_from_winner l 0 j w H) as [_ [_ [_ [_ [Hmax _]]]]].
  specialize (Hmax k (Nat.le_0_l k) Hk).
  rewrite Nat.sub_0_r in Hmax. exact Hmax.
Qed.

(* T5 law two: ties take the earliest row - every row strictly before
   the governing row has strictly smaller rank, so an equal-severity
   row can never precede the winner (:528-529, AR4 :1219-1224). *)

Theorem arbitrate_tie_earliest :
  forall (l : list routed) (j : nat) (w : routed),
    arbitrate l = Some (j, w) ->
    forall k, k < j ->
      Nat.ltb (scrutiny_rank (routed_route (nth k l arb_dflt)))
              (scrutiny_rank (routed_route w)) = true.
Proof.
  intros l j w H k Hk. rewrite arbitrate_eq_from in H.
  destruct (arbitrate_from_winner l 0 j w H) as [_ [_ [_ [_ [_ Htie]]]]].
  specialize (Htie k (Nat.le_0_l k) Hk).
  rewrite Nat.sub_0_r in Htie. exact Htie.
Qed.

(* ------------------------------------------------------------------
   5. T6: envelope independence (:259-265 "the decision path
   (route_of) never reads them"; S1 route invariance :857-861).
   ------------------------------------------------------------------ *)

Definition reenvelope (e : envelope) (r : row) : row :=
  mk_row (row_verdict r) (row_grade r) (row_confidence r) e.

Definition restamp (e : envelope) (p : routed) : routed :=
  mk_routed (reenvelope e (routed_row p)) (routed_route p).

Definition restamped (e : envelope) (l : list routed) : list routed :=
  map (restamp e) l.

(* T6 single form: the route is equal for any two envelope values -
   the ref parameter carries arbitrary two values, the route does not
   move (definitional: the decision reads the triple only). *)

Theorem route_ref_irrelevant :
  forall (v : verdict) (g : grade) (c : confidence)
         (e1 e2 : envelope),
    routed_route (route_row (mk_row v g c e1))
    = routed_route (route_row (mk_row v g c e2)).
Proof. intros v g c e1 e2. reflexivity. Qed.

Lemma restamp_route :
  forall (e : envelope) (p : routed),
    routed_route (restamp e p) = routed_route p.
Proof. intros e [r rr]. reflexivity. Qed.

Lemma restamped_route_map :
  forall (e : envelope) (l : list routed),
    map routed_route (restamped e l) = map routed_route l.
Proof.
  intros e l. unfold restamped. rewrite map_map.
  apply map_ext. intros p. apply restamp_route.
Qed.

(* The decision-relevant projection of a winner: its index and its
   route (governing_row and the route it carries; the payload's
   envelope field is the caller stamp, not the decision). *)

Definition governing_pair (o : option (nat * routed)) : option (nat * route) :=
  match o with
  | None => None
  | Some (j, w) => Some (j, routed_route w)
  end.

(* Equal route columns give equal governing pairs. *)

Lemma arbitrate_governing_ext :
  forall (l1 l2 : list routed) (i : nat),
    map routed_route l1 = map routed_route l2 ->
    governing_pair (arbitrate_from i l1) = governing_pair (arbitrate_from i l2).
Proof.
  induction l1 as [| p ps IHl]; intros l2 i H.
  - destruct l2; [reflexivity | cbn [map] in H; discriminate H].
  - destruct l2 as [| p2 ps2]; [cbn [map] in H; discriminate H |].
    cbn [map] in H. injection H as Hr Ht.
    cbn [arbitrate_from].
    pose proof (IHl ps2 (S i) Ht) as IH2.
    destruct (arbitrate_from (S i) ps) as [[j w]|] eqn:E1.
    * destruct (arbitrate_from (S i) ps2) as [[j2 w2]|] eqn:E2.
      -- cbn [governing_pair] in IH2. injection IH2 as Hj Hw.
         rewrite Hw. rewrite Hr.
         destruct (Nat.ltb (scrutiny_rank (routed_route p2))
                           (scrutiny_rank (routed_route w2))).
         ++ cbn [governing_pair]. rewrite Hj. rewrite Hw. reflexivity.
         ++ cbn [governing_pair]. rewrite Hr. reflexivity.
      -- cbn [governing_pair] in IH2. discriminate IH2.
    * destruct (arbitrate_from (S i) ps2) as [[j2 w2]|] eqn:E2.
      -- cbn [governing_pair] in IH2. discriminate IH2.
      -- cbn [governing_pair]. rewrite Hr. reflexivity.
Qed.

(* T6 batch form: restamping the whole batch with any two envelope
   values leaves the governing pair (index and route) unchanged - the
   ref block does not move the route adjudication. *)

Theorem arbitrate_envelope_irrelevant :
  forall (e1 e2 : envelope) (l : list routed),
    governing_pair (arbitrate (restamped e1 l))
    = governing_pair (arbitrate (restamped e2 l)).
Proof.
  intros e1 e2 l.
  rewrite !arbitrate_eq_from.
  apply (arbitrate_governing_ext (restamped e1 l) (restamped e2 l) 0).
  rewrite restamped_route_map. rewrite restamped_route_map. reflexivity.
Qed.

(* ------------------------------------------------------------------
   6. Negative control: the fold-direction trap.  A combine that
   replaces the winner whenever the new row is not strictly smaller
   (non-strict >=, i.e. later rows win ties) is the known trap shape;
   on an equal-route tie it reports the later row where the pinned
   arbitration reports the earliest one.  Machine-checked witness:
   both rows route Escalate (MISMATCH) while carrying different
   triples and different envelopes, so the control also witnesses
   that the pinned shape reads the route face only.
   ------------------------------------------------------------------ *)

Definition arb_combine_wrong
  (base cur : option (nat * routed)) : option (nat * routed) :=
  match base, cur with
  | None, _ => cur
  | _, None => base
  | Some (j, w), Some (j2, w2) =>
      if Nat.leb (scrutiny_rank (routed_route w))
                 (scrutiny_rank (routed_route w2))
      then Some (j2, w2)
      else Some (j, w)
  end.

Definition arb_fold_wrong (acc : nat * option (nat * routed)) (p : routed)
  : nat * option (nat * routed) :=
  (S (fst acc), arb_combine_wrong (snd acc) (Some (fst acc, p))).

Definition arbitrate_wrongfold (l : list routed) : option (nat * routed) :=
  snd (fold_left arb_fold_wrong l (0, None)).

Definition arb_row_esc_a : routed :=
  route_row (mk_row MISMATCH G1 HIGH empty_env).

Definition arb_row_esc_b : routed :=
  route_row (mk_row MISMATCH G3 LOW
               (mk_env (Some "chain-x") (Some "1")
                       (Some "md5-y") (Some "packs/z.pack.json"))).

Theorem arbitrate_fold_trap_control :
  arbitrate [arb_row_esc_a; arb_row_esc_b] = Some (0, arb_row_esc_a)
  /\ arbitrate_wrongfold [arb_row_esc_a; arb_row_esc_b] = Some (1, arb_row_esc_b).
Proof. split; reflexivity. Qed.

(* ------------------------------------------------------------------
   7. Differential anchors.  The 27-cell column computed from the
   frozen table over the prelude grid (cross order: MATCH, then
   MISMATCH, then INSUFFICIENT; within each verdict the grade x
   confidence order), pinned literal for the Python differential
   (prm_route --selftest GRID27 group plus the direct route_of
   enumeration over VERDICTS x GRADES x CONFIDENCES, same order);
   the AR-group governing vectors; the S1 route-invariance vector;
   and the batch restamp witness.
   ------------------------------------------------------------------ *)

Definition arb_grid_routes : list route :=
  map (fun z : cell => arb_route_of (fst z) (fst (snd z)) (snd (snd z)))
      grid27.

Theorem arb_anchor_grid27 :
  arb_grid_routes =
  [Release; Spot_check; Spot_check; Spot_check; Spot_check; Spot_check;
   Full_audit; Full_audit; Full_audit;
   Escalate; Escalate; Escalate; Escalate; Escalate; Escalate;
   Escalate; Escalate; Escalate;
   Full_audit; Full_audit; Full_audit; Full_audit; Full_audit;
   Full_audit; Full_audit; Full_audit; Full_audit].
Proof. reflexivity. Qed.

Definition arb_batch_ar : list routed :=
  [ route_row (mk_row MATCH G1 HIGH empty_env);
    route_row (mk_row INSUFFICIENT G3 MED empty_env);
    route_row (mk_row MISMATCH G2 LOW empty_env) ].

(* AR1: the governing row of the mixed batch is row 2, escalate. *)

Theorem arb_anchor_governing :
  arbitrate arb_batch_ar
  = Some (2, route_row (mk_row MISMATCH G2 LOW empty_env)).
Proof. reflexivity. Qed.

Theorem arb_anchor_empty : arbitrate [] = None.
Proof. reflexivity. Qed.

(* S1: the stamped envelope and the bare call both route Escalate. *)

Theorem arb_anchor_env_route :
  routed_route (route_row (mk_row MISMATCH G1 HIGH
                (mk_env (Some "cw-16") (Some "7")
                        (Some "3f8a1a66222497959dbe5f2075c3c341")
                        (Some "packs/step7.pack.json")))) = Escalate
  /\ routed_route (route_row (mk_row MISMATCH G1 HIGH empty_env)) = Escalate.
Proof. split; reflexivity. Qed.

(* Batch restamp witness: any two envelopes give the same governing
   pair, and that pair is row 2 at Escalate. *)

Theorem arb_anchor_env_governing :
  governing_pair (arbitrate (restamped
                    (mk_env (Some "x") None None None) arb_batch_ar))
  = governing_pair (arbitrate (restamped empty_env arb_batch_ar))
  /\ governing_pair (arbitrate (restamped empty_env arb_batch_ar))
     = Some (2, Escalate).
Proof. split; reflexivity. Qed.

(* ------------------------------------------------------------------
   8. Constructivity audit: Print Assumptions for every theorem in
   this file.  Each must report "Closed under the global context";
   any axiom hit is a red-line failure and stops the leg.
   ------------------------------------------------------------------ *)

Print Assumptions arb_combine_assoc.
Print Assumptions arbitrate_aux_index.
Print Assumptions arb_fold_general.
Print Assumptions arb_fold_none.
Print Assumptions arbitrate_aux_snd.
Print Assumptions arbitrate_from_none_eq.
Print Assumptions arbitrate_from_winner.
Print Assumptions arbitrate_eq_from.
Print Assumptions arbitrate_none.
Print Assumptions arbitrate_winner_member.
Print Assumptions arbitrate_winner_at_index.
Print Assumptions arbitrate_governing_maximal.
Print Assumptions arbitrate_tie_earliest.
Print Assumptions restamp_route.
Print Assumptions restamped_route_map.
Print Assumptions arbitrate_governing_ext.
Print Assumptions route_ref_irrelevant.
Print Assumptions arbitrate_envelope_irrelevant.
Print Assumptions arbitrate_fold_trap_control.
Print Assumptions arb_anchor_grid27.
Print Assumptions arb_anchor_governing.
Print Assumptions arb_anchor_empty.
Print Assumptions arb_anchor_env_route.
Print Assumptions arb_anchor_env_governing.
