open BinInt
open BinNums
open Datatypes
open List
open PeanoNat
open QArith_base

type __ = Obj.t
let __ = let rec f _ = Obj.repr f in Obj.repr f

type metric_name =
| Coq_triage_classes
| Coq_regression_vectors
| Coq_taxonomy_rows
| Coq_cure_patterns
| Coq_mcp_roster
| Coq_selftest_vectors
| Coq_repair_action_rate
| Coq_b_gate_ready_classes
| Coq_calibration_agreement_rate

type family_tag =
| Coq_strength
| Coq_gap_fill

(** val frozen_family : metric_name -> family_tag **)

let frozen_family = function
| Coq_repair_action_rate -> Coq_gap_fill
| Coq_b_gate_ready_classes -> Coq_gap_fill
| Coq_calibration_agreement_rate -> Coq_gap_fill
| _ -> Coq_strength

(** val nine_names : metric_name list **)

let nine_names =
  Coq_cons (Coq_triage_classes, (Coq_cons (Coq_regression_vectors, (Coq_cons
    (Coq_taxonomy_rows, (Coq_cons (Coq_cure_patterns, (Coq_cons
    (Coq_mcp_roster, (Coq_cons (Coq_selftest_vectors, (Coq_cons
    (Coq_repair_action_rate, (Coq_cons (Coq_b_gate_ready_classes, (Coq_cons
    (Coq_calibration_agreement_rate, Coq_nil)))))))))))))))))

type mval =
| Cnt of coq_Z
| Rate of coq_Q

(** val mval_le : mval -> mval -> bool **)

let mval_le a b =
  match a with
  | Cnt x -> (match b with
              | Cnt y -> Z.leb x y
              | Rate _ -> Coq_false)
  | Rate x -> (match b with
               | Cnt _ -> Coq_false
               | Rate y -> coq_Qle_bool x y)

(** val mval_eqb : mval -> mval -> bool **)

let mval_eqb a b =
  match a with
  | Cnt x -> (match b with
              | Cnt y -> Z.eqb x y
              | Rate _ -> Coq_false)
  | Rate x -> (match b with
               | Cnt _ -> Coq_false
               | Rate y -> coq_Qeq_bool x y)

(** val mval_lt : mval -> mval -> bool **)

let mval_lt a b =
  match mval_le a b with
  | Coq_true -> negb (mval_eqb a b)
  | Coq_false -> Coq_false

type reading_val = mval option

(** val le_opt : reading_val -> reading_val -> bool **)

let le_opt base fresh =
  match base with
  | Some a -> (match fresh with
               | Some b -> mval_le a b
               | None -> Coq_false)
  | None -> Coq_true

type metric_vals = metric_name -> reading_val

(** val gate_ok : metric_vals -> metric_vals -> bool **)

let gate_ok base fresh =
  forallb (fun m -> le_opt (base m) (fresh m)) nine_names

type digest = nat list

type sha_hex = nat list

(** val genesis_prev : digest **)

let genesis_prev =
  Coq_cons (O, Coq_nil)

type snapshot = { sn_from : sha_hex; sn_to : sha_hex; sn_body : nat list }

type line = { l_seq : nat; l_prev : digest; l_from : sha_hex; l_to : 
              sha_hex; l_digest : digest }

(** val payload_bytes : line -> nat list **)

let payload_bytes x =
  Coq_cons (x.l_seq, (Coq_cons ((length x.l_prev),
    (app x.l_prev (app x.l_from x.l_to)))))

(** val mk_line : nat -> nat list -> nat list -> nat list -> line **)

let mk_line sq prev from_ to_ =
  { l_seq = sq; l_prev = prev; l_from = from_; l_to = to_; l_digest =
    (Coq_cons (sq, (Coq_cons ((length prev), (app prev (app from_ to_)))))) }

(** val mk_line_digest_canon : __ **)

let mk_line_digest_canon =
  __

(** val default_line : line **)

let default_line =
  mk_line (S O) genesis_prev Coq_nil Coq_nil

(** val nat_list_eqb : nat list -> nat list -> bool **)

let rec nat_list_eqb a b =
  match a with
  | Coq_nil ->
    (match b with
     | Coq_nil -> Coq_true
     | Coq_cons (_, _) -> Coq_false)
  | Coq_cons (x, a') ->
    (match b with
     | Coq_nil -> Coq_false
     | Coq_cons (y, b') ->
       (match Nat.eqb x y with
        | Coq_true -> nat_list_eqb a' b'
        | Coq_false -> Coq_false))

(** val genesis_ok : line -> bool **)

let genesis_ok x =
  match match Nat.eqb x.l_seq (S O) with
        | Coq_true -> nat_list_eqb x.l_prev genesis_prev
        | Coq_false -> Coq_false with
  | Coq_true -> nat_list_eqb x.l_digest (payload_bytes x)
  | Coq_false -> Coq_false

(** val link_ok : line -> line -> bool **)

let link_ok x y =
  match match match Nat.eqb (S x.l_seq) y.l_seq with
              | Coq_true -> nat_list_eqb y.l_prev x.l_digest
              | Coq_false -> Coq_false with
        | Coq_true -> nat_list_eqb y.l_from x.l_to
        | Coq_false -> Coq_false with
  | Coq_true -> nat_list_eqb y.l_digest (payload_bytes y)
  | Coq_false -> Coq_false

(** val chain_from : line -> line list -> bool **)

let rec chain_from h = function
| Coq_nil -> Coq_true
| Coq_cons (y, l') ->
  (match link_ok h y with
   | Coq_true -> chain_from y l'
   | Coq_false -> Coq_false)

(** val chain_ok : line list -> bool **)

let chain_ok = function
| Coq_nil -> Coq_true
| Coq_cons (x, l') ->
  (match genesis_ok x with
   | Coq_true -> chain_from x l'
   | Coq_false -> Coq_false)

(** val seal_next : line list -> snapshot -> line **)

let seal_next l s =
  match l with
  | Coq_nil -> mk_line (S O) genesis_prev s.sn_from s.sn_to
  | Coq_cons (_, _) ->
    let h = last l default_line in
    mk_line (S h.l_seq) h.l_digest h.l_to s.sn_to

(** val append_attempt : line list -> snapshot -> line list option **)

let append_attempt l s =
  match chain_ok l with
  | Coq_true -> Some (app l (Coq_cons ((seal_next l s), Coq_nil)))
  | Coq_false -> None
