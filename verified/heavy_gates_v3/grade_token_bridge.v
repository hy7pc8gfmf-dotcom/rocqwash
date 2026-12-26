(* Transparent token-stream proof grading and G5 alignment prototype.
   Rocq 9.3 stdlib only; Set-carried data decisions, proof bridges closed. *)
From Stdlib Require Import Bool Nat List String Arith Lia Extraction.
Import ListNotations.
Local Open Scope string_scope.
Local Open Scope nat_scope.

Inductive cmt_grade : Set := GC | GM | GT | GU.

Fixpoint str_codes_aux (s : string) (acc : list nat) : list nat :=
  match s with
  | EmptyString => rev acc
  | String c rest => str_codes_aux rest (Ascii.nat_of_ascii c :: acc)
  end.

Definition str_codes (s : string) : list nat := str_codes_aux s [].

Definition kw_proof := str_codes "proof".
Definition kw_qed := str_codes "qed".
Definition kw_defined := str_codes "defined".
Definition kw_vm := str_codes "vm_compute".
Definition kw_refl := str_codes "reflexivity".
Definition kw_exact := str_codes "exact".
Definition kw_eq_refl := str_codes "eq_refl".
Definition kw_i := str_codes "i".
Definition kw_tt := str_codes "tt".
Definition kw_induction := str_codes "induction".
Definition kw_elim := str_codes "elim".
Definition kw_destruct := str_codes "destruct".
Definition kw_rewrite := str_codes "rewrite".
Definition kw_contradiction := str_codes "contradiction".
Definition kw_assert := str_codes "assert".
Definition kw_have := str_codes "have".
Definition kw_apply := str_codes "apply".

Definition is_digit (n : nat) : bool :=
  (48 <=? n) && (n <=? 57).
Definition is_upper (n : nat) : bool :=
  (65 <=? n) && (n <=? 90).
Definition is_alpha (n : nat) : bool :=
  is_upper n || ((97 <=? n) && (n <=? 122)) || (n =? 95).
Definition is_word_char (n : nat) : bool :=
  is_alpha n || is_digit n.
Definition is_sp (n : nat) : bool :=
  (n =? 32) || (n =? 9) || (n =? 10) || (n =? 13).

Fixpoint low_codes (l : list nat) : list nat :=
  match l with
  | [] => []
  | n :: r => (if is_upper n then n + 32 else n) :: low_codes r
  end.

Fixpoint eq_codes (a b : list nat) : bool :=
  match a, b with
  | [], [] => true
  | x :: xs, y :: ys => Nat.eqb x y && eq_codes xs ys
  | _, _ => false
  end.

Inductive tok : Set :=
  | TW (w : list nat)
  | TDot
  | TSemi
  | TLP.

Definition dot_is_end (rest : list nat) : bool :=
  match rest with
  | [] => true
  | n :: _ => is_sp n
  end.

Fixpoint lex_aux (l : list nat) (cur : list nat) (acc : list tok) : list tok :=
  match l with
  | [] =>
      let acc1 := match cur with
                  | [] => acc
                  | _ => TW (low_codes (rev cur)) :: acc
                  end in
      rev acc1
  | n :: r =>
      if is_word_char n then lex_aux r (n :: cur) acc
      else
        let acc1 := match cur with
                    | [] => acc
                    | _ => TW (low_codes (rev cur)) :: acc
                    end in
        if Nat.eqb n 59 then lex_aux r [] (TSemi :: acc1)
        else if Nat.eqb n 40 then lex_aux r [] (TLP :: acc1)
        else if Nat.eqb n 46 then
          if dot_is_end r then lex_aux r [] (TDot :: acc1)
          else lex_aux r [] acc1
        else lex_aux r [] acc1
  end.

Definition is_wrapper (w : list nat) : bool :=
  eq_codes w kw_proof || eq_codes w kw_qed || eq_codes w kw_defined.

Fixpoint drop_wrappers (ts : list tok) : list tok :=
  match ts with
  | [] => []
  | TW w :: r => if is_wrapper w then drop_wrappers r else TW w :: drop_wrappers r
  | t :: r => t :: drop_wrappers r
  end.

