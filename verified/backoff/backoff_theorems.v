(* ==================================================================== *)
(* backoff_theorems.v - structural theorem battery over backoff_model:   *)
(* delay-table length / positivity / zero-empty, the negative-cap error  *)
(* shape, Retry-After parse classification + non-negativity, and the     *)
(* retry-status 403/429/5xx classification completeness.                 *)
(* Purpose.  P0 theorem-battery seat: the structural properties the      *)
(*   model file deliberately leaves out (backoff_model.v Interface       *)
(*   lists this battery as a separate file, separate single writer).     *)
(*   F-1 ruling (SHARED-coq-p0-backoff-20261215 section 0, pinned        *)
(*   2026-12-15) applies unchanged: the model domain is Q (exact         *)
(*   rationals); the float() full grammar is banned, so every property   *)
(*   here is stated and proved in the Q domain - the registered "nan"    *)
(*   float-reading counterexample never arises on this face.             *)
(* Interface.  Consumes only backoff_model definitions (is_retry_status, *)
(*   backoff_delays_from / backoff_delays, parse_retry_after,            *)
(*   digit_val / parse_digits).  Three small aux constructions ride here *)
(*   because the model is nat-typed by design: cap_shape (the Python     *)
(*   negative-cap ValueError face reified as option nat, fail-loud by    *)
(*   construction) and is_digit / all_digits (digit-run classifier).     *)
(* Dependencies.  Stdlib (ZArith QArith_base Ascii String List Bool Lia) *)
(*   + sibling backoff_model.vo.  Constructive: zero named assumptions,  *)
(*   zero nonconstructive machinery, zero Unset Checking; all proofs     *)
(*   end in Defined (transparent); GRADE T x 3 / M x 14 / C x 10 over 27 *)
(*   named constants (T-grade rows tagged inline), no inflation.         *)
(* Evidence.  Local Rocq 9.3.0 leg, explicit opam-root coqc.exe (bare    *)
(*   coqc = 9.1 era, banned).  Every named constant carries a Print      *)
(*   Assumptions command with an Expected-Closed comment; verbatim       *)
(*   compile evidence is embedded in the tail audit block.               *)
(* Exit-codes.  coqc rc 0 = green; rc 1 = red (fix-and-recompile loop).  *)
(* ==================================================================== *)

