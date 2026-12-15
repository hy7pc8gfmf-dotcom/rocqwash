(* ==================================================================
   BP-06 pack-derive leaf: the prm_pack claimed_facets derivation law
   and the strict-key posterior, as one self-contained Set-carried
   Rocq leaf (seat BP-06-pack-derive, wave coq-keep7-20261215; write
   domain verified/route_score/, single writer, file disjoint from
   the sibling route_score leaves landed by the other seats).

   Purpose.        Mirror two faces of tools/prm_pack.py: (a) the
                   claimed_facets derivation law _derive_claims
                   (:219-227) -- all-null implies no-advance, any
                   positive facet implies advance, plus the full
                   bidirectional characterization, the strictness
                   guard-rail and the four-field purity law; (b) the
                   strict-key posterior _validate_spec_top
                   (:234-268) -- the soundness/completeness pair
                   validate_spec_top spec = [] iff wellformed spec
                   = true.

   Interface.      route_score_pack_derive.v, single file, no local
                   Requires; seven main theorems (T_D1..T_D6, T_K1),
                   auxiliary list lemmas, frozen differential vector
                   Examples; consumed by the wave differential bridge.

   Dependencies.   Rocq 9.3 stdlib only (QArith, List, String).
                   Explicit binary
                   D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/coqc.exe
                   (coqchk same root); the bare PATH coqc is banned.

   Evidence.       Source read first-hand at HEAD 5d7ab3749b93
                   (worktree zero-diff on tools/prm_pack.py,
                   2026-12-15); source of record: wave s05 volume
                   T-B1/T-B4 (coq-deep-mining-20261215).

   Exit-codes.     Data/proof artifact; coqc rc 0 = green, any
                   compile red fails loud (no downgrade).
   ================================================================== *)

(* ------------------------------------------------------------------
   Design notes (outside the five-field budget, house convention).

   Source anchors (first-hand read 2026-12-15, this seat, HEAD
   5d7ab3749b93e49ae38acbf83049565bdae2711c, worktree zero-diff):
     prm_pack.py:131       FACET_FIELDS, the four-field tuple
     prm_pack.py:132-141   SPEC_TOP_KEYS, the eight-key whitelist
     prm_pack.py:142       REQUIRED_SPEC_TOP_KEYS, three-key tuple
     prm_pack.py:219-227   _derive_claims: deltas.get(k) defaults to
                           None; positive = v is True or numeric
                           v > 0; advance-claimed iff positive
     prm_pack.py:230-231   _is_empty: None, or has __len__ and
                           len == 0 (scalars are never empty, C01)
     prm_pack.py:234-268   _validate_spec_top: objectness first,
                           then ONE unknown-key red (sorted join),
                           then ONE misplaced red, then required-key
                           gaps with the elif-key-in-post continue
                           branch (:264-265)
     prm_pack.py:69-72     scope anchor note (R-PRM-1.2 law four)

   Boundary notes (model face, declared honestly):
     - JSON objects are association lists.  Python dict keys are
       unique (duplicate JSON keys collapse last-wins at parse
       time, defect register C13); the model takes the parsed
       dict, so duplicate-key inputs are outside the model domain.
     - JNum carries Q: finite constructive rationals.  The Python
       float('inf') / float('nan') literal class (defect C04) is
       closed by type construction and is outside the model domain
       (F-1-style reading pin: the model is the finite-Q face).
     - The unknown-key red is ONE red whose payload lists the
       unknown keys; the model emits first-occurrence order while
       the Python face emits sorted order.  Only order-insensitive
       properties are claimed (payload emptiness), never order.
     - Exact red message texts are out of the claimed face; Red
       constructors carry the discriminating payload (unknown list,
       key names, objectness type name; int/float collapse to
       "number").
     - The non-object post_deltas silent-zero degradation (C03) and
       the non-scalar value red (_check_post_deltas) are T-B2
       territory, not modelled here; claimed_outcome's domain is
       the dict-form post_deltas.
     - Statement correction (blueprint risk R-7 predicted): the s05
       T-B1 draft stated the strict-key iff with a plain
       top-level-presence conjunct.  At HEAD the face lets a
       missing required key ride the elif-key-in-post continue
       branch (:264-265) with no red at all, so the draft iff is
       refuted by the spec {evidence, evidence_md5 present;
       post_deltas holding "action"} -- that input passes validate
       cleanly while "action" is absent from the top level.  The
       pair below is the corrected head-true form: the required-key
       conjunct allows (present and nonempty) or (absent and inside
       post_deltas).  The same input is frozen as the vector
       diff_validate_action_in_post_clean below.
   ------------------------------------------------------------------ *)

From Stdlib Require Import QArith.QArith.
From Stdlib Require Import List.
From Stdlib Require Import String.
Import ListNotations.
Open Scope string_scope.
(* Scheme registration up front: the nested Json inductive below
   triggers the register-all automation hook; registering the two
   schemes here keeps the compile output at zero warnings without
   any warning suppression. *)
Scheme All for list.
Scheme All for prod.