Definition lex_masked (codes : list nat) : list tok :=
  drop_wrappers (lex_aux codes [] []).

Fixpoint blocks_of (ts : list tok) : list (list tok) :=
  match ts with
  | [] => [[]]
  | TDot :: r => [] :: blocks_of r
  | t :: r => match blocks_of r with
              | [] => [[t]]
              | b :: bs => (t :: b) :: bs
              end
  end.

Fixpoint block_has_alpha (b : list tok) : bool :=
  match b with
  | [] => false
  | TW w :: r =>
      if existsb (fun n => is_alpha n && negb (Nat.eqb n 95)) w
      then true else block_has_alpha r
  | _ :: r => block_has_alpha r
  end.

Definition non_empty_blocks (b : list (list tok)) : list (list tok) :=
  List.filter block_has_alpha b.

Fixpoint first_word_of (b : list tok) : option (list nat) :=
  match b with
  | [] => None
  | TW w :: _ => Some w
  | _ :: r => first_word_of r
  end.

Fixpoint second_word_of (b : list tok) : option (list nat) :=
  match b with
  | [] => None
  | TW w :: r => first_word_of r
  | _ :: r => second_word_of r
  end.

Fixpoint piece_heads_aux (b : list tok) (in_piece : bool) (acc : list (list nat)) : list (list nat) :=
  match b with
  | [] => rev acc
  | TW w :: r => piece_heads_aux r false (w :: acc)
  | TSemi :: r => piece_heads_aux r true acc
  | _ :: r => piece_heads_aux r in_piece acc
  end.

Definition piece_heads (b : list tok) : list (list nat) :=
  piece_heads_aux b true [].

Definition is_one_of (x : list nat) (table : list (list nat)) : bool :=
  existsb (eq_codes x) table.

Definition m_closers := [str_codes "lia"; str_codes "lqa"; str_codes "omega"; str_codes "intuition"].
Definition m_forbid := [kw_induction; kw_elim; kw_destruct; kw_rewrite; kw_apply; kw_contradiction].

Fixpoint all_words (ts : list tok) : list (list nat) :=
  match ts with
  | [] => []
  | TW w :: r => w :: all_words r
  | _ :: r => all_words r
  end.

Definition word_present (w : list nat) (words : list (list nat)) : bool :=
  existsb (eq_codes w) words.

Definition count_word (w : list nat) (words : list (list nat)) : nat :=
  List.length (List.filter (eq_codes w) words).

Fixpoint from_first_word (b : list tok) : list tok :=
  match b with
  | [] => []
  | TW _ :: _ => b
  | _ :: r => from_first_word r
  end.

Definition block_c_ok (b : list tok) : bool :=
  match from_first_word b with
  | TW h :: rest =>
      if is_one_of h [kw_vm; kw_refl] then true
      else if eq_codes h kw_exact then
        match rest with
        | TW w2 :: _ => is_one_of w2 [kw_eq_refl; kw_i; kw_tt]
        | TLP :: TW w2 :: _ => eq_codes w2 kw_eq_refl
        | _ => false
        end
      else false
  | _ => false
  end.

Fixpoint all_blocks_c_ok (bs : list (list tok)) : bool :=
  match bs with
  | [] => true
  | b :: r => block_c_ok b && all_blocks_c_ok r
  end.

Definition c_branch (codes : list nat) : bool :=
  let ts := lex_masked codes in
  let bs := non_empty_blocks (blocks_of ts) in
  negb (Nat.eqb (List.length bs) 0) && all_blocks_c_ok bs.

Definition m_branch (codes : list nat) : bool :=
  let ts := lex_masked codes in
  let bs := non_empty_blocks (blocks_of ts) in
  let ts_heads := List.concat (List.map piece_heads bs) in
  let words := all_words ts in
  let last_ok := match rev ts_heads with
                 | h :: _ => is_one_of h m_closers
                 | [] => false
                 end in
  last_ok && negb (existsb (fun w => word_present w words) m_forbid).