(* Seat: P0 theorem battery, wave coq-p0-backoff-20261215, cast
   2026-12-15.  Write domain: this file only (single writer; the model
   file backoff_model.v is p0-b's, untouched). *)

From Stdlib Require Import ZArith QArith_base Ascii String List Bool Lia.
Import ListNotations.

Require Import backoff_model.

(* ==================== 1. Delay table: length / zero / positivity ===== *)

(* length face, generic over the base parameter (Python anchor
   tools/_http_backoff.py:56-66: [base*2^i for i in range(retry_max)];
   the recursion doubles the base, so the induction generalizes base). *)
Lemma delays_length_all : forall (base : Q) (n : nat),
  length (backoff_delays_from base n) = n.
Proof.
  intros base n. revert base.
  induction n as [| n' IH]; intros base.
  - reflexivity.
  - simpl. rewrite IH. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions delays_length_all.

(* Named n >= 1 face (ticket: "delays_length n>=1 -> length = n"). *)
Theorem delays_length : forall (base : Q) (n : nat), (1 <= n)%nat ->
  length (backoff_delays_from base n) = n.
Proof. intros base n Hn. apply delays_length_all. Defined.
(* Expected: Closed under the global context. *)
Print Assumptions delays_length.

(* The model's named export backoff_delays pins base = 2 seconds. *)
Theorem delays_default_length : forall n : nat, (1 <= n)%nat ->
  length (backoff_delays n) = n.
Proof.
  intros n Hn. unfold backoff_delays.
  apply (delays_length (2 # 1)%Q n). exact Hn.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions delays_default_length.

(* Zero-empty face (ticket: "delays_zero_empty n=0 -> empty"); the
   generic base-parameter form subsumes the model's vector pin
   backoff_delays_n0 (definitional close). *)
Theorem delays_zero_empty : forall base : Q,
  backoff_delays_from base 0 = [].
Proof. intros base. reflexivity. Defined.
(* Expected: Closed under the global context. *)
Print Assumptions delays_zero_empty.

(* Positivity face (ticket: "delays_positive all terms > 0"; model
   boundary note: the 0 < base premise is model-side only, Python has
   no base constraint).  T-grade: induction on n with base
   re-generalized to the doubled tail. *)
Theorem delays_positive : forall (base : Q) (n : nat), (0 < base)%Q ->
  forall q : Q, In q (backoff_delays_from base n) -> (0 < q)%Q.
Proof.
  intros base n Hpos. revert base Hpos.
  induction n as [| n' IH]; intros base Hpos q Hin.
  - simpl in Hin. destruct Hin.
  - simpl in Hin. destruct Hin as [Hq | Hin].
    + subst q. exact Hpos.
    + apply (IH (base * (2 # 1))%Q).
      * apply Qmult_lt_0_compat.
        { exact Hpos. }
        { reflexivity. }
      * exact Hin.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions delays_positive.

(* Default-table instance (base = 2 seconds, the frozen-vector face
   [2.0, 4.0, 8.0] under exact decimal interpretation). *)
Theorem delays_default_positive : forall (n : nat) (q : Q),
  In q (backoff_delays n) -> (0 < q)%Q.
Proof.
  intros n q Hin. unfold backoff_delays.
  apply (delays_positive (2 # 1)%Q n).
  - reflexivity.
  - exact Hin.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions delays_default_positive.

(* ==================== 2. Negative cap: the error shape ============== *)

(* The Python fail-loud face (tools/_http_backoff.py:62-65: negative or
   non-int retry_max raises ValueError) is unrepresentable in the nat
   domain (backoff_model.v boundary notes: fail-loud by construction).
   cap_shape reifies it: a negative Z cap has NO table - the error
   shape - and every non-negative cap lands in the nat table domain. *)
Definition cap_shape (z : Z) : option nat :=
  if Z.ltb z 0 then None else Some (Z.to_nat z).

(* Named error-shape face (ticket: "negative_invalid negative n ->
   error shape"). *)
Theorem negative_invalid : forall z : Z, (z < 0)%Z -> cap_shape z = None.
Proof.
  intros z Hz. unfold cap_shape.
  rewrite (proj2 (Z.ltb_lt z 0) Hz). reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions negative_invalid.

(* Classification completeness of the cap domain: the error shape is
   taken by exactly the negative caps (two-sided iff). *)
Theorem cap_invalid_exactly : forall z : Z,
  cap_shape z = None <-> (z < 0)%Z.
Proof.
  intros z. unfold cap_shape. split.
  - intros H. destruct (Z.ltb_spec z 0) as [Hlt | Hle]; [| ].
    + exact Hlt.
    + discriminate.
  - intros Hlt. rewrite (proj2 (Z.ltb_lt z 0) Hlt). reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions cap_invalid_exactly.

(* Non-negative caps are exactly the table-domain caps. *)
Theorem cap_valid_shape : forall z : Z, (0 <= z)%Z ->
  cap_shape z = Some (Z.to_nat z).
Proof.
  intros z Hz. unfold cap_shape.
  rewrite (proj2 (Z.ltb_ge z 0) Hz). reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions cap_valid_shape.

(* Round trip: every nat cap is the shape of its own Z image (the
   Python int-successor face of retry_max). *)
Theorem cap_roundtrip : forall n : nat, cap_shape (Z.of_nat n) = Some n.
Proof.
  intros n. unfold cap_shape.
  rewrite (proj2 (Z.ltb_ge (Z.of_nat n) 0) (Nat2Z.is_nonneg n)).
  rewrite Nat2Z.id. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions cap_roundtrip.

(* ==================== 3. parse_retry_after: classification ========== *)

(* Boolean digit classifier over the model's digit_val. *)
Definition is_digit (ch : ascii) : bool :=
  match digit_val ch with Some _ => true | None => false end.

(* Digit-run classifier (the RFC 7231 1*DIGIT language the model pins
   under the F-1 ruling). *)
Fixpoint all_digits (s : string) : bool :=
  match s with
  | EmptyString => true
  | String ch rest => is_digit ch && all_digits rest
  end.

Lemma digit_val_spec : forall ch : ascii,
  is_digit ch = true -> exists d : Z, digit_val ch = Some d.
Proof.
  intros ch H. unfold is_digit in H.
  destruct (digit_val ch) as [d |] eqn:Hd.
  - exists d. reflexivity.
  - simpl in H. discriminate.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions digit_val_spec.

(* The digit range face of digit_val: 48..57 accept, value d = n - 48. *)
Lemma digit_range_core : forall (n d : Z),
  (if andb (Z.leb 48 n) (Z.leb n 57) then Some (n - 48)%Z else None) = Some d ->
  (0 <= d <= 9)%Z.
Proof.
  intros n d H.
  destruct (andb (Z.leb 48 n) (Z.leb n 57)) eqn:Hand.
  - apply andb_true_iff in Hand. destruct Hand as [H1 H2].
    apply Z.leb_le in H1. apply Z.leb_le in H2.
    simpl in H. injection H as Hd. subst d. lia.
  - simpl in H. discriminate.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions digit_range_core.

Lemma digit_val_range : forall (ch : ascii) (d : Z),
  digit_val ch = Some d -> (0 <= d <= 9)%Z.
Proof.
  intros ch d Hd. unfold digit_val in Hd. cbn in Hd.
  apply (digit_range_core (Z.of_nat (Ascii.nat_of_ascii ch)) d). exact Hd.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions digit_val_range.

Lemma all_digits_head : forall (ch : ascii) (rest : string),
  all_digits (String ch rest) = true -> is_digit ch = true /\ all_digits rest = true.
Proof.
  intros ch rest H. simpl in H. apply andb_true_iff. exact H.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions all_digits_head.

(* Totality on digit runs: a full digit run yields a value for any
   starting accumulator. *)
Lemma parse_digits_total : forall (s : string) (acc : Z),
  all_digits s = true -> exists z : Z, parse_digits s acc = Some z.
Proof.
  induction s as [| ch rest IH]; intros acc H.
  - exists acc. reflexivity.
  - apply all_digits_head in H. destruct H as [Hch Hrest].
    apply digit_val_spec in Hch. destruct Hch as [d Hd].
    simpl. rewrite Hd. apply IH. exact Hrest.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_digits_total.

(* Monotone accumulation: parsing never lowers a non-negative
   accumulator (the invariant behind parse non-negativity).  T-grade:
   induction with the digit-range invariant, arithmetic via lia. *)
Lemma parse_digits_mono : forall (s : string) (acc z : Z),
  (0 <= acc)%Z -> parse_digits s acc = Some z -> (acc <= z)%Z.
Proof.
  induction s as [| ch rest IH]; intros acc z Hacc Hval.
  - simpl in Hval. injection Hval as Hz. subst z. apply Z.le_refl.
  - simpl in Hval.
    destruct (digit_val ch) as [d |] eqn:Hd; [ | simpl in Hval; discriminate].
    simpl in Hval.
    assert (Hstep : (acc * 10 + d <= z)%Z).
    { apply (IH (acc * 10 + d)%Z z).
      - destruct (digit_val_range ch d Hd) as [Hd1 Hd2]. lia.
      - exact Hval. }
    destruct (digit_val_range ch d Hd) as [Hd1 Hd2]. lia.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_digits_mono.

(* The false face of the classifier: a rejected character has no digit
   value. *)
Lemma is_digit_false : forall ch : ascii,
  is_digit ch = false -> digit_val ch = None.
Proof.
  intros ch H. unfold is_digit in H.
  destruct (digit_val ch) as [d |].
  - simpl in H. discriminate.
  - reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions is_digit_false.

(* Rejection: any non-digit character in the run kills the parse. *)
Lemma parse_digits_reject : forall (s : string) (acc : Z),
  all_digits s = false -> parse_digits s acc = None.
Proof.
  induction s as [| ch rest IH]; intros acc H.
  - simpl in H. discriminate.
  - simpl in H. apply andb_false_iff in H.
    destruct (is_digit ch) eqn:Hch.
    + destruct H as [Hc | H].
      * discriminate.
      * apply digit_val_spec in Hch. destruct Hch as [d Hd].
        simpl. rewrite Hd. apply IH. exact H.
    + apply is_digit_false in Hch.
      simpl. rewrite Hch. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_digits_reject.

(* T6 non-negativity in the Q domain (the F-1-pinned face; the
   float()-grammar reading is false by the registered "nan" counterexample
   and is not the model).  T-grade: inversion + the mono invariant +
   the Q conversion face. *)
Theorem parse_nonneg : forall (v : option string) (q : Q),
  parse_retry_after v = Some q -> (0 <= q)%Q.
Proof.
  intros v q Hv. destruct v as [s |].
  - destruct s as [| ch rest].
    + simpl in Hv. discriminate.
    + simpl in Hv.
      destruct (digit_val ch) as [d |] eqn:Hd;
        [ | simpl in Hv; discriminate].
      simpl in Hv.
      destruct (parse_digits rest d) as [z |] eqn:Hrest;
        [ | simpl in Hv; discriminate].
      simpl in Hv.
      injection Hv as Hq. subst q.
      apply (parse_digits_mono rest d z) in Hrest.
      * destruct (digit_val_range ch d Hd) as [Hd1 Hd2].
        unfold Qle. cbn. rewrite Z.mul_1_r. change (0 <= z)%Z. lia.
      * destruct (digit_val_range ch d Hd) as [Hd1 Hd2]. lia.
  - simpl in Hv. discriminate.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_nonneg.

(* Accept face: exactly the non-empty digit runs parse to a value, and
   the value always carries denominator 1 (exact integer seconds). *)
Theorem parse_accept : forall (s : string),
  s <> EmptyString -> all_digits s = true ->
  exists z : Z, parse_retry_after (Some s) = Some ((z # 1)%Q).
Proof.
  intros s Hne Hdig. destruct s as [| ch rest].
  - exfalso. apply Hne. reflexivity.
  - apply all_digits_head in Hdig. destruct Hdig as [Hch Hrest].
    apply digit_val_spec in Hch. destruct Hch as [d Hd].
    simpl. rewrite Hd. simpl.
    destruct (parse_digits_total rest d Hrest) as [z Hz].
    rewrite Hz. exists z. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_accept.

(* Reject face, head position: a non-digit first character is None
   (class-boundary face; single discriminating path by construction). *)
Theorem parse_reject_nondigit : forall (ch : ascii) (rest : string),
  digit_val ch = None -> parse_retry_after (Some (String ch rest)) = None.
Proof.
  intros ch rest Hdv. simpl. rewrite Hdv. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_reject_nondigit.

(* Reject face, whole run: a string failing the digit-run classifier
   parses to None.  This carries the whitelist rows of the model
   (" 15 ", "-5", "abc", "1e2", "nan", ...): every one of them fails
   all_digits, so the model rejects them all. *)
Theorem parse_reject_form : forall s : string,
  all_digits s = false -> parse_retry_after (Some s) = None.
Proof.
  intros s H. destruct s as [| ch rest].
  - simpl in H. discriminate.
  - simpl in H. apply andb_false_iff in H.
    destruct (is_digit ch) eqn:Hch.
    + destruct H as [Hc | H].
      * discriminate.
      * apply digit_val_spec in Hch. destruct Hch as [d Hd].
        simpl. rewrite Hd.
        rewrite (parse_digits_reject rest d H). reflexivity.
    + apply is_digit_false in Hch.
      simpl. rewrite Hch. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_reject_form.

(* Value-shape classification: every parsed value is an exact integer
   rational (denominator 1) - no fractional face exists in the model. *)
Theorem parse_value_classify : forall (v : option string) (q : Q),
  parse_retry_after v = Some q -> exists z : Z, q = (z # 1)%Q.
Proof.
  intros v q Hv. destruct v as [s |].
  - destruct s as [| ch rest].
    + simpl in Hv. discriminate.
    + simpl in Hv.
      destruct (digit_val ch) as [d |] eqn:Hd;
        [ | simpl in Hv; discriminate].
      simpl in Hv.
      destruct (parse_digits rest d) as [z |] eqn:Hrest;
        [ | simpl in Hv; discriminate].
      simpl in Hv.
      injection Hv as Hq. exists z. symmetry. exact Hq.
  - simpl in Hv. discriminate.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_value_classify.

(* Total classification: every input lands in exactly one of the two
   classes (None, or Some of an exact integer rational). *)
Theorem parse_classify_total : forall v : option string,
  parse_retry_after v = None \/
  (exists z : Z, parse_retry_after v = Some ((z # 1)%Q)).
Proof.
  intros v. destruct v as [s |].
  - destruct s as [| ch rest].
    + simpl. left. reflexivity.
    + simpl. destruct (digit_val ch) as [d |].
      * destruct (parse_digits rest d) as [z |].
        -- simpl. right. exists z. reflexivity.
        -- simpl. left. reflexivity.
      * simpl. left. reflexivity.
  - left. reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions parse_classify_total.

(* ==================== 4. is_retry_status: classification ============ *)

(* Full characterization of the retry face on the Z domain
   (Python anchor tools/_http_backoff.py:48-53). *)
Theorem is_retry_int_classify : forall z : Z,
  is_retry_status z = true <->
  ((z = 403)%Z \/ (z = 429)%Z \/ ((500 <= z <= 599)%Z)).
Proof.
  intros z. unfold is_retry_status.
  rewrite !orb_true_iff, !andb_true_iff, !Z.eqb_eq, !Z.leb_le. tauto.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions is_retry_int_classify.

(* Complement face: the non-retry class is exactly non-403, non-429,
   outside 500..599 (two-sided completeness of the classification). *)
Theorem is_retry_int_reject : forall z : Z,
  is_retry_status z = false <->
  ((z <> 403)%Z /\ (z <> 429)%Z /\ (~ (500 <= z <= 599)%Z)).
Proof.
  intros z. split; intros H.
  - split; [ | split].
    + intro Hz. exfalso.
      assert (Htrue : is_retry_status z = true) by (rewrite Hz; reflexivity).
      rewrite H in Htrue. discriminate.
    + intro Hz. exfalso.
      assert (Htrue : is_retry_status z = true) by (rewrite Hz; reflexivity).
      rewrite H in Htrue. discriminate.
    + intro Hr. exfalso.
      assert (Htrue : is_retry_status z = true).
      { apply (proj2 (is_retry_int_classify z)). right; right; exact Hr. }
      rewrite H in Htrue. discriminate.
  - destruct H as [H1 [H2 H3]].
    destruct (is_retry_status z) eqn:E.
    + exfalso.
      destruct (proj1 (is_retry_int_classify z) E) as [Hz | [Hz | Hz]].
      * apply H1. exact Hz.
      * apply H2. exact Hz.
      * apply H3. exact Hz.
    + reflexivity.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions is_retry_int_reject.

(* Boolean completeness: every Z code is judged (the discriminant is
   total; no third class). *)
Theorem is_retry_complete : forall z : Z,
  is_retry_status z = true \/ is_retry_status z = false.
Proof.
  intros z. unfold is_retry_status.
  destruct (Z.eqb z 403); destruct (Z.eqb z 429);
    destruct (Z.leb 500 z); destruct (Z.leb z 599);
    simpl; auto.
Defined.
(* Expected: Closed under the global context. *)
Print Assumptions is_retry_complete.

(* ==================== Tail audit block (measured 2026-12-15) ========

   Local 9.3 leg (charter binary, bare coqc = 9.1 era banned):
   - command: coqc.exe backoff_theorems.v  (cwd verified/backoff;
     D:/ComplexAnalysis/attn/ocaml_work_20261101/opam-root/default/bin/)
   - exit code 0; 27 x "Closed under the global context" (one per named
     constant above); zero axiom/assumption lines; zero Qed (all
     Defined); five forbidden-word commands (assumption declares,
     admits, aborts, parameter-style declares, Unset Checking) zero.
   - .vo magic anchor 436f7121 000160bc (= 90300, Rocq 9.3), .vo 50 KB.
   - coqchk (same root) backoff_model backoff_theorems: rc 0,
     axioms section: <none>; type-in-type <none>; unsafe (co)fixpoints none,
     assumed positivity <none>.
   - independent-session PA (require the born .vo, fresh coqc): 8/8
     key theorems "Closed under the global context" (card
     E-STAGING-1338 prescription; no lra used anywhere, in-session PA
     is safe here).
   Environment notes (measured this cast, recorded for the next seat):
   9.3 stdlib prefix is "From Stdlib" (From Rocq fails: no physical
   path bound); option constructors are declared Some-then-None, so
   destruct branch order differs from the Coq 8 era; simpl reduces
   0*10+d to d, so downstream destruct targets must match the reduced
   form. *)