(* ------------------------------------------------------------------
   1. JSON value model.  JNum carries Q, so the non-finite float
      literal class is closed by type construction (boundary pin
      above).  All constructors are Set-carried.
   ------------------------------------------------------------------ *)

Inductive Json : Set :=
| JNull
| JBool (b : bool)
| JNum (q : Q)
| JStr (s : string)
| JArr (l : list Json)
| JObj (m : list (string * Json)).

Definition json_type_name (v : Json) : string :=
  match v with
  | JNull => "NoneType"
  | JBool _ => "bool"
  | JNum _ => "number"
  | JStr _ => "str"
  | JArr _ => "list"
  | JObj _ => "object"
  end.

(* Association lookup, first hit (duplicate-key inputs are outside
   the model domain per the boundary pin). *)
Fixpoint jfind (k : string) (m : list (string * Json)) : option Json :=
  match m with
  | [] => None
  | (k', v) :: m' => if String.eqb k k' then Some v else jfind k m'
  end.

Fixpoint in_string (k : string) (l : list string) : bool :=
  match l with
  | [] => false
  | k' :: l' => String.eqb k k' || in_string k l'
  end.

Definition is_object (spec : Json) : bool :=
  match spec with JObj _ => true | _ => false end.

Definition spec_keys (spec : Json) : list string :=
  match spec with JObj m => map fst m | _ => [] end.

Definition value_at (k : string) (spec : Json) : option Json :=
  match spec with JObj m => jfind k m | _ => None end.

(* Key presence, mirroring Python's `k in post` on the dict face. *)
Definition in_key (k : string) (spec : Json) : bool :=
  match spec with
  | JObj m => existsb (fun kv => String.eqb k (fst kv)) m
  | _ => false
  end.

(* The face's _is_empty complement (prm_pack.py:230-231): None is
   empty; anything with __len__ of length zero is empty; scalars
   (bool/number) are never empty -- the C01 boundary is mirrored
   faithfully, including the empty-string case. *)
Definition face_nonempty (v : Json) : bool :=
  match v with
  | JNull => false
  | JBool _ => true
  | JNum _ => true
  | JStr s => negb (String.eqb s "")
  | JArr l => negb (match l with [] => true | _ => false end)
  | JObj m => negb (match m with [] => true | _ => false end)
  end.

(* spec.get("post_deltas") with the non-dict normalization of
   prm_pack.py:251-252: a missing or non-object post_deltas behaves
   as the empty dict, modelled as JNull (in_key on JNull is false). *)
Definition post_deltas_of (spec : Json) : Json :=
  match spec with
  | JObj m => match jfind "post_deltas" m with
              | Some v => v | None => JNull end
  | _ => JNull
  end.

(* ------------------------------------------------------------------
   2. Strict-key gate model (prm_pack.py:132-145, 234-268).
   ------------------------------------------------------------------ *)

Definition SPEC_TOP_KEYS : list string :=
  ["chain"; "post_deltas"; "action"; "pre_state"; "evidence";
   "evidence_md5"; "resolve"; "emit_paths"].

Definition REQUIRED_KEYS : list string :=
  ["action"; "evidence"; "evidence_md5"].

(* Red constructors carry the discriminating payload; exact message
   texts are out of the claimed face.  The unknown-key red is ONE
   red carrying the whole unknown list, mirroring :248-250. *)
Inductive Red : Set :=
| RUnknownKeys (ks : list string)
| RMisplacedEvidence
| REmptyKey (k : string)
| RMissingKey (k : string)
| RNonObject (t : string).

Definition unknown_keys (m : list (string * Json)) : list string :=
  filter (fun k => negb (in_string k SPEC_TOP_KEYS)) (map fst m).

Definition unknown_red (m : list (string * Json)) : list Red :=
  match unknown_keys m with
  | [] => []
  | _ :: _ => [RUnknownKeys (unknown_keys m)]
  end.

Definition misplaced_red (pd : Json) : list Red :=
  if in_key "evidence" pd || in_key "evidence_md5" pd
  then [RMisplacedEvidence] else [].

(* One required-key slot: present-and-nonempty, or the continue
   branch (absent but inside post_deltas, prm_pack.py:264-265). *)
Definition required_gap_red (k : string) (m : list (string * Json))
  (pd : Json) : list Red :=
  match jfind k m with
  | Some v => if face_nonempty v then [] else [REmptyKey k]
  | None => if in_key k pd then [] else [RMissingKey k]
  end.

Definition validate_object (m : list (string * Json)) : list Red :=
  unknown_red m
  ++ misplaced_red (post_deltas_of (JObj m))
  ++ flat_map (fun k => required_gap_red k m (post_deltas_of (JObj m)))
              REQUIRED_KEYS.

Definition validate_spec_top (spec : Json) : list Red :=
  match spec with
  | JObj m => validate_object m
  | other => [RNonObject (json_type_name other)]
  end.

(* ------------------------------------------------------------------
   3. Derivation model (prm_pack.py:131, 219-227).
   ------------------------------------------------------------------ *)

Definition FACET_FIELDS : list string :=
  ["wound_closed"; "gates_delta"; "ledger_delta"; "artifact_delta"].

(* claimed_facets = {k: deltas.get(k) for k in FACET_FIELDS}: the
   four fields are always carried, missing maps to JNull (null =
   facet not claimed, prm_pack.py:69-72). *)
Definition claimed_facets (pd : list (string * Json))
  : list (string * Json) :=
  map (fun k => (k, match jfind k pd with
                    | Some v => v | None => JNull end))
      FACET_FIELDS.

(* positive = v is True or (numeric and v > 0), :222-225.  Strings,
   false, zero, negatives and null are never positive; Q carries
   the finiteness pin. *)
Definition facet_positive (v : Json) : bool :=
  match v with
  | JBool b => b
  | JNum q => negb (Qle_bool q 0%Q)
  | _ => false
  end.

Inductive Outcome : Set :=
| AdvanceClaimed
| NoAdvanceClaimed.

Definition claimed_outcome (pd : list (string * Json)) : Outcome :=
  if existsb (fun kv => facet_positive (snd kv)) (claimed_facets pd)
  then AdvanceClaimed else NoAdvanceClaimed.

(* ------------------------------------------------------------------
   4. Auxiliary list lemmas (infrastructure; graded inline).
   ------------------------------------------------------------------ *)

Lemma jfind_some_in : forall (k : string) (v : Json)
  (l : list (string * Json)),
  jfind k l = Some v -> In (k, v) l.
Proof.
  intros k v l. induction l as [| [k' v'] l IH]; simpl.
  - intros H. discriminate H.
  - intros H. destruct (String.eqb k k') eqn:E; cbn in H.
    + apply String.eqb_eq in E. subst k'.
      injection H as Hv. subst v'. left. reflexivity.
    + apply IH in H. right. exact H.
Qed.  (* GRADE: T -- assoc-lookup membership, induction over the spine *)

Lemma in_string_true_in : forall (k : string) (l : list string),
  in_string k l = true -> In k l.
Proof.
  intros k l. induction l as [| k' l IH]; simpl.
  - intros H. discriminate H.
  - intros H. destruct (String.eqb k k') eqn:E.
    + apply String.eqb_eq in E. subst k'. left. reflexivity.
    + cbn in H. right. apply IH. exact H.
Qed.  (* GRADE: T -- boolean membership to In, induction over the spine *)

Lemma in_string_of_In : forall (k : string) (l : list string),
  In k l -> in_string k l = true.
Proof.
  intros k l. induction l as [| k' l IH]; simpl.
  - intros H. contradiction.
  - intros [Heq | Hin].
    + subst k'. rewrite String.eqb_refl. reflexivity.
    + rewrite (IH Hin). destruct (String.eqb k k'); reflexivity.
Qed.  (* GRADE: T -- In to boolean membership, induction over the spine *)

Lemma filter_all_false : forall (f : string -> bool) (l : list string),
  (forall x, In x l -> f x = false) -> filter f l = [].
Proof.
  intros f l. induction l as [| x l IH]; simpl.
  - intros _. reflexivity.
  - intros H. rewrite (H x (or_introl eq_refl)).
    apply IH. intros y Hy. apply H. right. exact Hy.
Qed.  (* GRADE: T -- filter emptiness from pointwise falsity *)

Lemma filter_nil_all_false : forall (f : string -> bool) (l : list string),
  filter f l = [] -> forall x, In x l -> f x = false.
Proof.
  intros f l. induction l as [| x l IH]; simpl.
  - intros H x0 Hx. contradiction.
  - intros H. destruct (f x) eqn:Ef; cbn in H.
    + intros x0 _. discriminate H.
    + intros x0 [Heq | Hx].
      * subst x0. exact Ef.
      * apply (IH H). exact Hx.
Qed.  (* GRADE: T -- pointwise falsity from filter emptiness *)

Lemma flat_map_all_nil : forall (A B : Type) (f : A -> list B)
  (l : list A),
  (forall x, In x l -> f x = []) -> flat_map f l = [].
Proof.
  intros A B f l. induction l as [| x l IH]; simpl.
  - intros _. reflexivity.
  - intros H. rewrite (H x (or_introl eq_refl)).
    apply IH. intros y Hy. apply H. right. exact Hy.
Qed.  (* GRADE: T -- flat_map emptiness from pointwise nilhood *)

Lemma flat_map_nil_all_nil : forall (A B : Type) (f : A -> list B)
  (l : list A),
  flat_map f l = [] -> forall x, In x l -> f x = [].
Proof.
  intros A B f l. induction l as [| x l IH]; simpl.
  - intros H x0 Hx. contradiction.
  - intros H. apply app_eq_nil in H. destruct H as [Hx Hrest].
    intros x0 [Heq | Hx0].
    + subst x0. exact Hx.
    + apply (IH Hrest). exact Hx0.
Qed.  (* GRADE: T -- pointwise nilhood from flat_map emptiness *)

Lemma existsb_all_false : forall (A : Type) (f : A -> bool) (l : list A),
  (forall x, In x l -> f x = false) -> existsb f l = false.
Proof.
  intros A f l. induction l as [| x l IH]; simpl.
  - intros _. reflexivity.
  - intros H. rewrite (H x (or_introl eq_refl)).
    apply IH. intros y Hy. apply H. right. exact Hy.
Qed.  (* GRADE: T -- existsb falsity from pointwise falsity *)

Lemma forallb_all_true : forall (A : Type) (f : A -> bool) (l : list A),
  (forall x, In x l -> f x = true) -> forallb f l = true.
Proof.
  intros A f l. induction l as [| x l IH]; simpl.
  - intros _. reflexivity.
  - intros H. rewrite (H x (or_introl eq_refl)).
    apply IH. intros y Hy. apply H. right. exact Hy.
Qed.  (* GRADE: T -- forallb truth from pointwise truth *)

Lemma forallb_true_all : forall (A : Type) (f : A -> bool) (l : list A),
  forallb f l = true -> forall x, In x l -> f x = true.
Proof.
  intros A f l. induction l as [| x l IH]; simpl.
  - intros H x0 Hx. contradiction.
  - intros H. destruct (f x) eqn:Ef; cbn in H.
    + intros x0 [Heq | Hx0].
      * subst x0. exact Ef.
      * apply (IH H). exact Hx0.
    + discriminate H.
Qed.  (* GRADE: T -- pointwise truth from forallb truth *)

(* The lookup-agreement engine: for a facet field k, looking k up in
   claimed_facets pd hits k's own mapped entry, whose payload is the
   pd lookup with the JNull default. *)
Lemma facet_lookup_agreement : forall (pd : list (string * Json))
  (k : string),
  In k FACET_FIELDS ->
  jfind k (claimed_facets pd) =
  Some (match jfind k pd with Some v => v | None => JNull end).
Proof.
  intros pd k Hk. unfold FACET_FIELDS, claimed_facets in *.
  destruct Hk as [Heq | [Heq | [Heq | [Heq | [] ]]]]; subst k;
    simpl; reflexivity.
Qed.  (* GRADE: C -- literal-membership case closure over the four facet fields; definitional-close class, certificate face, not KPI-counted *)

Lemma claimed_facets_hit : forall (pd : list (string * Json))
  (k : string) (v : Json),
  In k FACET_FIELDS -> jfind k pd = Some v -> In (k, v) (claimed_facets pd).
Proof.
  intros pd k v Hk Hfind.
  apply jfind_some_in.
  rewrite (facet_lookup_agreement pd k Hk), Hfind. reflexivity.
Qed.  (* GRADE: T -- lookup agreement + membership extraction *)

Lemma facet_nonpositive_strict : forall v : Json,
  (v = JNull \/ v = JBool false \/
   (exists q, v = JNum q /\ Qle_bool q 0%Q = true)) ->
  facet_positive v = false.
Proof.
  intros v Hd. destruct Hd as [Hd | [Hd | [q [Hq1 Hq2]]]].
  - subst v. reflexivity.
  - subst v. reflexivity.
  - subst v. unfold facet_positive. rewrite Hq2. reflexivity.
Qed.  (* GRADE: T -- strictness case analysis over the value disjunction *)

Lemma unknown_red_nil : forall m : list (string * Json),
  unknown_keys m = [] -> unknown_red m = [].
Proof.
  intros m H. unfold unknown_red. rewrite H. reflexivity.
Qed.  (* GRADE: C -- definitional close of the empty-unknown branch *)

Lemma unknown_red_nonnil : forall (m : list (string * Json))
  (k : string) (ks : list string),
  unknown_keys m = k :: ks ->
  unknown_red m = [RUnknownKeys (k :: ks)].
Proof.
  intros m k ks H. unfold unknown_red. rewrite H. reflexivity.
Qed.  (* GRADE: C -- definitional close of the nonempty-unknown branch *)

(* ------------------------------------------------------------------
   5. Derivation theorems (the T-B4 face of the ask target).
   ------------------------------------------------------------------ *)

(* T_D1: the four fields are always carried, each with the pd lookup
   value and the JNull default (s05 T-B4, HOLDS at HEAD). *)
Theorem T_D1_facets_exactly_four_default_null :
  forall pd : list (string * Json),
    Datatypes.length (claimed_facets pd) = 4%nat /\
    (forall k, In k FACET_FIELDS ->
       jfind k (claimed_facets pd) =
       Some (match jfind k pd with Some v => v | None => JNull end)).
Proof.
  intros pd. split.
  - unfold claimed_facets. simpl. reflexivity.
  - intros k Hk. apply facet_lookup_agreement. exact Hk.
Qed.  (* GRADE: C -- length-4 literal computation + case closure; definitional-close class, certificate face, not KPI-counted *)

(* T_D2: all-null implies no-advance (the first derivation law of
   the ask target).  Proof shape: the all-null hypothesis pins all
   four pd lookups, the four rewrites turn every claimed facet
   entry null, facet_positive JNull computes false, existsb of four
   falses computes false, and the if selects the no-advance branch. *)
Theorem T_D2_zero_claim_law :
  forall pd : list (string * Json),
    (forall k, In k FACET_FIELDS -> jfind k pd = Some JNull) ->
    claimed_outcome pd = NoAdvanceClaimed.
Proof.
  intros pd Hall. unfold FACET_FIELDS in Hall.
  assert (H1 : jfind "wound_closed" pd = Some JNull)
    by (apply Hall; left; reflexivity).
  assert (H2 : jfind "gates_delta" pd = Some JNull)
    by (apply Hall; right; left; reflexivity).
  assert (H3 : jfind "ledger_delta" pd = Some JNull)
    by (apply Hall; right; right; left; reflexivity).
  assert (H4 : jfind "artifact_delta" pd = Some JNull)
    by (apply Hall; right; right; right; left; reflexivity).
  unfold claimed_outcome, claimed_facets, FACET_FIELDS.
  simpl. rewrite H1, H2, H3, H4. reflexivity.
Qed.  (* GRADE: T -- four hypothesis-driven facet rewrites driving the existsb closure *)

(* T_D3: any positive facet implies advance (the second derivation
   law of the ask target).  Proof shape: the lookup agreement turns
   the pd lookup into a claimed_facets hit, the hit feeds
   existsb_exists as an explicit witness, and the true existsb
   selects the advance branch. *)
Theorem T_D3_positive_claim_law :
  forall (pd : list (string * Json)) (k : string) (v : Json),
    In k FACET_FIELDS ->
    jfind k pd = Some v ->
    facet_positive v = true ->
    claimed_outcome pd = AdvanceClaimed.
Proof.
  intros pd k v Hk Hfind Hpos.
  assert (Hex : existsb (fun kv => facet_positive (snd kv))
                  (claimed_facets pd) = true).
  { rewrite existsb_exists. exists (k, v). split.
    - apply claimed_facets_hit; assumption.
    - exact Hpos. }
  unfold claimed_outcome. rewrite Hex. reflexivity.
Qed.  (* GRADE: T -- lookup agreement + existsb witness construction *)

(* T_D4: the full bidirectional characterization (the derive pair in
   both directions): claimed_outcome is advance exactly when some
   facet field carries a positive value.  Completeness direction:
   the true existsb yields a claimed_facets member via
   existsb_exists, the in_map_iff destructures it into a facet
   field and its mapped payload, and facet_positive JNull = false
   excludes the default branch, so the payload came from a real pd
   lookup. *)
Theorem T_D4_claimed_outcome_advance_iff_positive :
  forall pd : list (string * Json),
    claimed_outcome pd = AdvanceClaimed <->
    (exists k v, In k FACET_FIELDS /\ jfind k pd = Some v /\
                 facet_positive v = true).
Proof.
  intros pd. split.
  - intros Hadv. unfold claimed_outcome in Hadv.
    destruct (existsb (fun kv => facet_positive (snd kv))
                      (claimed_facets pd)) eqn:Hex.
    + apply existsb_exists in Hex.
      destruct Hex as [x [Hin Hpos]].
      unfold claimed_facets in Hin. apply in_map_iff in Hin.
      destruct Hin as [k0 [Hf Hk0]]. cbn in Hf.
      destruct x as [k' e]. cbn in Hpos.
      injection Hf as Hk' He. subst k0.
      remember (jfind k' pd) as jo eqn:Ej.
      destruct jo as [v|]; cbn in He.
      * subst e. exists k'. exists v. repeat split.
        -- exact Hk0.
        -- symmetry. exact Ej.
        -- exact Hpos.
      * subst e. cbn in Hpos. discriminate Hpos.
    + cbn in Hadv. discriminate Hadv.
  - intros [k [v [Hk [Hfind Hpos]]]].
    apply (T_D3_positive_claim_law pd k v Hk Hfind Hpos).
Qed.  (* GRADE: T -- witness extraction through existsb_exists + in_map_iff + null exclusion; reuses T_D3 for the converse *)

(* T_D5: the strictness guard-rail -- null, false and non-positive
   numbers never claim advance (s05 T-B4, HOLDS at HEAD; the C04
   non-finite class is outside the model by the Q pin). *)
Theorem T_D5_claim_is_strictly_positive :
  forall pd : list (string * Json),
    (forall k v, In k FACET_FIELDS -> jfind k pd = Some v ->
       (v = JNull \/ v = JBool false \/
        (exists q, v = JNum q /\ Qle_bool q 0%Q = true))) ->
    claimed_outcome pd = NoAdvanceClaimed.
Proof.
  intros pd Hstrict. unfold claimed_outcome.
  assert (Hex : existsb (fun kv => facet_positive (snd kv))
                  (claimed_facets pd) = false).
  { apply existsb_all_false.
    intros x Hx. destruct x as [k' e]. cbn.
    unfold claimed_facets in Hx. apply in_map_iff in Hx.
    destruct Hx as [k0 [Hf Hk0]]. cbn in Hf.
    injection Hf as Hk' He. subst k0.
    remember (jfind k' pd) as jo eqn:Ej.
    destruct jo as [v|]; cbn in He.
    - subst e. apply facet_nonpositive_strict.
      apply (Hstrict k' v Hk0). symmetry. exact Ej.
    - subst e. reflexivity. }
  rewrite Hex. reflexivity.
Qed.  (* GRADE: T -- pointwise strictness through existsb_all_false + facet_nonpositive_strict *)

(* T_D6: the derivation is pure in the four facet fields
   (R-PRM-1.2 law four scope anchor, prm_pack.py:69-72): equal
   lookups on the facet fields give equal claimed_facets and equal
   claimed_outcome -- anything outside the four fields cannot move
   the claim. *)
Theorem T_D6_derivation_pure_in_facets :
  forall pd1 pd2 : list (string * Json),
    (forall k, In k FACET_FIELDS -> jfind k pd1 = jfind k pd2) ->
    claimed_facets pd1 = claimed_facets pd2 /\
    claimed_outcome pd1 = claimed_outcome pd2.
Proof.
  intros pd1 pd2 Hagree. unfold FACET_FIELDS in Hagree.
  assert (E1 : jfind "wound_closed" pd1 = jfind "wound_closed" pd2)
    by (apply Hagree; left; reflexivity).
  assert (E2 : jfind "gates_delta" pd1 = jfind "gates_delta" pd2)
    by (apply Hagree; right; left; reflexivity).
  assert (E3 : jfind "ledger_delta" pd1 = jfind "ledger_delta" pd2)
    by (apply Hagree; right; right; left; reflexivity).
  assert (E4 : jfind "artifact_delta" pd1 = jfind "artifact_delta" pd2)
    by (apply Hagree; right; right; right; left; reflexivity).
  assert (Hcf : claimed_facets pd1 = claimed_facets pd2).
  { unfold claimed_facets, FACET_FIELDS. simpl.
    rewrite E1, E2, E3, E4. reflexivity. }
  split.
  - exact Hcf.
  - unfold claimed_outcome. rewrite Hcf. reflexivity.
Qed.  (* GRADE: T -- four hypothesis-driven equality rewrites on the mapped entries *)

(* ------------------------------------------------------------------
   6. Strict-key posterior: the soundness/completeness pair
      (the T-B1 face of the ask target), in the corrected head-true
      form documented in the boundary notes.
   ------------------------------------------------------------------ *)

(* One required-key slot is satisfied iff present-and-nonempty, or
   absent-but-inside-post_deltas (the continue branch). *)
Definition required_ok (k : string) (m : list (string * Json))
  (pd : Json) : bool :=
  match jfind k m with
  | Some v => face_nonempty v
  | None => in_key k pd
  end.

Definition required_satisfied (m : list (string * Json))
  (pd : Json) : bool :=
  forallb (fun k => required_ok k m pd) REQUIRED_KEYS.

Definition keys_whitelisted (m : list (string * Json)) : bool :=
  forallb (fun k => in_string k SPEC_TOP_KEYS) (map fst m).

Definition no_misplaced (pd : Json) : bool :=
  negb (in_key "evidence" pd || in_key "evidence_md5" pd).

(* The Set-carried decidable predicate face: objectness is carried
   by the match shape (a non-object is not wellformed by
   construction); all conjuncts are bool equations. *)
Definition wellformed (spec : Json) : bool :=
  match spec with
  | JObj m => keys_whitelisted m
              && (no_misplaced (post_deltas_of (JObj m))
                  && required_satisfied m (post_deltas_of (JObj m)))
  | _ => false
  end.

Lemma validate_object_no_red_iff_wellformed :
  forall m : list (string * Json),
    validate_object m = [] <-> wellformed (JObj m) = true.
Proof.
  intros m. split.
  - (* completeness: no reds -> wellformed *)
    intros Hclean. unfold validate_object in Hclean.
    destruct (unknown_keys m) eqn:Eu.
    + rewrite (unknown_red_nil m Eu) in Hclean.
      rewrite app_nil_l in Hclean.
      apply app_eq_nil in Hclean. destruct Hclean as [Hmp Hgaps].
      assert (Hkw : keys_whitelisted m = true).
      { unfold keys_whitelisted. apply forallb_forall. intros x Hx.
        assert (Hneg : negb (in_string x SPEC_TOP_KEYS) = false)
          by (apply (filter_nil_all_false _ _ Eu x Hx)).
        destruct (in_string x SPEC_TOP_KEYS) eqn:Ex; cbn in Hneg; cbn.
        - reflexivity.
        - discriminate Hneg. }
      assert (Hnm : no_misplaced (post_deltas_of (JObj m)) = true).
      { unfold no_misplaced. unfold misplaced_red in Hmp.
        destruct (in_key "evidence" (post_deltas_of (JObj m))) eqn:Ee;
        destruct (in_key "evidence_md5" (post_deltas_of (JObj m)))
          eqn:Em;
        cbn in Hmp.
        * discriminate Hmp.
        * discriminate Hmp.
        * discriminate Hmp.
        * apply negb_true_iff. reflexivity. }
      assert (Hrs : required_satisfied m (post_deltas_of (JObj m)) = true).
      { unfold required_satisfied. apply forallb_forall. intros k Hk.
        pose proof (flat_map_nil_all_nil _ _ _ _ Hgaps k Hk) as Hnil.
        cbv beta in Hnil. unfold required_gap_red in Hnil. unfold required_ok.
        remember (jfind k m) as jo eqn:Ej.
        destruct jo as [v|]; cbv beta iota in Hnil; cbv beta iota.
        * destruct (face_nonempty v) eqn:Efn; cbn in Hnil.
          -- reflexivity.
          -- discriminate Hnil.
        * destruct (in_key k (post_deltas_of (JObj m))) eqn:Ei;
            cbn in Hnil.
          -- reflexivity.
          -- discriminate Hnil. }
      unfold wellformed. rewrite Hkw, Hnm, Hrs. reflexivity.
    + unfold unknown_red in Hclean. rewrite Eu in Hclean.
      cbn in Hclean. discriminate Hclean.
  - (* soundness: wellformed -> no reds *)
    intros Hwf. unfold wellformed in Hwf.
    apply andb_true_iff in Hwf. destruct Hwf as [Hkw Hrest].
    apply andb_true_iff in Hrest. destruct Hrest as [Hnm Hrs].
    unfold keys_whitelisted in Hkw.
    pose proof (forallb_true_all string
                  (fun k => in_string k SPEC_TOP_KEYS) (map fst m) Hkw)
      as HkwAll.
    clear Hkw. rename HkwAll into Hkw.
    unfold required_satisfied in Hrs.
    pose proof (forallb_true_all string
                  (fun k => required_ok k m (post_deltas_of (JObj m)))
                  REQUIRED_KEYS Hrs) as HrsAll.
    clear Hrs. rename HrsAll into Hrs.
    assert (Huk : unknown_keys m = []).
    { unfold unknown_keys. apply filter_all_false. intros x Hx.
      pose proof (Hkw x Hx) as Hxw. cbv beta in Hxw.
      destruct (in_string x SPEC_TOP_KEYS) eqn:Ex; cbv beta in Hxw.
      - reflexivity.
      - discriminate Hxw. }
    assert (Hmp : misplaced_red (post_deltas_of (JObj m)) = []).
    { unfold misplaced_red, no_misplaced in Hnm |- *.
      destruct (in_key "evidence" (post_deltas_of (JObj m))) eqn:Ee;
      destruct (in_key "evidence_md5" (post_deltas_of (JObj m)))
        eqn:Em;
      cbv beta iota in Hnm.
      * discriminate Hnm.
      * discriminate Hnm.
      * discriminate Hnm.
      * reflexivity. }
    assert (Hgaps : flat_map
              (fun k => required_gap_red k m (post_deltas_of (JObj m)))
              REQUIRED_KEYS = []).
    { apply flat_map_all_nil. intros k Hk.
      pose proof (Hrs k Hk) as Hok. cbv beta iota in Hok.
      unfold required_ok in Hok. unfold required_gap_red.
      remember (jfind k m) as jo eqn:Ej.
      destruct jo as [v|]; cbv beta iota in Hok; cbv beta iota.
      * rewrite Hok. reflexivity.
      * rewrite Hok. reflexivity. }
    unfold validate_object.
    rewrite (unknown_red_nil m Huk). rewrite app_nil_l. rewrite Hmp.
    rewrite app_nil_l. rewrite Hgaps. reflexivity.
Qed.  (* GRADE: T -- completeness: app/filter/flat_map nil-extraction + andb decomposition; soundness: filter/flat_map reconstruction + app reassembly *)

Theorem T_K1_validate_spec_top_no_red_iff_wellformed :
  forall spec : Json,
    validate_spec_top spec = [] <-> wellformed spec = true.
Proof.
  intros spec. destruct spec as [| b | q | s | la | m].
  - split; intros H; cbn in H; discriminate H.
  - split; intros H; cbn in H; discriminate H.
  - split; intros H; cbn in H; discriminate H.
  - split; intros H; cbn in H; discriminate H.
  - split; intros H; cbn in H; discriminate H.
  - change (validate_object m = [] <-> wellformed (JObj m) = true).
    apply validate_object_no_red_iff_wellformed.
Qed.  (* GRADE: T -- objectness case split; the JObj case rides the object-level pair *)

(* ------------------------------------------------------------------
   7. Frozen differential vectors.  Each Example mirrors one Python
      probe run against the live face (see the wave findings volume
      for the probe table).  GRADE: C -- computational certificate
      face, not KPI-counted.
   ------------------------------------------------------------------ *)

Definition dvec_null : list (string * Json) :=
  [("wound_closed", JNull); ("gates_delta", JNull);
   ("ledger_delta", JNull); ("artifact_delta", JNull)].

Example diff_derive_null :
  claimed_outcome dvec_null = NoAdvanceClaimed.
Proof. vm_compute. reflexivity. Qed.

Example diff_derive_positive :
  claimed_outcome [("gates_delta", JNum (1#2)%Q)] = AdvanceClaimed.
Proof. vm_compute. reflexivity. Qed.

Example diff_derive_zero_strict :
  claimed_outcome [("gates_delta", JNum 0%Q)] = NoAdvanceClaimed.
Proof. vm_compute. reflexivity. Qed.

Example diff_derive_negative :
  claimed_outcome [("gates_delta", JNum (-3#4)%Q)] = NoAdvanceClaimed.
Proof. vm_compute. reflexivity. Qed.

Example diff_derive_bool_true :
  claimed_outcome [("wound_closed", JBool true)] = AdvanceClaimed.
Proof. vm_compute. reflexivity. Qed.

Example diff_derive_bool_false_and_string :
  claimed_outcome [("wound_closed", JBool false);
                   ("gates_delta", JStr "x")] = NoAdvanceClaimed.
Proof. vm_compute. reflexivity. Qed.

Definition dvec_clean : Json :=
  JObj [("action", JStr "x"); ("evidence", JStr "ev");
        ("evidence_md5", JStr "pin-list")].

Example diff_validate_clean : validate_spec_top dvec_clean = [].
Proof. vm_compute. reflexivity. Qed.

Example diff_validate_unknown :
  validate_spec_top (JObj [("action", JStr "x"); ("evidence", JStr "e");
                           ("evidence_md5", JStr "m"); ("bogus", JNum 1%Q)]) =
  [RUnknownKeys ["bogus"]].
Proof. vm_compute. reflexivity. Qed.

(* The s05-draft-iff refutation input: a required key absent from the
   top level but present inside post_deltas passes validate cleanly
   -- exactly the elif-continue branch the corrected pair encodes. *)
Example diff_validate_action_in_post_clean :
  validate_spec_top (JObj [("evidence", JStr "e");
                           ("evidence_md5", JStr "m");
                           ("post_deltas", JObj [("action", JNum 1%Q)])]) =
  [].
Proof. vm_compute. reflexivity. Qed.

(* C01 boundary pin: a scalar in a required slot is NOT empty. *)
Example diff_validate_scalar_required_not_empty :
  validate_spec_top (JObj [("action", JStr "x"); ("evidence", JStr "e");
                           ("evidence_md5", JBool false)]) = [].
Proof. vm_compute. reflexivity. Qed.

(* The empty-string evidence case IS empty (len == 0). *)
Example diff_validate_empty_string_evidence :
  validate_spec_top (JObj [("action", JStr "x"); ("evidence", JStr "");
                           ("evidence_md5", JStr "m")]) =
  [REmptyKey "evidence"].
Proof. vm_compute. reflexivity. Qed.

(* The misplaced form: evidence stashed inside post_deltas. *)
Example diff_validate_misplaced :
  validate_spec_top (JObj [("action", JStr "x"); ("evidence", JStr "e");
                           ("evidence_md5", JStr "m");
                           ("post_deltas", JObj [("evidence", JStr "leak")])]) =
  [RMisplacedEvidence].
Proof. vm_compute. reflexivity. Qed.

(* ------------------------------------------------------------------
   8. Print Assumptions: every named constant must answer Closed
      under the global context (constructive redline, zero-axiom
      law).  Counts are recorded in the wave findings volume.
   ------------------------------------------------------------------ *)

Print Assumptions T_D1_facets_exactly_four_default_null.
Print Assumptions T_D2_zero_claim_law.
Print Assumptions T_D3_positive_claim_law.
Print Assumptions T_D4_claimed_outcome_advance_iff_positive.
Print Assumptions T_D5_claim_is_strictly_positive.
Print Assumptions T_D6_derivation_pure_in_facets.
Print Assumptions T_K1_validate_spec_top_no_red_iff_wellformed.
Print Assumptions jfind_some_in.
Print Assumptions in_string_true_in.
Print Assumptions in_string_of_In.
Print Assumptions filter_all_false.
Print Assumptions filter_nil_all_false.
Print Assumptions flat_map_all_nil.
Print Assumptions flat_map_nil_all_nil.
Print Assumptions existsb_all_false.
Print Assumptions forallb_all_true.
Print Assumptions forallb_true_all.
Print Assumptions facet_lookup_agreement.
Print Assumptions claimed_facets_hit.
Print Assumptions facet_nonpositive_strict.
Print Assumptions unknown_red_nil.
Print Assumptions unknown_red_nonnil.
Print Assumptions validate_object_no_red_iff_wellformed.
Print Assumptions diff_derive_null.
Print Assumptions diff_derive_positive.
Print Assumptions diff_derive_zero_strict.
Print Assumptions diff_derive_negative.
Print Assumptions diff_derive_bool_true.
Print Assumptions diff_derive_bool_false_and_string.
Print Assumptions diff_validate_clean.
Print Assumptions diff_validate_unknown.
Print Assumptions diff_validate_action_in_post_clean.
Print Assumptions diff_validate_scalar_required_not_empty.
Print Assumptions diff_validate_empty_string_evidence.
Print Assumptions diff_validate_misplaced.