Definition t_positive_evidence_codes (codes : list nat) : bool :=
  let words := all_words (lex_masked codes) in
  let has_ind := word_present kw_induction words || word_present kw_elim words in
  let has_destr := word_present kw_destruct words in
  let rw_n := count_word kw_rewrite words in
  let has_contra := word_present kw_contradiction words in
  let has_assert := word_present kw_assert words || word_present kw_have words in
  let has_apply := word_present kw_apply words in
  has_ind || has_destr ||
  (Nat.leb 2 rw_n) ||
  (has_contra && has_assert) ||
  (has_apply && (Nat.leb 1 rw_n || has_assert)) ||
  ((Nat.leb 1 rw_n) && has_assert).

Definition grade_masked_codes (codes : list nat) : cmt_grade :=
  if c_branch codes then GC
  else if m_branch codes then GM
  else if t_positive_evidence_codes codes then GT else GU.

Theorem grade_GT_implies_positive_t_evidence : forall codes,
  grade_masked_codes codes = GT ->
  t_positive_evidence_codes codes = true.
Proof.
  intros codes H. unfold grade_masked_codes in H.
  destruct (c_branch codes) eqn:Ec; [discriminate H |].
  destruct (m_branch codes) eqn:Em; [discriminate H |].
  destruct (t_positive_evidence_codes codes) eqn:Et;
    [reflexivity | discriminate H].
Qed.

Definition grade_masked_body (s : string) : cmt_grade :=
  grade_masked_codes (str_codes s).

Definition grade_code (g : cmt_grade) : nat :=
  match g with GC => 0 | GM => 1 | GT => 2 | GU => 3 end.

Definition kpi_of_grade (g : cmt_grade) : bool :=
  match g with GT => true | _ => false end.

Definition grade_eqb (a b : cmt_grade) : bool :=
  match a, b with
  | GC, GC | GM, GM | GT, GT | GU, GU => true
  | _, _ => false
  end.

Definition delivery_annotation_ok (annotated audit : cmt_grade) : bool :=
  (match annotated with GU => false | _ => true end) &&
  (match audit with GU => false | _ => true end) &&
  grade_eqb annotated audit.

Theorem grade_masked_quartet : forall codes,
  grade_masked_codes codes = GC \/ grade_masked_codes codes = GM \/
  grade_masked_codes codes = GT \/ grade_masked_codes codes = GU.
Proof. intros. destruct (grade_masked_codes codes); auto. Qed.

Theorem kpi_iff_audit_T : forall codes,
  kpi_of_grade (grade_masked_codes codes) = true <->
  grade_masked_codes codes = GT.
Proof. intros. destruct (grade_masked_codes codes); simpl; split; intro H; auto; discriminate. Qed.

Theorem audit_U_never_delivered : forall ann,
  delivery_annotation_ok ann GU = false.
Proof. intros [| | |]; reflexivity. Qed.

Theorem annotation_U_never_delivered : forall aud,
  delivery_annotation_ok GU aud = false.
Proof. intros [| | |]; reflexivity. Qed.

Theorem delivery_ok_implies_equal_not_U : forall ann aud,
  delivery_annotation_ok ann aud = true ->
  ann = aud /\ ann <> GU.
Proof.
  intros ann aud H. unfold delivery_annotation_ok in H.
  destruct ann, aud; simpl in H; try discriminate;
    repeat split; try reflexivity; intro E; discriminate E.
Qed.

(* G5 v2: local-definition-aware engagement.  The G5 hard red for T applies
   only when the module declares local Definitions/Fixpoints, the proof consumes
   zero of them, and either the statement references a local definition or
   strict_g5 was explicitly requested. *)
Definition g5_v2_hard_red
  (audit : cmt_grade) (module_has_local_defs stmt_mentions_def def_consumed strict_g5 : bool) : bool :=
  match audit with
  | GT =>
      if negb module_has_local_defs then false
      else if def_consumed then false
      else (strict_g5 || stmt_mentions_def)
  | _ => strict_g5 && module_has_local_defs && negb def_consumed
  end.

Theorem empty_def_table_never_g5_hard_red : forall aud sc dc sg,
  g5_v2_hard_red aud false sc dc sg = false.
Proof. intros [| | |] sc dc sg; destruct sg; reflexivity. Qed.

Theorem g5_v2_T_hard_red_requires_zero_consumption : forall m sd sg,
  g5_v2_hard_red GT m sd true sg = false.
Proof. intros m sd sg. destruct m; reflexivity. Qed.

