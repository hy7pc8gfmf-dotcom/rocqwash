
type bool =
| True
| False

(** val negb : bool -> bool **)

let negb = function
| True -> False
| False -> True

type nat =
| O
| S of nat

type 'a option =
| Some of 'a
| None

type 'a list =
| Nil
| Cons of 'a * 'a list

(** val length : 'a1 list -> nat **)

let rec length = function
| Nil -> O
| Cons (_, l') -> S (length l')

(** val app : 'a1 list -> 'a1 list -> 'a1 list **)

let rec app l m =
  match l with
  | Nil -> m
  | Cons (a, l1) -> Cons (a, (app l1 m))

type comparison =
| Eq
| Lt
| Gt

(** val compOpp : comparison -> comparison **)

let compOpp = function
| Eq -> Eq
| Lt -> Gt
| Gt -> Lt

module Nat =
 struct
  (** val eqb : nat -> nat -> bool **)

  let rec eqb n m =
    match n with
    | O -> (match m with
            | O -> True
            | S _ -> False)
    | S n' -> (match m with
               | O -> False
               | S m' -> eqb n' m')
 end

(** val last : 'a1 list -> 'a1 -> 'a1 **)

let rec last l d =
  match l with
  | Nil -> d
  | Cons (a, l') -> (match l' with
                     | Nil -> a
                     | Cons (_, _) -> last l' d)

(** val forallb : ('a1 -> bool) -> 'a1 list -> bool **)

let rec forallb f = function
| Nil -> True
| Cons (a, l0) -> (match f a with
                   | True -> forallb f l0
                   | False -> False)

type positive =
| XI of positive
| XO of positive
| XH

type z =
| Z0
| Zpos of positive
| Zneg of positive

module Pos =
 struct
  (** val succ : positive -> positive **)

  let rec succ = function
  | XI p -> XO (succ p)
  | XO p -> XI p
  | XH -> XO XH

  (** val add : positive -> positive -> positive **)

  let rec add x y =
    match x with
    | XI p ->
      (match y with
       | XI q0 -> XO (add_carry p q0)
       | XO q0 -> XI (add p q0)
       | XH -> XO (succ p))
    | XO p ->
      (match y with
       | XI q0 -> XI (add p q0)
       | XO q0 -> XO (add p q0)
       | XH -> XI p)
    | XH -> (match y with
             | XI q0 -> XO (succ q0)
             | XO q0 -> XI q0
             | XH -> XO XH)

  (** val add_carry : positive -> positive -> positive **)

  and add_carry x y =
    match x with
    | XI p ->
      (match y with
       | XI q0 -> XI (add_carry p q0)
       | XO q0 -> XO (add_carry p q0)
       | XH -> XI (succ p))
    | XO p ->
      (match y with
       | XI q0 -> XO (add_carry p q0)
       | XO q0 -> XI (add p q0)
       | XH -> XO (succ p))
    | XH ->
      (match y with
       | XI q0 -> XI (succ q0)
       | XO q0 -> XO (succ q0)
       | XH -> XI XH)

  (** val mul : positive -> positive -> positive **)

  let rec mul x y =
    match x with
    | XI p -> add y (XO (mul p y))
    | XO p -> XO (mul p y)
    | XH -> y

  (** val compare_cont : comparison -> positive -> positive -> comparison **)

  let rec compare_cont r x y =
    match x with
    | XI p ->
      (match y with
       | XI q0 -> compare_cont r p q0
       | XO q0 -> compare_cont Gt p q0
       | XH -> Gt)
    | XO p ->
      (match y with
       | XI q0 -> compare_cont Lt p q0
       | XO q0 -> compare_cont r p q0
       | XH -> Gt)
    | XH -> (match y with
             | XH -> r
             | _ -> Lt)

  (** val compare : positive -> positive -> comparison **)

  let compare =
    compare_cont Eq

  (** val eqb : positive -> positive -> bool **)

  let rec eqb p q0 =
    match p with
    | XI p0 -> (match q0 with
                | XI q1 -> eqb p0 q1
                | _ -> False)
    | XO p0 -> (match q0 with
                | XO q1 -> eqb p0 q1
                | _ -> False)
    | XH -> (match q0 with
             | XH -> True
             | _ -> False)
 end

module Z =
 struct
  (** val mul : z -> z -> z **)

  let mul x y =
    match x with
    | Z0 -> Z0
    | Zpos x' ->
      (match y with
       | Z0 -> Z0
       | Zpos y' -> Zpos (Pos.mul x' y')
       | Zneg y' -> Zneg (Pos.mul x' y'))
    | Zneg x' ->
      (match y with
       | Z0 -> Z0
       | Zpos y' -> Zneg (Pos.mul x' y')
       | Zneg y' -> Zpos (Pos.mul x' y'))

  (** val compare : z -> z -> comparison **)

  let compare x y =
    match x with
    | Z0 -> (match y with
             | Z0 -> Eq
             | Zpos _ -> Lt
             | Zneg _ -> Gt)
    | Zpos x' -> (match y with
                  | Zpos y' -> Pos.compare x' y'
                  | _ -> Gt)
    | Zneg x' ->
      (match y with
       | Zneg y' -> compOpp (Pos.compare x' y')
       | _ -> Lt)

  (** val leb : z -> z -> bool **)

  let leb x y =
    match compare x y with
    | Gt -> False
    | _ -> True

  (** val eqb : z -> z -> bool **)

  let eqb x y =
    match x with
    | Z0 -> (match y with
             | Z0 -> True
             | _ -> False)
    | Zpos p -> (match y with
                 | Zpos q0 -> Pos.eqb p q0
                 | _ -> False)
    | Zneg p -> (match y with
                 | Zneg q0 -> Pos.eqb p q0
                 | _ -> False)
 end

type q = { qnum : z; qden : positive }

(** val qeq_bool : q -> q -> bool **)

let qeq_bool x y =
  Z.eqb (Z.mul x.qnum (Zpos y.qden)) (Z.mul y.qnum (Zpos x.qden))

(** val qle_bool : q -> q -> bool **)

let qle_bool x y =
  Z.leb (Z.mul x.qnum (Zpos y.qden)) (Z.mul y.qnum (Zpos x.qden))

type metric_name =
| Triage_classes
| Regression_vectors
| Taxonomy_rows
| Cure_patterns
| Mcp_roster
| Selftest_vectors
| Repair_action_rate
| B_gate_ready_classes
| Calibration_agreement_rate

(** val nine_names : metric_name list **)

let nine_names =
  Cons (Triage_classes, (Cons (Regression_vectors, (Cons (Taxonomy_rows, (Cons
    (Cure_patterns, (Cons (Mcp_roster, (Cons (Selftest_vectors, (Cons
    (Repair_action_rate, (Cons (B_gate_ready_classes, (Cons
    (Calibration_agreement_rate, Nil)))))))))))))))))

type mval =
| Cnt of z
| Rate of q

(** val mval_le : mval -> mval -> bool **)

let mval_le a b =
  match a with
  | Cnt x -> (match b with
              | Cnt y -> Z.leb x y
              | Rate _ -> False)
  | Rate x -> (match b with
               | Cnt _ -> False
               | Rate y -> qle_bool x y)

(** val mval_eqb : mval -> mval -> bool **)

let mval_eqb a b =
  match a with
  | Cnt x -> (match b with
              | Cnt y -> Z.eqb x y
              | Rate _ -> False)
  | Rate x -> (match b with
               | Cnt _ -> False
               | Rate y -> qeq_bool x y)

(** val mval_lt : mval -> mval -> bool **)

let mval_lt a b =
  match mval_le a b with
  | True -> negb (mval_eqb a b)
  | False -> False

type reading_val = mval option

(** val le_opt : reading_val -> reading_val -> bool **)

let le_opt base fresh =
  match base with
  | Some a -> (match fresh with
               | Some b -> mval_le a b
               | None -> False)
  | None -> True

type metric_vals = metric_name -> reading_val

(** val gate_ok : metric_vals -> metric_vals -> bool **)

let gate_ok base fresh =
  forallb (fun m -> le_opt (base m) (fresh m)) nine_names

type digest = nat list

type sha_hex = nat list

(** val genesis_prev : digest **)

let genesis_prev =
  Cons (O, Nil)

type snapshot = { sn_from : sha_hex; sn_to : sha_hex; sn_body : nat list }

type line = { l_seq : nat; l_prev : digest; l_from : sha_hex; l_to : 
              sha_hex; l_digest : digest }

(** val payload_bytes : line -> nat list **)

let payload_bytes x =
  Cons (x.l_seq, (Cons ((length x.l_prev),
    (app x.l_prev (app x.l_from x.l_to)))))

(** val mk_line : nat -> nat list -> nat list -> nat list -> line **)

let mk_line sq prev from_ to_ =
  { l_seq = sq; l_prev = prev; l_from = from_; l_to = to_; l_digest = (Cons
    (sq, (Cons ((length prev), (app prev (app from_ to_)))))) }

(** val default_line : line **)

let default_line =
  mk_line (S O) genesis_prev Nil Nil

(** val nat_list_eqb : nat list -> nat list -> bool **)

let rec nat_list_eqb a b =
  match a with
  | Nil -> (match b with
            | Nil -> True
            | Cons (_, _) -> False)
  | Cons (x, a') ->
    (match b with
     | Nil -> False
     | Cons (y, b') ->
       (match Nat.eqb x y with
        | True -> nat_list_eqb a' b'
        | False -> False))

(** val genesis_ok : line -> bool **)

let genesis_ok x =
  match match Nat.eqb x.l_seq (S O) with
        | True -> nat_list_eqb x.l_prev genesis_prev
        | False -> False with
  | True -> nat_list_eqb x.l_digest (payload_bytes x)
  | False -> False

(** val link_ok : line -> line -> bool **)

let link_ok x y =
  match match match Nat.eqb (S x.l_seq) y.l_seq with
              | True -> nat_list_eqb y.l_prev x.l_digest
              | False -> False with
        | True -> nat_list_eqb y.l_from x.l_to
        | False -> False with
  | True -> nat_list_eqb y.l_digest (payload_bytes y)
  | False -> False

(** val chain_from : line -> line list -> bool **)

let rec chain_from h = function
| Nil -> True
| Cons (y, l') ->
  (match link_ok h y with
   | True -> chain_from y l'
   | False -> False)

(** val chain_ok : line list -> bool **)

let chain_ok = function
| Nil -> True
| Cons (x, l') ->
  (match genesis_ok x with
   | True -> chain_from x l'
   | False -> False)

(** val seal_next : line list -> snapshot -> line **)

let seal_next l s =
  match l with
  | Nil -> mk_line (S O) genesis_prev s.sn_from s.sn_to
  | Cons (_, _) ->
    let h = last l default_line in
    mk_line (S h.l_seq) h.l_digest h.l_to s.sn_to

(** val append_attempt : line list -> snapshot -> line list option **)

let append_attempt l s =
  match chain_ok l with
  | True -> Some (app l (Cons ((seal_next l s), Nil)))
  | False -> None