Theorem g5_v2_T_red_iff_policy : forall sd sg,
  g5_v2_hard_red GT true sd false sg = (sg || sd).
Proof. intros sd sg. reflexivity. Qed.

(* ---------- mask_comments_strings: raw-text masking state machine
   (TG-WAVE-20261226 W1-A1; discussion-draft 10.4 recommendation).
   Byte-level mirror of the C-bridge canonical masking semantics (the
   strip_comments_strings face of scan/native/cwscan.c mac_stmt_scan,
   flavor "mss"): nested (* *) tracked by depth, "..." string state with
   a two-char backslash escape, newlines inside comments preserved so
   line numbers stay honest, and every masked byte emitted as the space
   code so byte offsets never shift.  The state machine eats the raw
   unmasked text directly; the grading chain becomes mask -> codes ->
   grade_masked_codes with no external pre-masking stage.  The mask
   works on the code list (byte values 0..255); the string face is
   codes_to_string (mask_codes (str_codes s)). ---------- *)

Inductive mstate : Set := MNormal | MComment (d : nat) | MString (d : nat).

Definition sp_n : nat := 32.

Fixpoint mask_aux (st : mstate) (l : list nat) : list nat :=
  match l with
  | [] => []
  | c :: rest =>
      match st with
      | MNormal =>
          if Nat.eqb c 34 then sp_n :: mask_aux (MString 0) rest
          else match rest with
               | c2 :: rest2 =>
                   if andb (Nat.eqb c 40) (Nat.eqb c2 42)
                   then sp_n :: sp_n :: mask_aux (MComment 1) rest2
                   else c :: mask_aux MNormal rest
               | [] => [c]
               end
      | MComment d =>
          if Nat.eqb c 34 then c :: mask_aux (MString d) rest
          else match rest with
               | c2 :: rest2 =>
                   if andb (Nat.eqb c 40) (Nat.eqb c2 42)
                   then sp_n :: sp_n :: mask_aux (MComment (S d)) rest2
                   else if andb (Nat.eqb c 42) (Nat.eqb c2 41)
                   then match d with
                        | O => sp_n :: sp_n :: mask_aux MNormal rest2
                        | S d' =>
                            if Nat.eqb d' 0
                            then sp_n :: sp_n :: mask_aux MNormal rest2
                            else sp_n :: sp_n :: mask_aux (MComment d') rest2
                        end
                   else if Nat.eqb c 10
                   then c :: mask_aux (MComment d) rest
                   else sp_n :: mask_aux (MComment d) rest
               | [] =>
                   if Nat.eqb c 10
                   then c :: mask_aux (MComment d) rest
                   else sp_n :: mask_aux (MComment d) rest
               end
      | MString d =>
          match rest with
          | c2 :: rest2 =>
              if Nat.eqb c 92
              then (if Nat.eqb d 0 then sp_n else c)
                   :: sp_n :: mask_aux (MString d) rest2
              else if Nat.eqb c 34
              then (if Nat.eqb d 0 then sp_n else c)
                   :: mask_aux (if Nat.eqb d 0 then MNormal else MComment d) rest
              else (if Nat.eqb d 0 then sp_n else c) :: mask_aux (MString d) rest
          | [] => [(if Nat.eqb d 0 then sp_n else c)]
          end
      end
  end.

Definition mask_codes (codes : list nat) : list nat := mask_aux MNormal codes.

Lemma mask_shape_nil : forall st : mstate, mask_aux st [] = [].
Proof. intros [|d|d]; reflexivity. Qed.

Lemma mask_shape_normal : forall (c : nat) (rest : list nat),
  mask_aux MNormal (c :: rest) =
    (if Nat.eqb c 34
     then sp_n :: mask_aux (MString 0) rest
     else match rest with
          | c2 :: rest2 =>
              if andb (Nat.eqb c 40) (Nat.eqb c2 42)
              then sp_n :: sp_n :: mask_aux (MComment 1) rest2
              else c :: mask_aux MNormal rest
          | [] => [c]
          end).
Proof. intros. reflexivity. Qed.

Lemma mask_shape_comment : forall (d : nat) (c : nat) (rest : list nat),
  mask_aux (MComment d) (c :: rest) =
    (if Nat.eqb c 34
     then c :: mask_aux (MString d) rest
     else match rest with
          | c2 :: rest2 =>
              if andb (Nat.eqb c 40) (Nat.eqb c2 42)
              then sp_n :: sp_n :: mask_aux (MComment (S d)) rest2
              else if andb (Nat.eqb c 42) (Nat.eqb c2 41)
              then match d with
                   | O => sp_n :: sp_n :: mask_aux MNormal rest2
                   | S d' =>
                       if Nat.eqb d' 0
                       then sp_n :: sp_n :: mask_aux MNormal rest2
                       else sp_n :: sp_n :: mask_aux (MComment d') rest2
                   end
              else if Nat.eqb c 10
              then c :: mask_aux (MComment d) rest
              else sp_n :: mask_aux (MComment d) rest
          | [] =>
              if Nat.eqb c 10
              then c :: mask_aux (MComment d) rest
              else sp_n :: mask_aux (MComment d) rest
          end).
Proof. intros. reflexivity. Qed.

Lemma mask_shape_string : forall (d : nat) (c : nat) (rest : list nat),
  mask_aux (MString d) (c :: rest) =
    match rest with
    | c2 :: rest2 =>
        if Nat.eqb c 92
        then (if Nat.eqb d 0 then sp_n else c)
             :: sp_n :: mask_aux (MString d) rest2
        else if Nat.eqb c 34
        then (if Nat.eqb d 0 then sp_n else c)
             :: mask_aux (if Nat.eqb d 0 then MNormal else MComment d) rest
        else (if Nat.eqb d 0 then sp_n else c) :: mask_aux (MString d) rest
    | [] => [(if Nat.eqb d 0 then sp_n else c)]
    end.
Proof. intros. reflexivity. Qed.

Lemma mask_aux_length_bound : forall (n : nat) (l : list nat) (st : mstate),
  List.length l <= n -> List.length (mask_aux st l) = List.length l.
Proof.
  induction n as [|n IH]; intros l st Hle.
  - destruct l as [|c rest].
    + rewrite mask_shape_nil. reflexivity.
    + simpl in Hle. lia.
  - destruct l as [|c rest].
    + rewrite mask_shape_nil. reflexivity.
    + destruct st as [|d|d].
      * rewrite mask_shape_normal.
        destruct (Nat.eqb c 34).
        -- cbv iota. cbn [List.length].
           rewrite (IH rest (MString 0)) by (simpl in Hle; simpl; lia).
           reflexivity.
        -- cbv iota. destruct rest as [|c2 rest2].
           ++ reflexivity.
           ++ cbv iota.
              destruct (Nat.eqb c 40); cbn [andb]; cbv iota.
              ** destruct (Nat.eqb c2 42); cbv iota.
                 --- cbn [List.length].
                     rewrite (IH rest2 (MComment 1)) by (simpl in Hle; simpl; lia).
                     reflexivity.
                 --- cbn [List.length].
                     rewrite (IH (c2 :: rest2) MNormal) by (simpl in Hle; simpl; lia).
                     reflexivity.
              ** cbn [List.length].
                 rewrite (IH (c2 :: rest2) MNormal) by (simpl in Hle; simpl; lia).
                 reflexivity.
      * rewrite mask_shape_comment.
        destruct (Nat.eqb c 34).
        -- cbv iota. cbn [List.length].
           rewrite (IH rest (MString d)) by (simpl in Hle; simpl; lia).
           reflexivity.
        -- cbv iota. destruct rest as [|c2 rest2].
           ++ destruct (Nat.eqb c 10); cbv iota; reflexivity.
           ++ cbv iota.
              destruct (Nat.eqb c 40); cbn [andb]; cbv iota.
              ** destruct (Nat.eqb c2 42); cbv iota.
                 --- cbn [List.length].
                     rewrite (IH rest2 (MComment (S d))) by (simpl in Hle; simpl; lia).
                     reflexivity.
                 --- destruct (Nat.eqb c 42); cbn [andb]; cbv iota.
                     +++ destruct (Nat.eqb c2 41); cbv iota.
                         **** destruct d as [|d']; cbv iota.
                              ---- cbn [List.length].
                                   rewrite (IH rest2 MNormal) by (simpl in Hle; simpl; lia).
                                   reflexivity.
                              ---- destruct (Nat.eqb d' 0); cbv iota.
                                   ++++ cbn [List.length].
                                        rewrite (IH rest2 MNormal) by (simpl in Hle; simpl; lia).
                                        reflexivity.
                                   ++++ cbn [List.length].
                                        rewrite (IH rest2 (MComment d')) by (simpl in Hle; simpl; lia).
                                        reflexivity.
                         **** destruct (Nat.eqb c 10); cbv iota.
                              ---- cbn [List.length].
                                   rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                                   reflexivity.
                              ---- cbn [List.length].
                                   rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                                   reflexivity.
                     +++ destruct (Nat.eqb c 10); cbv iota.
                         **** cbn [List.length].
                              rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                              reflexivity.
                         **** cbn [List.length].
                              rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                              reflexivity.
              ** destruct (Nat.eqb c 42); cbn [andb]; cbv iota.
                 --- destruct (Nat.eqb c2 41); cbv iota.
                     +++ destruct d as [|d']; cbv iota.
                         **** cbn [List.length].
                              rewrite (IH rest2 MNormal) by (simpl in Hle; simpl; lia).
                              reflexivity.
                         **** destruct (Nat.eqb d' 0); cbv iota.
                              ---- cbn [List.length].
                                   rewrite (IH rest2 MNormal) by (simpl in Hle; simpl; lia).
                                   reflexivity.
                              ---- cbn [List.length].
                                   rewrite (IH rest2 (MComment d')) by (simpl in Hle; simpl; lia).
                                   reflexivity.
                     +++ destruct (Nat.eqb c 10); cbv iota.
                         **** cbn [List.length].
                              rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                              reflexivity.
                         **** cbn [List.length].
                              rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                              reflexivity.
                 --- destruct (Nat.eqb c 10); cbv iota.
                     +++ cbn [List.length].
                         rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                         reflexivity.
                     +++ cbn [List.length].
                         rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                         reflexivity.
      * rewrite mask_shape_string.
        destruct rest as [|c2 rest2].
        -- cbn [List.length]. reflexivity.
        -- destruct (Nat.eqb c 92).
           ++ cbv iota. destruct (Nat.eqb d 0); cbv iota; cbn [List.length].
              ** rewrite (IH rest2 (MString d)) by (simpl in Hle; simpl; lia).
                 reflexivity.
              ** rewrite (IH rest2 (MString d)) by (simpl in Hle; simpl; lia).
                 reflexivity.
           ++ destruct (Nat.eqb c 34).
              ** cbv iota. destruct (Nat.eqb d 0); cbv iota; cbn [List.length].
                 *** rewrite (IH (c2 :: rest2) MNormal) by (simpl in Hle; simpl; lia).
                     reflexivity.
                 *** rewrite (IH (c2 :: rest2) (MComment d)) by (simpl in Hle; simpl; lia).
                     reflexivity.
              ** cbv iota. destruct (Nat.eqb d 0); cbv iota; cbn [List.length].
                 *** rewrite (IH (c2 :: rest2) (MString d)) by (simpl in Hle; simpl; lia).
                     reflexivity.
                 *** rewrite (IH (c2 :: rest2) (MString d)) by (simpl in Hle; simpl; lia).
                     reflexivity.
Qed.

Theorem mask_codes_preserves_length : forall codes,
  List.length (mask_codes codes) = List.length codes.
Proof.
  intros codes.
  apply (mask_aux_length_bound (List.length codes) codes MNormal).
  apply Nat.le_refl.
Qed.

Fixpoint string_of_codes_aux (l : list nat) (acc : string) : string :=
  match l with
  | [] => acc
  | n :: r => string_of_codes_aux r (String (Ascii.ascii_of_nat n) acc)
  end.

Definition codes_to_string (l : list nat) : string :=
  string_of_codes_aux l EmptyString.

Lemma string_of_codes_aux_length : forall l acc,
  String.length (string_of_codes_aux l acc)
  = List.length l + String.length acc.
Proof.
  induction l as [ | n r IH]; intros acc; simpl.
  - reflexivity.
  - rewrite IH. simpl. lia.
Qed.

Lemma codes_to_string_length : forall l,
  String.length (codes_to_string l) = List.length l.
Proof.
  intros l. unfold codes_to_string.
  rewrite string_of_codes_aux_length. simpl.
  lia.
Qed.

Lemma str_codes_aux_length : forall (s : string) (l : list nat),
  List.length (str_codes_aux s l) = String.length s + List.length l.
Proof.
  induction s as [ | c s IH]; intros l; simpl.
  - rewrite List.rev_length. reflexivity.
  - rewrite IH. simpl. lia.
Qed.

Lemma str_codes_length : forall s : string,
  List.length (str_codes s) = String.length s.
Proof.
  intros s. unfold str_codes.
  rewrite (str_codes_aux_length s []). simpl.
  lia.
Qed.

(* codes_to_string builds its result by a left-accumulating fold, so the
   string it returns carries the input codes REVERSED; one List.rev at
   the call site restores the masked string to true text order. *)
Definition mask_comments_strings (s : string) : string :=
  codes_to_string (List.rev (mask_codes (str_codes s))).

Theorem mask_preserves_length : forall s : string,
  String.length (mask_comments_strings s) = String.length s.
Proof.
  intros s. unfold mask_comments_strings.
  rewrite codes_to_string_length, List.rev_length,
          mask_codes_preserves_length, str_codes_length.
  reflexivity.
Qed.

Definition grade_raw_codes (codes : list nat) : cmt_grade :=
  grade_masked_codes (mask_codes codes).

Definition grade_raw (s : string) : cmt_grade :=
  grade_masked_codes (mask_codes (str_codes s)).

Theorem grade_raw_codes_quartet : forall codes,
  grade_raw_codes codes = GC \/ grade_raw_codes codes = GM \/
  grade_raw_codes codes = GT \/ grade_raw_codes codes = GU.
Proof.
  intros codes. destruct (grade_raw_codes codes) eqn:E.
  - left. reflexivity.
  - right. left. reflexivity.
  - right. right. left. reflexivity.
  - right. right. right. reflexivity.
Qed.

Theorem grade_raw_quartet : forall s : string,
  grade_raw s = GC \/ grade_raw s = GM \/
  grade_raw s = GT \/ grade_raw s = GU.
Proof.
  intros s. destruct (grade_raw s) eqn:E.
  - left. reflexivity.
  - right. left. reflexivity.
  - right. right. left. reflexivity.
  - right. right. right. reflexivity.
Qed.

(* End-to-end chain witnesses: masking a raw unmasked proof body first,
   then grading, demotes structural evidence hidden in comments or string
   literals (which the unmasked lexer would score T) while genuine
   mechanical closers stay mechanical. *)
Example mask_comment_demotes_structural_to_mechanical :
  grade_raw_codes (str_codes "Proof. (* induction n. *) lia. Qed.") = GM.
Proof. reflexivity. Qed.

Example unmasked_comment_text_would_grade_structural :
  grade_masked_codes (str_codes "Proof. induction n. Qed.") = GT.
Proof. reflexivity. Qed.

Example mask_string_literal_demotes_structural_to_mechanical :
  grade_raw_codes (str_codes "Proof. ""induction n"". lia. Qed.") = GM.
Proof. reflexivity. Qed.

Example grade_raw_string_face_chain :
  grade_raw "Proof. (* destruct b. *) omega. Qed." = GM.
Proof. reflexivity. Qed.

Print Assumptions grade_GT_implies_positive_t_evidence.
Print Assumptions kpi_iff_audit_T.
Print Assumptions delivery_ok_implies_equal_not_U.
Print Assumptions g5_v2_T_red_iff_policy.
Print Assumptions mask_codes_preserves_length.
Print Assumptions mask_preserves_length.
Print Assumptions grade_raw_codes_quartet.
Print Assumptions grade_raw_quartet.

Extraction Language OCaml.
Extraction "grade_token_bridge.ml"
  grade_masked_codes grade_masked_body grade_code kpi_of_grade
  delivery_annotation_ok g5_v2_hard_red
  mask_codes grade_raw_codes mask_comments_strings grade_raw str_codes.
